using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Roadstead;

namespace Windpost
{
    public sealed partial class BayGame
    {
        PortRegister Manifest=>hunt.State.registry;
        IEnumerator QuayWalk(Vector3 point,float stop=.087f)
        {
            phase="promenade toward "+point;
            var goal=point.Flat();
            for(int k=0;k<515;k++)
            {
                var d=goal-Traveler.pos.Flat();
                if(d.magnitude<stop)break;
                bool fine=!hunt.Host && d.sqrMagnitude<.93f;
                hunt.Driven=new HuntInput{move=Vector2.ClampMagnitude(d*(fine?1.97f:3.627f),1),stroll=fine};
                yield return Wait(1);
            }
            hunt.Driven=default;
            yield return Wait(10);
            Debug.Log($"PAIR_PORT_WALK who={hunt.Local} at={Traveler.pos:F2} to={point:F2} prompt={hunt.Prompt}");
            if((Traveler.pos.Flat()-goal).magnitude>stop+.151f)yield return Still("route");
            Check((Traveler.pos.Flat()-goal).magnitude<stop+.151f && Abs(Traveler.pos.y-point.y)<.531f,
                "Missed quay "+Traveler.pos+" to "+point);
        }

        IEnumerator CrossingPair(bool guest)
        {
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE dispatch after the old quay has been identified");
                var s=hunt.State;
                s.stage=10;s.time=1235;s.keep.under.delivered=true;s.keep.under.finds=15;
                s.homeAt=1234;s.fight.enemies[0].hp=0;
                s.wardrobe.Discover(10);
                CrewOrder(Part(Works.Pier,6,20));
            }
            var water=hunt.Tides;
            yield return Until("wooden dock",()=>water.Docked && hunt.State.stage==10);
            hunt.CameraPitch=9;
            hunt.CameraYaw=90;
            yield return Wait(12);
            var eastPort=new Vector2(73,25);
            var westPort=new Vector2(-76,84);
            PlugIn();
            yield return Stroke(Key.P);
            yield return Stroke(Key.Tab);
            yield return Wait(6);
            yield return Stroke(guest?Key.Digit3:Key.Digit2);
            yield return PointMouse(hunt.ChartPixel(guest?westPort:eastPort),true);
            yield return Until("charted",()=>hunt.State.keep.master.port==eastPort && hunt.State.keep.partner.risk==westPort);
            Check(hunt.SeaChart && hunt.State.Valid(),"Chart invalid");
            yield return Still("01-charts");
            yield return Stroke(Key.P);
            Unplug();
            yield return PairWalk(6,16);
            yield return PairWalk(6,guest?21.01f:19.21f);
            if(!guest)yield return ActionAt();
            yield return Until("board",()=>VoyageCoast.pilot==0);
            if(guest)yield return ActionAt();
            yield return Until("foreign fare",()=>VoyageCoast.passenger==1);
            if(!guest)
            {
                yield return Pilot(new Vector2(8.64f,34));
                yield return Pilot(new Vector2(46,34));
                hunt.Driven=new HuntInput{switchWeapon=true};
            }
            else
            {
                yield return Until("sailing",()=>VoyageCoast.boat.x>34,18);
                yield return Still("02-wave");
            }
            yield return Until("yield helm",()=>VoyageCoast.pilot==1,24);
            var rail=BerthAt(3,2.612f);
            hunt.CameraPitch=19;
            hunt.CameraYaw=110;
            if(guest)
            {
                yield return Pilot(new Vector2(64.54f,rail.z));
                yield return Pilot(rail.Flat());
            }
            yield return Until("foreign mooring",()=>water.Moored && water.Boat.x>74,25);
            Check(Navigator.boat && Passenger.boat && water.Hull==100 && hunt.State.Valid(),"Seat drift "+water.Hull);
            yield return Still("03-bank");
            if(!guest)yield return ActionAt();
            yield return Until("land first",()=>!Navigator.boat);
            if(!guest)yield return QuayWalk(BerthAt(3,-.18f,2.56f));
            yield return Until("clear starboard",()=>Navigator.pos.z<22.51f);
            if(guest)yield return ActionAt();
            yield return Until("crew ashore",()=>!Passenger.boat && Passenger.ground);
            Check(Abs(Passenger.pos.y-Deck)<.08f && Abs(Navigator.pos.y-Deck)<.08f,"Separate landing");
            Debug.Log($"PAIR_PORT_LAND seat={hunt.Local} boat={water.Boat:F2} ashore={Navigator.pos:F2}/{Passenger.pos:F2} mark={hunt.State.keep.master.port}");
        }

        IEnumerator ShippingClash(bool guest)
        {
            hunt.CameraYaw=-90;hunt.CameraPitch=26;
            var packet=StackAt(3);
            var front=WorldAt(guest?5.21f:4.516f,Deck,8.94f);
            if(!guest)yield return QuayWalk(front);
            yield return Until("leader up",()=>Navigator.pos.x>80.57f);
            if(!guest)yield return QuayWalk(packet-Vector3.forward*.471f);
            else
            {
                yield return QuayWalk(front);
                yield return QuayWalk(packet+Vector3.forward*.476f);
            }
            bool Arrival(Hunter h)=>(h.pos.Flat()-Sheaf(3).Flat()).sqrMagnitude<2.23f && h.ground;
            yield return Until("both at stand",()=>Arrival(Navigator) && Arrival(Passenger));
            yield return ActionAt();
            yield return Until("single sample",()=>Navigator.notice=="roles.taken" || Passenger.notice=="roles.taken");
            yield return Wait(25);
            bool first=Manifest.first==4;
            Check(first!=(Manifest.second==4) && Manifest.visited==8 && Manifest.sealedAt==0 &&
                hunt.State.wood==72 && hunt.State.Valid(),"Duplicate textile");
            yield return Still("04-contest");
            Debug.Log($"PAIR_PORT_BUNDLE seat={hunt.Local} winner={(first?0:1)} seen={Navigator.notice}/{Passenger.notice} timber={hunt.State.wood}");
            if(first)
            {
                if(!guest)yield return ActionAt();
                yield return Until("put down",()=>Manifest.first==0);
                if(guest)yield return ActionAt();
            }
            yield return Until("guest holds textile",()=>Manifest.second==4 && Manifest.first==0);
            if(!guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("boarding pass",()=>hunt.State.markOwner==0 && hunt.State.marker.x>79);
            if(guest)
            {
                yield return Wait(22);
                hunt.Link.Disconnect();
                yield return Until("consignment reassigned",()=>hunt.Link.Connected && Passenger.active &&
                    Manifest.first==4 && Manifest.second==0,21);
            }
            else
            {
                yield return Until("unclaimed",()=>!Passenger.active && Manifest.second==0);
                yield return ActionAt();
                Check(Manifest.first==4 && hunt.Save(),"Cannot save a held parcel");
                yield return Until("back with crew",()=>Passenger.active,21);
            }
            Check(Passenger.weapon==1 && Navigator.weapon==3 && hunt.State.keep.partner.risk.x== -76,"Missing inventory");
            if(guest)yield return ActionAt();
            else yield return Wait(18);
            yield return Until("cannot duplicate",()=>Passenger.notice=="roles.taken" && Manifest.first==4);
            yield return Still("05-relay",5);
            if(guest)
            {
                yield return QuayWalk(WorldAt(5.68f,Market,7.56f));
                yield return QuayWalk(WorldAt(13.52f+Rack,Market,7.562f));
                yield return QuayWalk(StackAt(4));
                yield return ActionAt();
            }
            else
            {
                yield return QuayWalk(WorldAt(3.16f,Market,7.246f));
                yield return QuayWalk(WorldAt(Stall(3)-.31f,Market,7.226f));
            }
            yield return Until("two samples",()=>Manifest.second==5 && Manifest.first==4);
            Check(hunt.State.Valid(),"Double carrier");
            int j=guest?4:3;
            hunt.CameraYaw=91;
            hunt.CameraPitch=7;
            if(guest)yield return QuayWalk(WorldAt(Stall(4)-.31f,Market,7.28f));
            yield return QuayWalk(CounterAt(j));
            yield return Still("06-share");
            if(guest)
            {
                hunt.Driven=new HuntInput{echo=true};
                yield return Until("heard",()=>Passenger.recorded);
                yield return Wait(64);
                hunt.Driven=new HuntInput{echo=true};
            }
            else hunt.Driven=new HuntInput{cable=true};
            yield return Until("seals",()=>Manifest.sealedAt==24);
            yield return Wait(10);
            hunt.Driven=new HuntInput{cable=true,interact=true};
            yield return Wait(12);
            Check(hunt.State.wood==78 && Manifest.deliveryHands==16 && !Passenger.recorded &&
                Manifest.first==0 && Manifest.second==0 && Manifest.Valid(),"Awards during delivery");
            yield return Still("07-delivery");
            Debug.Log($"PAIR_PORT_TRADE seat={hunt.Local} seals={Manifest.sealedAt} wood={hunt.State.wood} hands={Manifest.deliveryHands} ping={hunt.Link.Ping}");
        }

        IEnumerator OfficeCrew(bool guest)
        {
            int j=guest?4:3;
            var offset=guest?.595f:-.595f;
            yield return QuayWalk(WorldAt(Stall(j)-.31f,Market,7.49f));
            yield return QuayWalk(WorldAt(offset,Market,7.52f));
            yield return Until("by entrance",()=>Abs(Navigator.pos.z-18)<1 && Abs(Passenger.pos.z-18)<1);
            hunt.CameraYaw=90;hunt.CameraPitch=12;
            yield return QuayWalk(OfficeAt(offset,2.136f));
            yield return Until("double doors",()=>Manifest.opening>.995f && hunt.Roads.InOffice(Passenger.pos) && hunt.Roads.InOffice(Navigator.pos));
            yield return Still("08-hall");
            if(guest)yield return QuayWalk(Visitor);
            else yield return QuayWalk(DrawerPoint(1));
            if(guest)yield return ActionAt();
            yield return Until("stamp",()=>Manifest.met && Manifest.stamps==1);
            if(!guest)hunt.Driven=new HuntInput{interact=true,elevation=12};
            yield return Until("signed",()=>Manifest.drawer==2 && Manifest.drawers==2);
            yield return Wait(27);
            Check(hunt.Roads.OpenLength>.29f,"Remote cabinet not sliding");
            yield return Still("09-ledger");
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("seen proof",()=>hunt.State.markOwner==1 && hunt.State.marker.x>90);
            if(!guest)
            {
                yield return Wait(14);
                Check(hunt.Save() && Trial && Has("--hunt-host-roads"),"Dispatch archive");
                File.Delete(Path.Combine(proofDir,"..","hunt-host-roads","invitation"));
                hunt.Driven=new HuntInput{mark=true};
            }
            yield return Until("quit",()=>hunt.State.markOwner==0 && hunt.State.marker.x>93);
            if(!guest)yield return Until("master remains",()=>!Passenger.active);
            hunt.Leave();
            yield return Wait(14);
            yield return PairOpen("roads",guest,true);
            yield return Wait(18);
            Check(hunt.State.Valid() && Manifest.sealedAt==24 && Manifest.drawers==2 && Manifest.deliveryHands==16 &&
                Manifest.met && hunt.Roads.InOffice(Passenger.pos) && hunt.Roads.InOffice(Navigator.pos) &&
                Passenger.weapon==1 && Navigator.weapon==3 && hunt.State.wood==78 && hunt.Tides.Moored &&
                hunt.Tides.Boat.x>74 && hunt.State.keep.master.port.x==73,"Separate return across the sea");
            hunt.CameraYaw=90;
            yield return Still("10-reload");
            Debug.Log($"PAIR_ROADS_OK seat={hunt.Local} seals={Manifest.sealedAt} drawer={Manifest.drawers} door={Manifest.opening:F3} boat={hunt.Tides.Boat:F2} wood={hunt.State.wood} rejoin=1 reload=1");
            yield return Wait(guest?19:53);
        }

        IEnumerator HuntRoadsPair()
        {
            bool guest=Has("--hunt-guest-roads");
            yield return PairOpen("roads",guest);
            yield return CrossingPair(guest);
            yield return ShippingClash(guest);
            yield return OfficeCrew(guest);
        }
    }
}
