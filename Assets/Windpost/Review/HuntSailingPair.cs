using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntSailingPair()
        {
            bool guest=Has("--hunt-guest-voyagers");
            yield return PairOpen("voyagers",guest);
            hunt.CameraYaw=0;
            hunt.CameraPitch=17;
            var water=hunt.Tides;
            CrewOrder(guest?Part(ChainGate,10,24):Part(Dam,6,24));
            yield return Until("breakwater",()=>VoyageCoast.works.Count>=2 && water.Sealed);
            if(!guest)CrewOrder(Part(Pier,6,20));
            yield return Until("quay",()=>water.Docked);
            Wharf Sluice()=>VoyageCoast.works.Find(w=>w.type==ChainGate);
            yield return PairWalk(6,16);
            yield return PairWalk(6,guest?21.06f:19.39f);
            if(!guest)yield return ActionAt();
            yield return Until("first aboard",()=>VoyageCoast.pilot==0);
            if(guest)yield return ActionAt();
            yield return Until("both aboard",()=>VoyageCoast.passenger==1);
            yield return Wait(6);
            Check(Navigator.boat && Passenger.boat && Abs(Vector3.Distance(Navigator.pos,Passenger.pos)-1.09f)<.01f,"Seat distance");
            hunt.CameraYaw=guest?67:0;
            yield return Still("01-aboard",11);
            if(!guest)hunt.Driven=new HuntInput{switchWeapon=true};
            yield return Until("pass the oars",()=>VoyageCoast.pilot==1 && VoyageCoast.passenger==0);
            Check(Navigator.weapon==3 && Passenger.weapon==1,"Helm switched weapon");
            if(!guest)
            {
                PlugIn();
                yield return Stroke(Key.B);
                yield return Wait(6);
                Vector2 target=lens.WorldToScreenPoint(new Vector3(10,1.29f,24));
                yield return PointMouse(target);
                Check(water.SelectedId==Sluice().id,"Gate from passenger seat");
                yield return Stroke(Key.G);
                yield return Still("02-open",5);
                yield return Stroke(Key.B);
                Unplug();
            }
            yield return Until("passenger lifted gate",()=>Sluice().aperture==1);
            Check(!water.Sealed,"Headwater still held");
            hunt.CameraYaw=guest?0:-37;
            if(guest)hunt.Driven=new HuntInput{stroll=true,move=Vector2.right};
            yield return Until("alignment",()=>water.Boat.x>9.49f);
            if(guest)hunt.Driven=new HuntInput{move=Vector2.up};
            yield return Until("forward passage",()=>water.Boat.y>30.35f);
            if(guest)hunt.Driven=new HuntInput{jump=true,mark=true};
            yield return Until("astern anchor",()=>VoyageCoast.belayed && hunt.State.markOwner==1);
            Check(hunt.State.marker.z>29 && VoyageCoast.hull==100,"Collision on passage");
            if(!guest)CrewOrder(Notch(Sluice(),0));
            yield return Until("passenger locked tide",()=>Sluice().aperture==0 && water.Sealed);
            hunt.CameraYaw=guest?-108:139;
            hunt.CameraPitch=7;
            yield return Still("03-shipping",10);
            float draft=water.BoatDepth;
            var fixedPoint=water.Boat;
            int bill=hunt.State.wood;
            if(guest)
            {
                yield return Wait(22);
                hunt.Link.Disconnect();
                yield return Until("crew recovered",()=>hunt.Link.Connected && hunt.State.markOwner==0 && !Passenger.boat,20);
            }
            else
            {
                yield return Until("local helm",()=>!Passenger.active && VoyageCoast.pilot==0);
                Check(!Passenger.boat && VoyageCoast.passenger<0 && hunt.Save(),"Save during absence");
                hunt.Driven=new HuntInput{mark=true};
                yield return Until("arrival",()=>Passenger.active && !Passenger.boat,20);
            }
            Check(VoyageCoast.pilot==0 && (water.Boat-fixedPoint).magnitude<.03f &&
                Sluice().aperture==0 && hunt.State.wood==bill && Passenger.weapon==1,"Boat moved on recovery");
            if(guest){yield return Wait(12);yield return ActionAt();}
            yield return Until("seat recovered",()=>VoyageCoast.passenger==1);
            Check(hunt.State.Valid() && water.Sealed && Navigator.boat && Passenger.boat,"World after boarding");
            if(!guest)Check(hunt.Save(),"Save two seats");
            Debug.Log($"PAIR_SAILING_OK seat={hunt.Local} draft={draft:F2} helm={VoyageCoast.pilot} front={VoyageCoast.passenger} gate={Sluice().aperture} hull={VoyageCoast.hull} reconnect=1");
            if(!guest)yield return Wait(45);
        }
    }
}
