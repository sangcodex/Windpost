using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator DockFittings()
        {
            yield return Design(Part(Dam,6,24));
            yield return Design(Part(Gate,10,24));
            var gate=VoyageCoast.works[1];
            for(int n=0;n<12;n++)
            {
                yield return Design(Adjust(gate,3));
                yield return Wait(70);
            }
            Check(gate.wear==6 && hunt.Tides.Sealed,"Mechanism exercise");
            var tint=Adjust(gate,12);tint.dye=2;
            yield return Design(tint);
            gate=VoyageCoast.works[^1];
            Check(gate.wear==6,"Free repair on paint");
            var change=Adjust(gate,6);change.at.y+=5;
            yield return Design(change);
            Check(VoyageCoast.works[^1].wear==6,"Free repair on move");
            yield return Design(new WorksInput{command=4});
            yield return Design(new WorksInput{command=7,corner=new Vector2(6,24),at=gate.at});
            yield return Design(new WorksInput{command=14,basis=VoyageCoast.drawing,at=gate.at});
            Check(VoyageCoast.AvailableWear(Gate)==6 && hunt.State.wood==80,"Batch salvage");
            yield return Design(new WorksInput{command=4});
            Check(VoyageCoast.AvailableWear(Gate)==0 && VoyageCoast.works[1].wear==6,"Double salvage");
            yield return Design(Adjust(gate,2));
            Check(VoyageCoast.AvailableWear(Gate)==6 && hunt.State.wood==76,"Dismantled gear missing");
            yield return Design(Part(Gate,10,24));
            Check(VoyageCoast.AvailableWear(Gate)==0 && VoyageCoast.works[^1].wear==6,"Free mechanism");
            yield return Design(new WorksInput{command=4});
            Check(VoyageCoast.AvailableWear(Gate)==6 && hunt.Save(),"Lost stored gear");
            yield return DockSession(true);
            Check(VoyageCoast.AvailableWear(Gate)==6,"Reload erased wear");
            PlugIn();
            var sea=hunt.Tides;
            yield return Stroke(Key.B);
            sea.PanCamera(new Vector2(8,10));
            yield return Stroke(Key.Digit2);
            yield return Wait(18);
            yield return PointMouse(lens.WorldToScreenPoint(new Vector3(10,sea.Ocean,24)));
            Check(sea.Instruction==hunt.T("dockfix.fit",63),"Repair warning "+sea.Instruction);
            yield return Still("05-refit");
            yield return Stroke(Key.P);
            yield return PointMouse(lens.WorldToScreenPoint(new Vector3(6,sea.Ocean,30)));
            Check(!sea.Blocked && sea.Instruction==hunt.T("dockfix.plan",1) && sea.PlanCost==11,
                "Group repair warning "+sea.Instruction);
            yield return Still("06-forecast");
            yield return Stroke(Key.B);
            Unplug();
            yield return Design(Part(Gate,10,24));
            gate=VoyageCoast.works[^1];
            Check(gate.wear==6 && hunt.Tides.Sealed,"Wrong fitting on reload");
            yield return Design(Adjust(gate,13));
            yield return Design(Adjust(gate,13),"works.sound");
            yield return Design(Part(Pier,6,20));
            yield return WalkTo(6,16);
            yield return WalkTo(6,17.35f,1.11f,.04f);
            PlugIn();
            yield return Stroke(Key.J);
            Unplug();
            Debug.Log($"RUNE_DOCK_HAUL pos={Traveler.pos:F3} fish={Traveler.fish} notice={Traveler.notice}");
            Check(Traveler.fish==2 && VoyageCoast.catches==1,"No catch from landing");
            yield return Design(Adjust(VoyageCoast.works[^1],2));
            Check(VoyageCoast.rested?.Count==1 && hunt.Save(),"Save empty pier");
            yield return DockSession(true);
            var t=VoyageCoast;
            Check(t.rested?.Count==1 && t.rested[0].left>3,"Lost haul rest");
            yield return Design(Part(Pier,6,20));
            var dock=t.works[^1];
            yield return Wait(8);
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(5);
            Check(Traveler.notice=="works.wait" && Traveler.fish==2 && t.catches==1,"Repeat harvest "+Traveler.notice);
            var ramp=Traveler.pos;
            yield return Design(Part(Pier,-8,20));
            hunt.Warp(0,new Vector3(-8,1.18f,17.35f));
            yield return Wait(6);
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(5);
            Check(t.Recovering(dock) && Traveler.fish==3 && t.catches==2,"Cooldown crossed the bay");
            yield return Design(Adjust(t.works[^1],2));
            hunt.Warp(0,ramp);
            yield return Wait(6);
            for(int n=0;n<225 && t.Recovering(dock);n++)yield return Wait(1);
            Check(!t.Recovering(dock) && t.rested?.Count==1 && t.rested[0].at.x== -8,"Independent recovery");
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(4);
            Check(Traveler.fish==5 && t.catches==3 && hunt.State.wood==60 && hunt.State.Valid(),"Net recovery or repair cost");
            Debug.Log($"RUNE_DOCK_NET fish={Traveler.fish} catches={t.catches} wood={hunt.State.wood} wear={t.works[1].wear}");
        }

        IEnumerator DockMarina()
        {
            yield return Design(Part(Pier,6,20));
            var t=VoyageCoast;
            var berth=t.boat;
            var first=t.works[0];
            yield return Design(Part(Pier,6,35));
            var shift=Adjust(first,6);shift.at.y++;
            yield return Design(shift);
            var moved=t.boat;
            Check((moved-berth-Vector2.up).sqrMagnitude<.0001f && t.dock==t.works[^1].id && t.belayed,"Changed home "+moved);
            yield return Design(new WorksInput{command=4});
            Check(t.boat==berth && t.dock==first.id && t.belayed,"Unmoored by undo");
            yield return Design(new WorksInput{command=7,corner=first.at,at=first.at+Vector2.up*16});
            yield return Design(new WorksInput{command=11,at=first.at+Vector2.up,basis=t.drawing});
            Check(t.boat==moved && t.dock==t.works[0].id,"Group transfer");
            yield return Design(new WorksInput{command=4});
            Check(t.boat==berth && t.dock==first.id && hunt.State.wood==64,"Group restore");
            shift.at=new Vector2(8,20);
            yield return Design(shift);
            Check(t.dock==t.works[^1].id && t.boat!=berth,"Crossing old berth");
            yield return Design(new WorksInput{command=4});
            var swimmer=new Vector2(8.5f,27.57f);
            var start=Traveler.pos;
            hunt.Warp(0,swimmer.Up(hunt.Tides.Ocean));
            yield return Wait(6);
            shift.at=new Vector2(6,27);
            yield return Design(shift);
            Check((t.boat-swimmer).magnitude>1.8f,"New berth occupied");
            var alternate=t.boat;
            hunt.Warp(0,start);
            yield return Wait(5);
            shift=Adjust(t.works[^1],6);shift.at.y++;
            yield return Design(shift);
            Check(t.boat==alternate+Vector2.up,"Switched sides after the swimmer left");
            yield return Design(new WorksInput{command=4});
            Check(t.boat==alternate,"Previous berth lost");
            hunt.Warp(0,berth.Up(hunt.Tides.Ocean));
            yield return Wait(6);
            yield return Design(new WorksInput{command=4},"works.harbour");
            hunt.Warp(0,start);
            yield return Wait(6);
            yield return Design(new WorksInput{command=4});
            Check(t.boat==berth && t.dock==first.id && hunt.State.Valid(),"Safe return");
            Debug.Log($"RUNE_DOCK_BERTH old={berth:F3} moved={moved:F3} alternate={alternate:F3} undo={t.boat:F3} anchor={t.dock} swimmer=1");
        }

        IEnumerator DockSpan(Works kind)
        {
            yield return Design(Part(OakFloor,4,31));
            yield return Design(Part(OakFloor,12,31));
            yield return Design(Part(OakPanel,6,31,90));
            yield return Design(Part(OakPanel,10,31,270));
            yield return Design(Part(kind,8,31,0,1));
            yield return Design(Part(Pier,6,23));
            var t=VoyageCoast;
            var sea=hunt.Tides;
            hunt.Warp(0,new Vector3(6,.77f,23));
            if(kind==StoneFloor)yield return Wait(1340);
            yield return Wait(9);
            yield return ActionAt();
            Check(Traveler.boat && t.pilot==0,"Board");
            float clearance=t.works[4].Soffit-sea.Level(t.boat);
            Check(kind==OakFloor?sea.Ocean>.36f:sea.Ocean<-.36f,"Wrong tide");
            hunt.Driven=new HuntInput{move=Vector2.up};
            bool seen=false;
            for(int n=0;n<140 && t.boat.y<35.6f;n++)
            {
                if(t.boat.y>30.4f && !seen)
                {
                    seen=true;
                    yield return Still("04-"+kind,1);
                }
                yield return Wait(1);
            }
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(5);
            Debug.Log($"RUNE_DOCK_SPAN deck={kind} clearance={clearance:F3} boat={t.boat:F3} hull={t.hull}");
            Check(seen && t.boat.y>=35.6f && t.hull==100 && t.belayed && hunt.State.Valid(),"Keel under "+kind);
            yield return ActionAt();
            yield return Wait(9);
            yield return Design(Adjust(t.works[5],2),"works.away");
            yield return Design(Part(OakFloor,8,31));
            yield return ActionAt();
            Check(Traveler.boat,"Board in open water");
            hunt.Driven=new HuntInput{move=Vector2.down};
            yield return Wait(31);
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(2);
            Check(t.boat.y>34.6f && t.boat.y<35.6f,"Sailed through piles "+t.boat);
            Debug.Log($"RUNE_DOCK_STOP deck={kind} outer={sea.Ocean:F3} beam={t.boat.y:F3} hull={t.hull}");
        }
    }
}
