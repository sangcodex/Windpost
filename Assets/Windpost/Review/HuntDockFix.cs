using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator DockSession(bool resume=false)
        {
            if(hunt!=null && hunt.Running)
            {
                hunt.Leave();
                yield return Wait(9);
            }
            Tap("hunt");
            hunt.Begin(resume,false,false);
            hunt.CameraYaw=0;
            yield return Wait(12);
            Check(hunt.Running && (resume || VoyageCoast.works.Count==0),"Dock test voyage");
        }

        static void CheckDockRepairs()
        {
            var t=new TideState();
            var pier=new Wharf{type=Pier,at=new Vector2(6,20),netDelay=7};
            var spare=new Wharf{type=Pier,at=new Vector2(6,20)};
            t.Vacate(pier);
            t.Replenish(4);
            Check(t.Valid() && t.Recovering(spare),"immediate replacement net");
            spare.at.x+=1.87f;
            Check(!t.Recovering(spare),"adjacent net");
            spare.at=pier.at;
            t.Replenish(3);
            Check(!t.Recovering(spare) && t.rested.Count==0,"net left waiting");
            t.rested.Add(new TideState.NetRest{at=new Vector2(float.NaN,0),left=1});
            Check(!t.Valid(),"invalid net coordinate");
            t.rested.Clear();
            int[] previous=null;
            foreach(var kind in new[]{Gate,ChainGate,Drawbridge,TidePump})
                for(int level=Wharf.Service;level>0;level--)
                    t.Refit(new Wharf{type=kind,wear=level},true,ref previous);
            Check(t.Valid() && previous.Length==0,"unrecoverable gear");
            previous=null;
            foreach(var kind in new[]{Gate,ChainGate,Drawbridge,TidePump})
                for(int i=1;i<=Wharf.Service;i++)
                {
                    var gear=new Wharf{type=kind};
                    t.Refit(gear,false,ref previous);
                    Check(gear.wear==i,"free repair "+kind);
                }
            Check(t.Valid() && t.AvailableWear(Gate)==0,"duplicate mechanism");
            t.fittings=previous;
            Check(t.Valid() && t.AvailableWear(Gate)==1,"lost mechanism on undo");
            t.fittings[0]=-1;
            Check(!t.Valid(),"negative spare parts");
        }

        static void CheckDockDecks()
        {
            var a=new Wharf{type=OakFloor,datum=68};
            var b=new Wharf{type=StoneFloor,datum=86,lift=1};
            Check(a.Overlaps(b) && b.Overlaps(a),"stacked foundation");
            b.at.y=4;
            Check(!a.Overlaps(b),"neighbouring foundations");
            b.at=Vector2.zero;b.tier=1;b.datum=68;
            Check(!a.Overlaps(b) && !b.Piled && b.Soffit>3.12f,"upper floor");
            var steps=new Wharf{type=OakStair,datum=68};
            var roof=new Wharf{type=Gable,tier=1,datum=68};
            for(int yaw=0;yaw<360;yaw+=3)
            {
                steps.yaw=roof.yaw=yaw;
                roof.at=steps.Forward*4;
                Check(steps.BlocksLanding(roof),"roof blocks exit "+yaw);
                roof.at+=steps.Axis*4;
                Check(!steps.BlocksLanding(roof),"safe roof rejected "+yaw);
            }
        }

        IEnumerator HuntDockFix()
        {
            HuntBuildingAudit.Run();
            CheckDockRepairs();
            CheckDockDecks();
            yield return DockSession();
            yield return DockPlans();
            yield return DockSession();
            yield return DockHeights();
            yield return DockSession();
            yield return DockFittings();
            yield return DockSession();
            yield return DockMarina();
            foreach(var roof in new[]{OakFloor,StoneFloor})
            {
                yield return DockSession();
                yield return DockSpan(roof);
            }
            Debug.Log("RUNE_DOCKFIX_OK wood=1 stone=1 pilot=1 landing=1 plans=1 copy=1 move=1 wear=1 net=1 berth=1 raised=1 paint=1 restored=1");
        }

        IEnumerator DockPlans()
        {
            yield return Design(Part(OakFloor,8,19));
            yield return Design(Part(OakFloor,8,27));
            var tide=VoyageCoast;
            var parts=tide.works;
            int high=parts[0].datum,low=parts[1].datum;
            Check(high==130 && low==68,"Benchmarks "+high+" "+low);
            yield return Design(Part(LampChair,9,20));
            yield return Design(Part(OakPanel,8,21));
            int money=hunt.State.wood;
            var undo=new WorksInput{command=4};
            foreach(bool reverse in new[]{false,true})
            {
                int from=reverse?28:20,to=reverse?20:28;
                var corner=new Vector2(8,from);
                yield return Design(new WorksInput{command=7,corner=corner,at=corner+new Vector2(2,1)});
                Check(tide.pattern.Count==2 && tide.designer==1,"Drawing author");
                var cmd=new WorksInput{command=8,at=new Vector2(8,to),basis=tide.drawing};
                yield return Design(cmd);
                int level=reverse?high:low;
                Check(parts.Count==6 && parts[^1].datum==level && parts[^2].datum==level && hunt.State.wood==money-3,"Rebase failed");
                yield return Design(cmd,"works.overlap");
                yield return Design(undo);
                cmd.command=11;
                yield return Design(cmd);
                Check(parts.Count==4 && parts[^1].datum==level && parts[^2].datum==level && hunt.State.wood==money,"Move changed cost");
                if(reverse)yield return Design(undo);
            }
            // A quarter-turn puts the copied panel on the east edge of the high deck.
            yield return Design(new WorksInput{command=8,at=new Vector2(9,19),yaw=90,basis=tide.drawing});
            Check(parts[^1].datum==high && parts[^1].yaw==90 && parts[^1].at==new Vector2(10,19),"Rotation");
            yield return Design(undo);
            Check(hunt.Save(),"Save moved chairs");
            yield return DockSession(true);
            tide=VoyageCoast;
            Check(tide.works.Count==4 && tide.works[3].datum==low && tide.designer==1 && hunt.State.wood==money,"Lost drawing on disk");
            var sea=hunt.Tides;
            PlugIn();
            yield return Stroke(Key.B);
            sea.PanCamera(new Vector2(8,3));
            yield return Wait(18);
            yield return Stroke(Key.P);
            var pixel=lens.WorldToScreenPoint(new Vector3(8,sea.Ocean,20));
            yield return PointMouse(pixel);
            Check(sea.Printing && !sea.Blocked && sea.PlanCost==3,"Rebase preview "+sea.Instruction+" at "+sea.Guide.at);
            yield return Still("01-drawing");
            yield return PointMouse(pixel,true);
            Check(tide.works.Count==6 && tide.works[5].datum==high,"Rebase committed elsewhere");
            yield return Stroke(Key.Z);
            yield return Stroke(Key.B);
            Unplug();
            Debug.Log($"RUNE_DOCK_PLAN high={high} low={low} cost={money-hunt.State.wood} turn=90 count={tide.works.Count}");
        }

        IEnumerator DockHeights()
        {
            yield return Design(Part(OakFloor,8,24));
            for(int n=1;n<=3;n++)
            {
                var raised=Part(StoneFloor,8,24);raised.lift=n;
                yield return Design(raised,"works.overlap");
            }
            yield return Design(Part(OakStair,8,24));
            yield return Design(Part(Gable,8,28,0,1),"dockfix.landing");
            yield return Design(Part(OakFloor,8,28,0,1));
            var parts=VoyageCoast.works;
            var old=new TideState{next=4};
            foreach(var piece in parts)old.works.Add(piece);
            old.works[2]=new Wharf{type=Gable,id=3,at=parts[2].at,datum=68,tier=1,onDeck=true};
            old.works.Add(new Wharf{type=OakFloor,id=old.next++,at=parts[0].at,datum=86,lift=1});
            Check(JsonUtility.FromJson<TideState>(JsonUtility.ToJson(old)).Valid(),"Legacy roof or piled floor unreadable");
            var neighbor=Part(StoneFloor,8,20);neighbor.lift=1;
            yield return Design(neighbor);
            Check(parts.Count==4 && parts[3].datum==86,"Valid adjacent pile");
            var lamp=Part(Lantern,8,16);lamp.lift=3;
            yield return Design(lamp);
            var dye=Adjust(parts[^1],12);dye.dye=2;
            yield return Design(dye);
            var pier=Part(Pier,8,35);pier.lift=3;pier.dye=3;
            yield return Design(pier);
            foreach(var w in new[]{parts[^1],parts[^2]})
            {
                var ledger=new MaterialPropertyBlock();
                var tag=System.Array.Find(hunt.Root.GetComponentsInChildren<PlotAnchor>(),a=>a.Art.source.id==w.id);
                float foot=999;
                foreach(var renderer in tag.GetComponentsInChildren<MeshRenderer>())
                {
                    renderer.GetPropertyBlock(ledger);
                    Vector4 expected=WharfArt.DyeTint(w.dye).linear;
                    expected.w=.86f;
                    Check((ledger.GetVector("_Lacquer")-expected).sqrMagnitude<.00001f,"Paint "+w.type);
                    foot=Min(foot,renderer.bounds.min.y);
                }
                float ground=hunt.World.field.Ground(w.at);
                Debug.Log($"RUNE_DOCK_PILE piece={w.type} bottom={foot:F3} bed={ground:F3} dye={w.dye}");
                Check(foot<ground-.05f,"Floating extension "+w.type);
            }
            yield return WalkTo(7,16);
            hunt.CameraYaw=43;
            yield return Still("02-lamp",12);
            hunt.CameraYaw=0;
            hunt.Warp(0,parts[^1].at.Up(1.28f));
            yield return Still("03-pier",15);

            // Emulate a pre-fix layout in this proof voyage only, then use
            // the normal archive and restoration path to dismantle it.
            hunt.Warp(0,new Vector3(0,1.2f,16));
            VoyageCoast.works=old.works;
            VoyageCoast.next=old.next;
            VoyageCoast.dock=0;
            VoyageCoast.Changed();
            hunt.State.wood=66;
            Check(hunt.Save(),"Store historic construction");
            yield return DockSession(true);
            parts=VoyageCoast.works;
            Check(parts.Count==4 && parts[2].type==Gable && parts[3].lift==1,"Lost historic construction");
            yield return Design(Adjust(parts[2],2));
            yield return Design(Adjust(parts[2],2));
            yield return Design(Part(OakFloor,8,28,0,1));
            Check(hunt.State.wood==70 && hunt.State.Valid(),"Legacy salvage");
            Debug.Log($"RUNE_DOCK_LEGACY deck={parts[2].Elevation:F2} wood={hunt.State.wood}");
        }
    }
}
