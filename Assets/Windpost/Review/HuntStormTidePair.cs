using System.Collections;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;
using Watch=Windpost.StormWatch;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntStormTidePair()
        {
            bool guest=Has("--hunt-guest-stormtide");
            yield return PairOpen("stormtide",guest);
            hunt.CameraYaw=0;
            var sea=hunt.Tides;
            Wharf Dock()=>VoyageCoast.works.Find(w=>w.type==Pier);
            Wharf Outer()=>VoyageCoast.works.Find(w=>w.type==Gate && w.at.x<0);
            if(guest)Check(!sea.SummonStorm(2) && !sea.ConfigureStormRain(1),"Guest summoned weather");
            CrewOrder(guest?Raised(Gate,10,24):Raised(Dam,6,24));
            yield return Until("protected basin",()=>sea.Sealed);
            CrewOrder(guest?Part(Pier,6,20):Part(Gate,-10,24));
            yield return Until("pier and exposed gate",()=>sea.Docked && Outer()!=null);
            Check(hunt.State.wood==54 && VoyageCoast.works.Count==4,"Bad paired cost");
            yield return PairWalk(guest?3.31f:2.13f,16.23f);
            yield return ActionAt();
            yield return Until("two recordings",()=>Navigator.recorded && Passenger.recorded);
            yield return PairWalk(6,16);
            yield return PairWalk(6,guest?20.88f:19.52f);
            yield return Until("at pier",()=>Passenger.pos.z>20 && Navigator.pos.z>19);
            if(guest)
            {
                hunt.Driven=new HuntInput{net=true};
                yield return Until("young fish",()=>Passenger.fish>=2);
                CrewOrder(new WorksInput{command=10,at=Dock().at});
            }
            yield return Until("joint nursery",()=>Dock().stocked && Passenger.fish==1);
            if(!guest)Check(sea.SummonStorm(3) && !sea.SummonStorm(2),"Double alert");
            yield return Until("forecast",()=>sea.StormETA>78);
            Check(!sea.SummonStorm(2) && (!guest || !sea.BreakStorm() && !sea.SignalStorm(1)),
                "Unauthorized storm order");
            yield return Wait(12);
            hunt.Driven=new HuntInput{echo=true};
            yield return Until("both echoes",()=>!Navigator.recorded && !Passenger.recorded);
            Debug.Log($"PAIR_SURGE_SIGNAL seat={hunt.Local} once={sea.StormSignaled} messages={Navigator.notice}/{Passenger.notice} fish={Passenger.fish} timber={hunt.State.wood}");
            Check(sea.StormSignaled && !sea.SignalStorm(hunt.Local) && !VoyageCoast.freight.Present &&
                hunt.State.wood==54 && (Passenger.notice=="storm.sent" || Navigator.notice=="storm.sent"),"Duplicate alarm");
            yield return Still("01-signal",12);
            yield return Until("crest",()=>sea.StormPower>.99f && sea.Ocean>.91f,155);
            float held=sea.PoolLevel;
            Check(sea.Sealed && sea.HarborGrade()==3 && held<.41f,"Dam breached");
            if(guest)
            {
                hunt.Link.Disconnect();
                yield return Until("rejoin crest",()=>hunt.Link.Connected && Passenger.active && hunt.State.markOwner==0,22);
                Check(Abs(held-sea.PoolLevel)<.002f && Passenger.fish==1 && VoyageCoast.storm.serial==1 &&
                    sea.StormSignaled && Dock().stocked,"Lost crest on join");
            }
            else
            {
                yield return Until("crew ashore",()=>!Passenger.active);
                Check(hunt.Save(),"Save on crest");
                hunt.Driven=new HuntInput{mark=true};
                yield return Until("rejoined",()=>Passenger.active,21);
            }
            yield return Until("breaker",()=>VoyageCoast.storm.wear==1 && Outer().wear==1,20);
            var repair=Adjust(Outer(),13);
            yield return Wait(10);
            CrewOrder(repair);
            yield return Until("paid once",()=>Outer().wear==0 && (Passenger.notice=="works.sound" ||
                Navigator.notice=="works.sound"));
            Check(hunt.State.wood==53 && VoyageCoast.storm.wear==1,"Duplicate damage/repair");
            yield return Still("02-repaired",7);
            Debug.Log($"PAIR_SURGE_CREST seat={hunt.Local} held={sea.PoolLevel:F3} sea={sea.Ocean:F3} berth={VoyageCoast.storm.berths} wear={VoyageCoast.storm.wear} timber={hunt.State.wood} ping={hunt.Link.Ping} bytes={hunt.Link.LastBytes}");
            yield return Until("shared award",()=>!sea.IsStorm && VoyageCoast.storm.settled==1,66);
            Check(sea.StormRating==3 && VoyageCoast.storm.pens==22 && !sea.SummonStorm(1) &&
                hunt.State.wood==58 && hunt.State.catchBank==2 && hunt.State.catchLot.copper==2 &&
                hunt.State.Valid(),"Duplicate grant");
            if(!guest)Check(hunt.Save(),"Shared award save");
            yield return Still("03-grade",9);
            int packets=hunt.Link.Packets;
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("receipt seen",()=>hunt.State.markOwner==1);
            if(!guest)
            {
                yield return Wait(15);
                Check(Trial && Has("--hunt-host-stormtide"),"Isolated room required");
                File.Delete(Path.Combine(proofDir,"..","hunt-host-stormtide","invitation"));
                hunt.Driven=new HuntInput{mark=true};
            }
            yield return Until("close watch",()=>hunt.State.markOwner==0);
            if(!guest)yield return Until("last out",()=>!Passenger.active);
            hunt.Leave();
            yield return Wait(14);
            yield return PairOpen("stormtide",guest,true);
            sea=hunt.Tides;
            Check(!sea.IsStorm && !sea.SummonStorm(2) && sea.StormRating==3 &&
                hunt.State.wood==58 && hunt.State.catchBank==2 && hunt.State.catchLot.copper==2 &&
                Passenger.fish==1 && Dock().stocked && Outer().wear==0 &&
                VoyageCoast.storm.serial==1 && hunt.State.Valid(),"Paid twice on new connection");
            Debug.Log($"PAIR_STORMTIDE_OK seat={hunt.Local} rejoin=1 reload=1 serial={VoyageCoast.storm.serial} cool={VoyageCoast.storm.rest} samples={VoyageCoast.storm.sampled} grade={sea.StormRating} timber={hunt.State.wood} bank={hunt.State.catchBank} packets={packets}");
            yield return Wait(guest?12:48);
        }
    }
}
