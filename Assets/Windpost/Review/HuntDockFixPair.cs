using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntDockFixPair()
        {
            bool guest=Has("--hunt-guest-dockfix");
            yield return PairOpen("dockfix",guest);
            hunt.CameraYaw=0;
            var sea=hunt.Tides;
            var first=Part(OakFloor,8,22);
            first.lift=guest?1:0;
            CrewOrder(first);
            yield return Until("contested foundations",()=>Navigator.noticeId>=1 && Passenger.noticeId>=1);
            Check(VoyageCoast.works.Count==1 && hunt.State.wood==77 &&
                (Navigator.notice=="works.overlap" || Passenger.notice=="works.overlap"),"Double foundations");
            bool won=Traveler.notice!="works.overlap";
            if(!won)CrewOrder(new WorksInput{command=4});
            yield return Until("reject foreign undo",()=>Navigator.notice=="works.noundo" || Passenger.notice=="works.noundo");
            if(won)
            {
                yield return Wait(12);
                CrewOrder(new WorksInput{command=4});
            }
            yield return Until("owner rolls back",()=>VoyageCoast.works.Count==0);
            Check(hunt.State.wood==80,"Rollback stock");
            yield return Wait(12);
            CrewOrder(Part(OakFloor,8,guest?27:19));
            yield return Until("two foundations",()=>VoyageCoast.works.Count>=2);
            CrewOrder(guest?Part(OakPanel,8,21):Part(LampChair,9,20));
            yield return Until("original high room",()=>VoyageCoast.works.Count==4);
            var room=new Vector2(8,20);
            var selection=new WorksInput{command=7,corner=room,at=room+new Vector2(2,1)};
            if(!guest)CrewOrder(new WorksInput{command=7,corner=room,at=room+Vector2.up});
            yield return Until("first drawing",()=>VoyageCoast.drawing==1);
            if(guest)
            {
                yield return Wait(10);
                CrewOrder(selection);
            }
            yield return Until("guest drawing",()=>VoyageCoast.drawing==2);
            Check(VoyageCoast.designer==2 && VoyageCoast.pattern.Count==2 && hunt.State.wood==71,"Wrong selection");
            if(!guest)
            {
                CrewOrder(new WorksInput{command=11,basis=1,at=new Vector2(8,28)});
                yield return Until("obsolete transfer",()=>Navigator.notice=="works.changed");
                PlugIn();
                yield return Stroke(Key.B);
                sea.PanCamera(new Vector2(8,12));
                yield return Wait(24);
                var mark=lens.WorldToScreenPoint(new Vector3(8,sea.Ocean,28));
                yield return PointMouse(mark);
                yield return Stroke(Key.Y);
                Check(sea.Printing && sea.PlanCost==3 && VoyageCoast.works.Count==4,"Unexpected quick copy");
                yield return Stroke(Key.K);
                Check(sea.Printing && !sea.Blocked && VoyageCoast.works.Count==4 && hunt.State.wood==71 &&
                    VoyageCoast.works.Exists(w=>w.type==LampChair && w.datum==130),"Unexpected quick transfer "+sea.Instruction);
                yield return Still("01-confirm");
                yield return PointMouse(mark,true);
                yield return Stroke(Key.B);
                Unplug();
            }
            bool At(int height)=>VoyageCoast.works.Exists(w=>w.type==LampChair && w.datum==height);
            yield return Until("confirmed transfer",()=>At(68));
            if(!guest)
            {
                yield return Wait(15);
                CrewOrder(new WorksInput{command=4});
            }
            yield return Until("group rollback",()=>At(130));
            Check(hunt.State.wood==71 && VoyageCoast.works.Count==4,"Transfer duplicated");
            yield return Wait(16);
            CrewOrder(new WorksInput{command=8,basis=2,at=new Vector2(8,28)});
            yield return Until("one room",()=>At(68) && (Navigator.notice=="works.overlap" || Passenger.notice=="works.overlap"));
            Check(VoyageCoast.works.Count==6 && hunt.State.wood==68,"Shared stamp charged twice");
            Debug.Log($"PAIR_DOCKFIX_BUILD seat={hunt.Local} winner={won} author={VoyageCoast.designer} stock={hunt.State.wood} orders={Navigator.notice}/{Passenger.notice}");
            if(guest)
            {
                yield return Wait(10);
                CrewOrder(Part(Gate,10,24));
            }
            Wharf Valve()=>VoyageCoast.works.Find(w=>w.type==Gate);
            yield return Until("gate",()=>Valve()!=null);
            if(!guest)CrewOrder(Adjust(Valve(),3));
            yield return Until("worn gate",()=>Valve().aperture==1);
            var remove=Adjust(Valve(),2);
            yield return Wait(16);
            CrewOrder(remove);
            yield return Until("race to dismantle",()=>Valve()==null && (Navigator.notice=="works.empty" || Passenger.notice=="works.empty"));
            Check(hunt.State.wood==68 && VoyageCoast.AvailableWear(Gate)==1,"Spare or refund duplicated");
            if(guest)
            {
                yield return Wait(13);
                hunt.Link.Disconnect();
                yield return Until("return to workshop",()=>hunt.Link.Connected && Passenger.active && hunt.State.markOwner==0,20);
                Check(VoyageCoast.AvailableWear(Gate)==1,"Spare lost on return");
                CrewOrder(Part(Gate,10,24));
            }
            else
            {
                yield return Until("solo workshop",()=>!Passenger.active);
                Check(hunt.Save(),"Save spare gear");
                hunt.Driven=new HuntInput{mark=true};
                yield return Until("artisan returns",()=>Passenger.active,18);
            }
            yield return Until("refit",()=>Valve()!=null);
            Check(Valve().wear==1 && hunt.State.wood==61 && VoyageCoast.AvailableWear(Gate)==0,"Wear lost");
            var repair=Adjust(Valve(),13);
            yield return Wait(15);
            CrewOrder(repair);
            yield return Until("repair once",()=>Valve().wear==0 && (Navigator.notice=="works.sound" || Passenger.notice=="works.sound"));
            Check(hunt.State.wood==60 && hunt.State.Valid(),"Invalid shared stock");
            if(!guest)
            {
                yield return Wait(13);
                CrewOrder(Part(Pier,-8,20));
            }
            yield return Until("open-water pier",()=>sea.Docked);
            var dock=VoyageCoast.works[^1];
            if(!guest)hunt.Warp(1,new Vector3(-8,1.19f,17.35f));
            yield return Until("pier ramp",()=>Passenger.pos.x< -7 && Passenger.ground);
            if(guest)hunt.Driven=new HuntInput{net=true};
            yield return Until("shared net",()=>VoyageCoast.catches==1);
            if(!guest)
            {
                CrewOrder(Adjust(dock,2));
                yield return Until("remove net",()=>!sea.Docked);
                CrewOrder(Part(Pier,-8,20));
            }
            yield return Until("rebuild net",()=>sea.Docked && VoyageCoast.dock!=dock.id);
            Check(VoyageCoast.rested?.Count==1,"Lost shared cooldown");
            if(guest)hunt.Driven=new HuntInput{net=true};
            yield return Until("net recovering",()=>Passenger.notice=="works.wait");
            Check(Passenger.fish==1 && VoyageCoast.catches==1,"Dock replacement duplicated fish");
            if(guest)
            {
                yield return PairWalk(-8,20);
                yield return ActionAt();
            }
            yield return Until("boarding",()=>Passenger.boat);
            if(!guest)
            {
                var move=Adjust(VoyageCoast.works[^1],6);
                move.at.y--;
                CrewOrder(move);
            }
            yield return Until("protect pilot",()=>Navigator.notice=="works.away");
            Check(Passenger.boat && VoyageCoast.works[^1].at.y==20 && VoyageCoast.pilot==1 &&
                hunt.State.wood==52 && hunt.State.Valid(),"Removed occupied pier");
            Debug.Log($"PAIR_DOCKFIX_OK seat={hunt.Local} wood={hunt.State.wood} count={VoyageCoast.works.Count} pilot=1 rollback=1 transfer=1 refit=1 repair=1 rejoin=1 net=1");
            if(!guest)yield return Wait(44);
        }
    }
}
