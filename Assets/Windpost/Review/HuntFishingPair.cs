using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntFishingPair()
        {
            bool guest=Has("--hunt-guest-netters");
            yield return PairOpen("netters",guest);
            var water=hunt.Tides;
            hunt.CameraYaw=0;
            CrewOrder(guest?Part(Gate,10,24):Part(Dam,6,24));
            yield return Until("bay sealed",()=>water.Sealed);
            if(!guest)CrewOrder(Part(Pier,6,20));
            yield return Until("pier delivered",()=>water.Docked);
            Wharf PierNow()=>VoyageCoast.works.Find(w=>w.type==Pier);
            Wharf GateNow()=>VoyageCoast.works.Find(w=>w.type==Gate);
            int Total()=>Navigator.fish+Passenger.fish;
            yield return PairWalk(6,16);
            yield return PairWalk(6,guest?20.89f:19.54f);
            yield return Until("both fishing",()=>Passenger.pos.z>20 && Navigator.pos.z>19);
            hunt.Driven=new HuntInput{net=true};
            yield return Until("first net",()=>Total()>=2 &&
                (Navigator.notice=="works.wait" || Passenger.notice=="works.wait"));
            Check(Total()==2 && VoyageCoast.catches==1,"Net paid twice");
            hunt.Driven=new HuntInput{cast=true,yaw=guest?23:41,elevation=guest?-34:-19};
            yield return Until("anglers",()=>Traveler.pole.phase==CastPhase.Waiting);
            Check(Traveler.pole.hook.y<23.68f,"Float cleared a breakwater "+Traveler.pole.hook);
            yield return Still("01-hooks",3);
            yield return Until("local bite",()=>Traveler.pole.phase==CastPhase.Bite);
            hunt.Driven=new HuntInput{cast=true};
            yield return Until("two catches",()=>Passenger.pole.caught==1 && Navigator.pole.caught==1);
            Check(Total()==4 && VoyageCoast.catches==3 && Traveler.fish>=1,"Cooperative catches");
            yield return Until("clear lines",()=>!Traveler.pole.Active && !Navigator.pole.Active && !Passenger.pole.Active);
            CrewOrder(new WorksInput{command=10,at=PierNow().at});
            yield return Until("seed once",()=>PierNow().stocked &&
                (Navigator.notice=="works.stocked" || Passenger.notice=="works.stocked"));
            Check(Total()==3 && water.Pens==1,"Repeated brood stock "+Total()+" displays "+water.Pens);
            yield return Until("fry",()=>PierNow().growth>.14f);
            if(!guest)CrewOrder(Notch(GateNow(),3));
            yield return Until("release",()=>GateNow().aperture==1 && !water.Sealed);
            float paused=PierNow().growth;
            yield return Wait(54);
            Check(Abs(paused-PierNow().growth)<.0005f,"Fish grew across open gate");
            if(guest)CrewOrder(Notch(GateNow(),0));
            yield return Until("retention",()=>water.Sealed && GateNow().aperture==0);
            hunt.CameraYaw=guest?-41:32;
            hunt.CameraPitch=27;
            yield return Still("02-weir",7);
            int visible=0;
            float gap=10;
            for(int j=0;j<120;j++)
            {
                visible=Max(visible,water.VisibleFish);
                gap=Min(gap,water.FishRoom);
                yield return Wait(1);
            }
            Debug.Log($"PAIR_NET seat={hunt.Local} angle={Traveler.pole.size} total={Total()} paused={paused:F3} wet={visible} gap={gap:F4}");
            Check(visible>=3 && gap>.026f && water.Pens==1,"Dry fish");
            yield return Until("nursery",()=>PierNow().growth==1,35);
            // Leave time for the new stock to reach both clients.
            yield return Wait(24);
            hunt.Driven=new HuntInput{net=true};
            yield return Until("shared harvest",()=>PierNow().growth<.19f && Total()>=6 &&
                (Navigator.notice=="works.waitgrow" || Passenger.notice=="works.waitgrow"));
            Check(Total()==6 && VoyageCoast.catches==4 && hunt.State.Valid(),"Twice-paid harvest "+Total());
            int personal=Traveler.fish;
            if(guest)
            {
                yield return Wait(24);
                hunt.Link.Disconnect();
                yield return Until("fish cargo restored",()=>hunt.Link.Connected && Passenger.active && hunt.State.loot==1,20);
                yield return Until("welcome marker",()=>hunt.State.markOwner==0);
                hunt.Driven=new HuntInput{mark=true};
            }
            else
            {
                yield return Until("quiet quay",()=>!Passenger.active);
                Check(hunt.Save(),"Store nursery");
                yield return PairWalk(6,16);
                yield return PairWalk(0,14);
                yield return PairWalk(-3,12);
                yield return ActionAt();
                yield return Until("customer returns",()=>Passenger.active,18);
                hunt.Driven=new HuntInput{mark=true};
            }
            yield return Until("cargo receipt",()=>hunt.State.markOwner==1);
            Check(Total()==6 && Traveler.fish==personal && VoyageCoast.catches==4 && PierNow().stocked &&
                Passenger.pole.caught==1 && Navigator.pole.caught==1 && hunt.State.Valid(),"Stale nursery");
            Debug.Log($"PAIR_NURSERY_OK seat={hunt.Local} total={Total()} basket={personal} paid={VoyageCoast.catches} live={PierNow().growth:F4} reconnect=1");
            if(!guest)yield return Wait(56);
        }
    }
}
