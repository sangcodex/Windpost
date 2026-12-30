using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public enum Tool { Survey, House, Road, Water, Earth, Garden, Yard, Move, Erase }

    public sealed class Brush
    {
        readonly World world;
        readonly Material color;
        readonly LineRenderer rim;
        readonly LineRenderer ribbon;
        readonly List<Vector2> input=new List<Vector2>();
        readonly Vector3[] loop=new Vector3[49];
        readonly Vector3[] box=new Vector3[5];
        readonly List<Vector3> line=new List<Vector3>();
        readonly List<Lot> row=new List<Lot>();
        Vector3[] lineBuffer=Array.Empty<Vector3>();
        Vector2 anchor;
        Lot moving, candidate;
        Stroke picked;
        Transform preview;
        int signature;
        bool shift;
        bool planting;
        public Tool tool {get;private set;}
        public Kind item {get;private set;}
        public Ink ink {get;private set;}
        public bool drawing {get;private set;}
        public bool visible {get;private set;}
        public bool IsPaint=>tool==Tool.Road || tool==Tool.Water || tool==Tool.Earth;
        public float width=2.1f;
        public float angle;
        public int dye, style;
        public string problem="";
        public string note="";
        public string readout="";
        public Vector2 cursor;
        public int CaughtId=>candidate==null?0:candidate.id;
        public Lot Target=>candidate;

        public Brush(World host)
        {
            world=host;
            color=new Material(Art.Finish("Guide"));
            LineRenderer Make(string name)
            {
                var t=Art.Node(name,host.root);
                t.gameObject.layer=8;
                var r=t.gameObject.AddComponent<LineRenderer>();
                r.sharedMaterial=color;
                r.alignment=LineAlignment.View;
                r.useWorldSpace=true;
                r.numCornerVertices=5;
                r.numCapVertices=5;
                r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows=false;
                r.enabled=false;
                return r;
            }
            rim=Make("Footprint");
            ribbon=Make("Brush stroke");
        }
        public void Dispose()
        {
            if(Application.isPlaying)UnityEngine.Object.Destroy(color);
            else UnityEngine.Object.DestroyImmediate(color);
        }

        public void Choose(Tool mode)
        {
            Cancel();
            tool=mode;
            dye=0;
            angle=0;
            style=0;
            switch(mode)
            {
                case Tool.House:item=Kind.Cottage;break;
                case Tool.Road:Line(Ink.Path);break;
                case Tool.Water:Line(Ink.Stream);break;
                case Tool.Earth:Line(Ink.Raise);break;
                case Tool.Garden:item=Kind.Cherry;break;
                case Tool.Yard:item=Kind.Bench;break;
            }
        }

        public void Select(Kind kind)
        {
            Choose(kind.House()?Tool.House:kind.Botanical()?Tool.Garden:Tool.Yard);
            item=kind;
        }

        public void Line(Ink type,int variant=0)
        {
            Cancel();
            ink=type;
            style=variant;
            switch(type)
            {
                case Ink.Path:tool=Tool.Road; width=2.17f; break;
                case Ink.Stream:tool=Tool.Water; width=3.04f; break;
                case Ink.Pond:tool=Tool.Water; width=5.1f; break;
                default:tool=Tool.Earth; width=4.85f;break;
            }
        }

        public void Rotate(float degrees=90)
        {
            angle=Repeat(angle+degrees,360);
            if(visible)Hover(cursor,shift);
        }

        public void Pigment()
        {
            dye=(dye+1)%Models.glaze.Length;
            if(visible)Hover(cursor,shift);
        }

        public void Adjust(float amount)
        {
            width=Clamp(width+amount,1.28f,tool==Tool.Road?4.27f:10.5f);
            if(visible)Hover(cursor,shift);
        }

        public void Hide()
        {
            if(preview)preview.gameObject.SetActive(false);
            rim.enabled=ribbon.enabled=false;
            visible=false;
            readout="";
        }

        public void Cancel()
        {
            drawing=false;
            moving=candidate=null;
            picked=null;
            planting=false;
            input.Clear();
            row.Clear();
            problem="";
            Hide();
            if(preview)Art.Remove(preview);
            preview=null;
        }

        Vector2 Snap(Vector2 p)
        {
            if(shift) return p;
            if(tool==Tool.Road || tool==Tool.Water && ink==Ink.Stream)
            {
                foreach(var s in world.town.map.strokes)
                {
                    if(s.ink!=ink)continue;
                    if((p-s.points[0]).sqrMagnitude<.74f)return s.points[0];
                    if((p-s.points[s.points.Length-1]).sqrMagnitude<.74f)return s.points[s.points.Length-1];
                }
                if(tool==Tool.Road)
                    foreach(var o in world.town.map.lots)
                        if(o.kind.House() && (o.Door-p).sqrMagnitude<1.25f)return o.Door;
                return p;
            }
            if(item==Kind.Fence && tool==Tool.Yard)
                foreach(var o in world.town.map.lots)
                {
                    if(o.kind!=Kind.Fence)continue;
                    Vector2 v=Vector2.right.Turn(angle)*2;
                    if((p-o.at-v).sqrMagnitude<.43f)return o.at+v;
                    if((p-o.at+v).sqrMagnitude<.43f)return o.at-v;
                }
            return new Vector2(Round(p.x*4),Round(p.y*4))*.25f;
        }

        Lot Hit(Vector2 p,int id)
        {
            if(id>0)return world.town.map.Find(id);
            var all=world.town.map.lots;
            for(int i=all.Count-1;i>=0;i--)
                if(world.models.Get(all[i].id) && all[i].Distance(p)<.22f)return all[i];
            return null;
        }
        Stroke Pick(Vector2 p)
        {
            var list=world.town.map.strokes;
            for(int j=0;j<=2;j++)
            for(int i=list.Count-1;i>=0;i--)
            {
                var s=list[i];
                if((s.ink==Ink.Path?0:s.Water?1:2)==j && s.Touch(p,.17f))return s;
            }
            return null;
        }

        public void Begin(Vector2 p,bool precise=false,int objectId=0)
        {
            if(tool==Tool.Survey)return;
            shift=precise;
            drawing=true;
            note="";
            input.Clear(); row.Clear();
            anchor=Snap(p);
            input.Add(anchor);
            if(tool==Tool.Move || tool==Tool.Erase)
            {
                moving=Hit(p,objectId);
                picked=moving==null?Pick(p):null;
                if(moving!=null)
                {
                    angle=moving.yaw;
                    dye=moving.dye;
                }
            }
            planting=tool==Tool.Garden || (tool==Tool.Yard && item==Kind.Fence);
            Hover(p,precise,objectId);
        }

        public void Hover(Vector2 p,bool precise=false,int objectId=0)
        {
            if(tool==Tool.Survey)return;
            shift=precise;
            cursor=Snap(p);
            visible=true;
            problem=Field.Inside(cursor)?"":"bounds";
            readout="";
            ribbon.enabled=false;
            if(IsPaint)
            {
                if(drawing && ink!=Ink.Pond && (cursor-input[input.Count-1]).sqrMagnitude>.26f)input.Add(cursor);
                float w=StrokeWidth();
                Circle(drawing && ink==Ink.Pond?anchor:cursor,w*.5f);
                if(drawing && ink!=Ink.Pond)
                {
                    line.Clear();
                    foreach(var q in input)line.Add(High(q));
                    line.Add(High(cursor));
                    DrawLine(w*.74f);
                }
                readout=$"{w:F1} m";
            }
            else if(tool==Tool.Erase || tool==Tool.Move && (!drawing || moving==null))
            {
                var over=drawing?moving:Hit(p,objectId);
                if(over!=null)Foot(over);
                else
                {
                    Circle(cursor,.54f);
                    Stroke stroke=drawing?picked:Pick(cursor);
                    if(stroke!=null)
                    {
                        line.Clear();
                        foreach(var q in stroke.points)line.Add(High(q));
                        DrawLine(stroke.width*.63f);
                    }
                }
            }
            else
            {
                candidate=CreateCandidate();
                problem=world.field.Validate(candidate,world.town.map);
                if(candidate.kind.House())readout=$"{candidate.size.x:F1} × {candidate.size.y:F1} m";
                if(planting && drawing)
                {
                    float separation=item.Tree()?4.26f:item==Kind.Fence?1.99f:item.Soft()?.81f:1.68f;
                    if(row.Count==0 || (cursor-row[row.Count-1].at).magnitude>=separation)
                        if(problem=="" && !row.Exists(o=>o.Overlaps(candidate,item==Kind.Fence?-.015f:.04f)))
                            row.Add(candidate.Copy());
                    if(row.Count>1)
                    {
                        line.Clear();
                        foreach(var o in row)line.Add(High(o.at));
                        DrawLine(.12f);
                        readout=row.Count+" ×";
                    }
                }
                Foot(candidate);
                Ghost();
            }
            var shade=problem!="" || tool==Tool.Erase?new Color(1,.21f,.12f,.96f):
                tool==Tool.Water?new Color(.39f,.94f,1,.94f):new Color(.52f,1,.75f,.95f);
            color.SetColor("_Tone",shade);
        }

        Vector3 High(Vector2 p)=>p.Up(Max(.05f,world.field.Height(p))+.095f);
        void DrawLine(float w)
        {
            ribbon.enabled=true;
            ribbon.widthMultiplier=w;
            int count=line.Count;
            if(lineBuffer.Length<count)lineBuffer=new Vector3[Math.Max(count,lineBuffer.Length*2)];
            line.CopyTo(lineBuffer,0);
            ribbon.positionCount=count;
            ribbon.SetPositions(lineBuffer);
        }

        void Circle(Vector2 p,float r)
        {
            for(int i=0;i<loop.Length;i++)
                loop[i]=High(p+new Vector2(Cos(i*PI/24),Sin(i*PI/24))*r);
            rim.enabled=true;
            rim.positionCount=loop.Length;
            rim.widthMultiplier=.063f;
            rim.SetPositions(loop);
        }
        void Foot(Lot lot)
        {
            for(int i=0;i<5;i++)
            {
                var v=new Vector2(i%4==0 || i%4==3?-.5f:.5f,i%4<2?-.5f:.5f);
                box[i]=High(lot.at+(lot.size*v).Turn(lot.yaw));
            }
            rim.enabled=true;
            rim.positionCount=5;
            rim.widthMultiplier=.083f;
            rim.SetPositions(box);
        }

        float StrokeWidth()
        {
            if(ink==Ink.Pond && drawing && Vector2.Distance(cursor,anchor)>.23f)
                return Clamp(Vector2.Distance(cursor,anchor)*2,2.1f,16);
            return width;
        }

        Lot CreateCandidate()
        {
            bool move=tool==Tool.Move;
            var lot=move?moving.Copy():Lot.Make(item,cursor,world.town.serial+row.Count,world.town.day);
            lot.at=cursor;
            lot.yaw=angle;
            lot.dye=dye;
            lot.natural=false;
            if(!move)
            {
                lot.variant=lot.id%3;
                if(item.House() && drawing && (anchor-cursor).sqrMagnitude>.2f)
                {
                    Vector2 offset=(cursor-anchor).Turn(-angle);
                    var standard=item.Extent();
                    float x=Clamp(Abs(offset.x),standard.x*.72f,standard.x*1.34f+(item==Kind.Windmill?0:2.9f));
                    float z=Clamp(Abs(offset.y),standard.y*.73f,standard.y*1.31f+2.64f);
                    lot.size=new Vector2(x,z);
                    if(item==Kind.Windmill)lot.size.x=Clamp(x,4.5f,6.78f);
                    lot.at=anchor+(.5f*new Vector2(lot.size.x*Sign(offset.x),z*Sign(offset.y))).Turn(angle);
                }
            }
            lot.altitude=world.field.LotBase(lot);
            return lot;
        }

        void Ghost()
        {
            int code=HashCode.Combine(candidate.kind,candidate.size,candidate.variant);
            if(!preview || code!=signature)
            {
                if(preview)Art.Remove(preview);
                preview=world.models.Create(candidate,true);
                signature=code;
                foreach(var r in preview.GetComponentsInChildren<Renderer>())
                {
                    r.gameObject.layer=8;
                    r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                }
            }
            preview.gameObject.SetActive(true);
            preview.localPosition=candidate.at.Up(candidate.altitude+.065f);
            preview.localRotation=Quaternion.Euler(0,candidate.yaw,0);
            world.models.Recolor(preview,dye,true,problem=="");
        }

        public bool Release(Vector2 p,bool precise=false)
        {
            if(!drawing)return false;
            Hover(p,precise);
            var town=world.town;
            Plan plan=town.map;
            bool done=false, geometry=true;
            int pulse=0;
            if(tool==Tool.Erase)
            {
                if(moving!=null || picked!=null)
                {
                    world.edits.Before(plan);
                    if(moving!=null)
                    {
                        plan.lots.Remove(moving);
                        geometry=moving.kind.House();
                    }
                    else if(!shift || !CutBridge(picked,anchor))plan.strokes.Remove(picked);
                    note=note==""?"erased":note;
                    done=true;
                }
            }
            else if(IsPaint && problem=="")
            {
                if(ink!=Ink.Pond && Vector2.Distance(cursor,input[input.Count-1])>.075f)input.Add(cursor);
                if(input.Count<2 && (ink==Ink.Path || ink==Ink.Stream))problem="longer";
                float w=StrokeWidth();
                var points=Stroke.Sample(input);
                foreach(var q in points)
                {
                    if(!Field.Inside(q)){problem="bounds"; break;}
                    foreach(var o in plan.lots)
                    {
                        if(!o.kind.House())continue;
                        if(o.Distance(q)<(ink==Ink.Path?-.23f:w*.5f+.4f))
                        { problem="blocked"; break; }
                    }
                    if(problem!="")break;
                }
                if(problem=="")
                {
                    world.edits.Before(plan);
                    plan.strokes.Add(new Stroke{id=town.serial++,ink=ink,style=style,width=w,points=points});
                    done=true;
                }
            }
            else if(planting && row.Count>0)
            {
                world.edits.Before(plan);
                foreach(var o in row)
                {
                    o.id=town.serial++;
                    plan.lots.Add(o);
                }
                pulse=row[row.Count-1].id;
                geometry=false;
                done=true;
            }
            else if(problem=="" && candidate!=null && (tool!=Tool.Move || moving!=null))
            {
                world.edits.Before(plan);
                if(moving!=null)plan.lots.Remove(moving);
                else town.serial++;
                plan.lots.Add(candidate);
                pulse=candidate.id;
                geometry=candidate.kind.House();
                done=true;
            }
            if(done)
            {
                int count=world.field.spans.Count;
                world.Rebuild(pulse,geometry);
                if(world.field.spans.Count>count)note="bridge";
            }
            else note=problem==""?"nothing":problem;
            Cancel();
            return done;
        }

        bool CutBridge(Stroke road,Vector2 p)
        {
            foreach(var span in world.field.spans)
            {
                if(span.road!=road || !Array.Exists(span.line,v=>(v.Flat()-p).magnitude<span.half+.18f)) continue;
                var town=world.town;
                town.map.strokes.Remove(road);
                void Keep(int at,int count)
                {
                    if(count<2)return;
                    var part=new Vector2[count];
                    Array.Copy(road.points,at,part,0,count);
                    town.map.strokes.Add(new Stroke{id=town.serial++,points=part,ink=road.ink,width=road.width,style=road.style});
                }
                Keep(0,span.start+1);
                Keep(span.end,road.points.Length-span.end);
                note="unbridged";
                return true;
            }
            return false;
        }

        public bool Undo(bool redo)
        {
            Cancel();
            if(!world.edits.Step(world.town,redo))return false;
            world.Rebuild();
            return true;
        }
    }
}
