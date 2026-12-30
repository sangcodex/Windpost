using System;
using System.Collections.Generic;
using UnityEngine;

namespace Windpost
{
    public enum Kind
    {
        Cottage, Court, PostOffice, Windmill, Cherry, Birch, Fir, Willow, Bush, Hydrangea,
        Meadow, Daisies, Lupine, RockA, MossStone, Bench, Postbox, Lamp, Fence, Well, Pot, Dock, Waterwheel
    }

    public enum Ink { Path, Stream, Pond, Raise, Lower }

    public static class Footprint
    {
        public static bool House(this Kind k) => k<=Kind.Windmill;
        public static bool Tree(this Kind k) => k>=Kind.Cherry && k<=Kind.Willow;
        public static bool Soft(this Kind k) => k>=Kind.Meadow && k<=Kind.Lupine;
        public static bool Botanical(this Kind k) => k>=Kind.Cherry && k<=Kind.MossStone;
        public static bool Useful(this Kind k) =>
            k.House() || k==Kind.Postbox || k==Kind.Lamp || k==Kind.Bench || k==Kind.Well || k==Kind.Dock;
        public static Vector2 Extent(this Kind k)
        {
            switch (k)
            {
                case Kind.Cottage: return new Vector2(5.6f,4.6f);
                case Kind.Court: return new Vector2(7,6);
                case Kind.PostOffice: return new Vector2(8.4f,6.3f);
                case Kind.Windmill: return Vector2.one*5.2f;
                case Kind.Bench: return new Vector2(2.06f,.71f);
                case Kind.Lamp: return Vector2.one*.39f;
                case Kind.Fence: return new Vector2(2,.14f);
                case Kind.Postbox: return new Vector2(.69f,.62f);
                case Kind.Well: return Vector2.one*2;
                case Kind.Waterwheel: return new Vector2(4.7f,2.28f);
                case Kind.Dock: return new Vector2(2.85f,6.2f);
                case Kind.RockA: return new Vector2(1.35f,1.13f);
                case Kind.MossStone: return new Vector2(1.78f,1.48f);
                case Kind.Bush: case Kind.Hydrangea: return Vector2.one*1.06f;
                case Kind.Pot: return Vector2.one*.59f;
                default: return Vector2.one*(k.Tree()?.86f:.64f);
            }
        }

        public static Vector2 Turn(this Vector2 point,float degrees)
        {
            float radians=degrees*Mathf.Deg2Rad;
            float c=Mathf.Cos(radians), s=Mathf.Sin(radians);
            return new Vector2(point.x*c+point.y*s,point.y*c-point.x*s);
        }
        public static Vector3 Up(this Vector2 p,float height) => new Vector3(p.x,height,p.y);
        public static Vector2 Flat(this Vector3 p) => new Vector2(p.x,p.z);
        public static Vector2 Side(this Vector2 v) => new Vector2(v.y,-v.x);
        public static float BoxDistance(Vector2 p,Vector2 half)
        {
            float x=Mathf.Abs(p.x)-half.x, y=Mathf.Abs(p.y)-half.y;
            return Mathf.Min(Mathf.Max(x,y),0f)+Mathf.Sqrt(Mathf.Max(x,0)*Mathf.Max(x,0)+Mathf.Max(y,0)*Mathf.Max(y,0));
        }
    }

    [Serializable]
    public sealed class Lot
    {
        public int id, born, dye, variant;
        public Kind kind;
        public Vector2 at, size;
        public float yaw, altitude;
        public bool natural;
        public Lot Copy() => (Lot)MemberwiseClone();
        public Vector2 Forward => Vector2.up.Turn(yaw);
        public Vector2 Scale => size/kind.Extent();
        public bool HasWing => (kind==Kind.Cottage || kind==Kind.PostOffice || kind==Kind.Court) && size.x>kind.Extent().x+1.83f;
        public bool HasPorch => kind.House() && size.y>kind.Extent().y+1.94f;
        public float SideSpace=>HasWing?Mathf.Min(kind==Kind.Cottage?3.13f:3.46f,size.x-kind.Extent().x*.95f):0;
        public float BackSpace=>HasPorch?Mathf.Min(3.3f,size.y-kind.Extent().y*.95f):0;
        public Vector2 MainOffset=>new Vector2(SideSpace,BackSpace)*.5f;
        public Vector2 MainSize=>size-MainOffset*2;
        public Vector2 Door
        {
            get
            {
                float offset=kind==Kind.PostOffice?-.55f:kind==Kind.Court?2:0;
                return at+new Vector2(MainOffset.x+offset*MainSize.x/kind.Extent().x,size.y*.5f+1.38f).Turn(yaw);
            }
        }

        public float Distance(Vector2 p) => LocalDistance((p-at).Turn(-yaw));
        public float LocalDistance(Vector2 p)
        {
            if (HasWing || HasPorch) return Footprint.BoxDistance(p,size*.5f);
            if (kind==Kind.Windmill)
                return ((p/size).magnitude-.5f)*Mathf.Min(size.x,size.y);
            if (kind==Kind.Court)
            {
                Vector2 s=Scale;
                return Mathf.Min(Footprint.BoxDistance(p-new Vector2(0,-1.3f)*s,new Vector2(3.5f,1.7f)*s),
                    Footprint.BoxDistance(p-new Vector2(2,1.7f)*s,new Vector2(1.5f,1.3f)*s),
                    Footprint.BoxDistance(p-new Vector2(-1.5f,.72f)*s,new Vector2(1.7f,.34f)*s));
            }
            return Footprint.BoxDistance(p,size*.5f);
        }

        public float Radius => size.magnitude*.5f;
        public static Lot Make(Kind k, Vector2 center, int id, int day, float angle=0)
        {
            return new Lot {kind=k,at=center,size=k.Extent(),id=id,born=day,yaw=angle};
        }

        public bool Overlaps(Lot other,float padding)
        {
            Vector2 delta=other.at-at;
            float limit=Radius+other.Radius+Mathf.Abs(padding);
            if (delta.sqrMagnitude>limit*limit) return false;
            var a=Forward;
            var b=other.Forward;
            for (int i=0;i<4;i++)
            {
                Vector2 axis=i==0?a:i==1?a.Side():i==2?b:b.Side();
                float reach=(Mathf.Abs(Vector2.Dot(axis,a))*size.y+Mathf.Abs(Vector2.Dot(axis,a.Side()))*size.x+
                             Mathf.Abs(Vector2.Dot(axis,b))*other.size.y+Mathf.Abs(Vector2.Dot(axis,b.Side()))*other.size.x)*.5f;
                if (Mathf.Abs(Vector2.Dot(delta,axis))>=reach+padding) return false;
            }
            return true;
        }
    }

    [Serializable]
    public sealed class Stroke
    {
        public int id, style;
        public Ink ink;
        public float width;
        public Vector2[] points;
        public bool Water => ink==Ink.Stream || ink==Ink.Pond;
        public bool Sculpt => ink==Ink.Raise || ink==Ink.Lower;
        public bool Touch(Vector2 p,float extra=.1f)
        {
            float limit=width*.5f+extra;
            foreach(var sample in points)
                if((p-sample).sqrMagnitude<limit*limit) return true;
            return false;
        }
        public static Vector2[] Sample(IList<Vector2> points,float interval=.275f)
        {
            var result=new List<Vector2> {points[0]};
            float carry=0;
            Vector2 prev=points[0];
            for(int i=0;i<points.Count-1;i++)
            {
                Vector2 b=points[i], c=points[i+1];
                Vector2 a=i>0?points[i-1]:b;
                Vector2 d=i<points.Count-2?points[i+2]:c;
                int n=Mathf.Max(4,Mathf.CeilToInt(Vector2.Distance(b,c)*3f/interval));
                for(int j=1;j<=n;j++)
                {
                    float t=(float)j/n;
                    Vector2 sample=.5f*(2*b+t*(c-a+t*(2*a-5*b+4*c-d+t*(-a+3*b-3*c+d))));
                    float dist=Vector2.Distance(prev,sample);
                    while(carry+dist>=interval && dist>1e-6f)
                    {
                        prev=Vector2.Lerp(prev,sample,(interval-carry)/dist);
                        result.Add(prev);
                        carry=0;
                        dist=Vector2.Distance(prev,sample);
                    }
                    carry+=dist;
                    prev=sample;
                }
            }
            if(carry>.1f) result.Add(prev);
            else if(result.Count>1) result[result.Count-1]=prev;
            return result.ToArray();
        }
    }

    [Serializable]
    public sealed class Plan
    {
        public List<Lot> lots=new List<Lot>();
        public List<Stroke> strokes=new List<Stroke>();
        public Lot Find(int id) => lots.Find(o=>o.id==id);
    }

    [Serializable]
    public sealed class Letter
    {
        public int day, season, house, trees;
        public Kind kind;
        public float hour, distance;
        public bool read, crossed;
    }

    [Serializable]
    public sealed class ResidentMemory
    {
        public string key;
        public Vector2 at;
        public float heading;
        public int seat, next;
        public Vector2[] route;
        public float pause;
        public bool carrying;
        public float distance, delay, elapsed;
        public int stage;
        public bool bridge;
    }

    [Serializable]
    public sealed class Town
    {
        public int version=2, layout, seed=116, serial=1, season, day=1, affinity, weather;
        public float hour=15.6f;
        public bool starter=true, lamp;
        public string saved;
        public Vector2 focus, spawn=new Vector2(4.16f,2.42f);
        public float heading=14f, elevation=32f, zoom=54f;
        public float[] legacyRock;
        public Plan map=new Plan();
        public List<Letter> mail=new List<Letter>();
        public List<ResidentMemory> actors=new List<ResidentMemory>();

        public Lot Add(Kind kind,float x,float z,float yaw=0,int dye=0,int variant=0,bool natural=false)
        {
            var o=Lot.Make(kind,new Vector2(x,z),serial++,natural?-1:day,yaw);
            o.natural=natural;
            o.dye=dye;
            o.variant=variant;
            map.lots.Add(o);
            return o;
        }

        public Stroke Mark(Ink ink,float width,int style,params Vector2[] points)
        {
            var s=new Stroke { id=serial++,ink=ink,width=width,style=style,points=Stroke.Sample(points) };
            map.strokes.Add(s);
            return s;
        }
    }

    public sealed class History
    {
        readonly List<string> undo=new List<string>();
        readonly List<string> redo=new List<string>();
        public bool CanUndo=>undo.Count>0;
        public bool CanRedo=>redo.Count>0;
        public void Before(Plan plan)
        {
            undo.Add(JsonUtility.ToJson(plan));
            redo.Clear();
            if(undo.Count>64) undo.RemoveAt(0);
        }
        public bool Step(Town town, bool forward)
        {
            var src=forward?redo:undo;
            if(src.Count==0) return false;
            var dst=forward?undo:redo;
            dst.Add(JsonUtility.ToJson(town.map));
            town.map=JsonUtility.FromJson<Plan>(src[src.Count-1]);
            src.RemoveAt(src.Count-1);
            return true;
        }
    }
}
