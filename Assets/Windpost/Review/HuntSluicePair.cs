using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntSluicePair()
        {
            bool guest=Has("--hunt-guest-sluice");
            yield return PairOpen("sluice",guest);
            var water=hunt.Tides;
            var keep=hunt.Keep;
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE Supper complete, Meng has given the lesson. Transfer keeper to winch.");
                for(int j=1;j<=7;j++)hunt.Story(j);
                hunt.State.keep.lift=1;
                hunt.State.keep.supper.called=true;
                hunt.State.fight.enemies[0].hp=0;
                yield return Design(Part(Dam,6,24));
                yield return Design(Part(ChainGate,10,24));
                yield return Design(Part(Pier,6,20));
                hunt.Warp(0,new Vector3(0,416.054f,-5.62f));
            }
            yield return Until("quay and keep",()=>water.Docked && water.Managed && Navigator.pos.y>415);
            Wharf Valve()=>VoyageCoast.works.Find(w=>w.type==ChainGate);
            hunt.CameraYaw=guest?0:180;
            if(guest)
            {
                yield return PairWalk(6,16);
                yield return PairWalk(6,19.46f);
                yield return ActionAt();
            }
            yield return Until("one aboard",()=>VoyageCoast.pilot==1);
            int bill=hunt.State.wood;
            if(!guest)yield return ActionAt(9);
            yield return Until("remote opening",()=>hunt.State.stage==9 && Valve().aperture==1);
            Check(VoyageCoast.winch==Valve().id && !water.Sealed,"Passage not linked");
            if(guest)hunt.Driven=new HuntInput{stroll=true,move=Vector2.right};
            yield return Until("guest lined up",()=>water.Boat.x>9.47f);
            if(guest)hunt.Driven=new HuntInput{move=Vector2.up};
            yield return Until("keel under gate",()=>water.Boat.y>23.58f);
            if(guest)hunt.Driven=new HuntInput{jump=true};
            yield return Until("crew dropped anchor",()=>VoyageCoast.belayed);
            if(!guest)yield return ActionAt();
            yield return Until("remote interlock",()=>Navigator.notice=="works.obstructed");
            Check(water.GateOpen && Valve().aperture==1 && water.Hull==100,"Remote guillotine");
            hunt.CameraYaw=guest?-73:180;
            yield return Still("01-under",9);
            if(guest)hunt.Driven=new HuntInput{move=Vector2.up};
            yield return Until("exit",()=>water.Boat.y>30.39f);
            if(guest)hunt.Driven=new HuntInput{jump=true,mark=true};
            yield return Until("crew clear",()=>VoyageCoast.belayed && hunt.State.markOwner==1);
            if(!guest)yield return ActionAt();
            yield return Until("shut from below",()=>Valve().aperture==0 && water.Managed);
            Check(hunt.State.marker.z>29 && water.Hull==100 && hunt.State.wood==bill,"Transit");
            if(guest)
            {
                yield return ActionAt();
                yield return Until("overboard",()=>!Passenger.boat && Passenger.swimming);
                CrewOrder(Adjust(Valve(),2));
            }
            yield return Until("missing valve",()=>VoyageCoast.winch==0 && Valve()==null && !water.Sealed);
            if(!guest)yield return ActionAt();
            yield return Until("needs repair",()=>Navigator.notice=="keep.repair");
            if(guest)CrewOrder(Part(ChainGate,10,24));
            yield return Until("repaired",()=>Valve()!=null && water.Managed);
            if(!guest)
            {
                yield return PairWalk(2.84f,-5.867f);
                yield return ActionAt();
            }
            yield return Until("retargeted",()=>VoyageCoast.winch==Valve().id);
            Check(VoyageCoast.winch>3 && hunt.State.wood==bill,"Stale linkage");
            Debug.Log($"PAIR_REMOTE_OK seat={hunt.Local} pilot=1 hatch={VoyageCoast.winch} wood={bill} hull={water.Hull}");
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE Next part starts at the cellar cart and the telegraph.");
                hunt.Warp(1,new Vector3(-8.348f,416.071f,4.064f));
                yield return PairWalk(7.688f,-5.791f);
                yield return PairWalk(7.623f,-1.031f);
            }
            else
            {
                yield return Until("cart",()=>Passenger.pos.y>415 && Passenger.ground);
                hunt.Driven=new HuntInput{echo=true};
                yield return Until("knocks",()=>Passenger.recorded && Passenger.voice==Voice.Well);
                yield return PairWalk(-7.535f,3.511f);
                yield return PairWalk(-7.535f,-5.689f);
                yield return PairWalk(.074f,-5.708f);
                yield return PairWalk(7.512f,-5.697f);
                yield return PairWalk(7.782f,-2.307f);
            }
            yield return Until("opposite watch",()=>Navigator.pos.z> -1.43f && Passenger.pos.x>7 &&
                Passenger.pos.z> -2.639f && Passenger.recorded,25);
            hunt.CameraYaw=0;
            if(guest)hunt.Driven=new HuntInput{echo=true};
            Underflow Lock()=>hunt.State.keep.under;
            yield return Until("answer received",()=>Lock().door>.05f);
            yield return Still("02-stop",38);
            Check(keep.LockAngle>.1f && keep.LockAngle<89 && keep.LatchLights==7,"Second seat crushed by leaf");
            if(!guest)
            {
                yield return PairWalk(7.471f,-5.693f);
                yield return PairWalk(.015f,-5.749f);
                yield return PairWalk(.011f,5.564f);
                yield return ActionAt(10);
                yield return PairWalk(.011f,-5.788f);
                yield return PairWalk(-2.858f,-5.804f);
            }
            else
            {
                yield return Until("can enter",()=>Lock().door>=1);
                yield return PairWalk(7.647f,3.062f);
                yield return PairWalk(5.861f,3.117f);
                yield return ActionAt();
                yield return Until("guest picked up",()=>Lock().carrier==1 && Lock().finds==8);
                yield return PairWalk(9.435f,3.191f);
                yield return PairWalk(9.449f,12.631f);
                yield return PairWalk(3.162f,12.625f);
            }
            yield return Until("downstream visitor",()=>hunt.State.stage==10 && Navigator.pos.x< -2.54f &&
                Passenger.pos.y<415.718f && Passenger.pos.z>12 && keep.OnBelt,30);
            if(!guest)yield return ActionAt();
            yield return Until("flood rejected",()=>Navigator.notice=="lock.occupied");
            Check(!Lock().inlet && hunt.State.keep.drain==1 && keep.Headroom>2.37f,"Flood while occupied");
            if(guest)
            {
                yield return Still("03-refuse");
                hunt.Link.Disconnect();
            }
            else
            {
                yield return Until("guest logged out",()=>!Passenger.active);
                yield return ActionAt();
                Check(Lock().inlet && keep.OnBelt && hunt.Save(),"Crew not released");
            }
            yield return Until("rescued from rising tide",()=>hunt.Link.Connected && Passenger.active &&
                Lock().inlet && hunt.State.keep.drain<.728f);
            Check(Passenger.pos.z< -3.8f && Passenger.notice=="lock.return" && Passenger.weapon==1 &&
                Lock().finds==8 && Lock().door==1 && keep.OnBelt && hunt.State.Valid(),"Wrong return position "+Passenger.pos);
            yield return Still("04-arrive",7);
            Debug.Log($"PAIR_SLUICE_OK seat={hunt.Local} marks={Lock().finds} passage={VoyageCoast.winch} flood={hunt.State.keep.drain:F3} recovered={Passenger.pos} ping={hunt.Link.Ping}");
            yield return Wait(29);
        }
    }
}
