using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Roadstead;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator Foot(Vector3 to,float distance=.112f)=>WalkTo(to.x,to.z,to.y,distance);
        IEnumerator LaneTo(float x,float z,float y=Market,float distance=.112f)=>Foot(WorldAt(x,y,z),distance);

        IEnumerator Pilot(Vector2 to,string capture=null,float tolerance=.156f)
        {
            phase="pilot to "+to;
            var coast=hunt.State.tide;
            float worst=30;
            int moves=0;
            for(int k=0;k<1430;k++)
            {
                coast=hunt.State.tide;
                var d=to-coast.boat;
                float delta=d.magnitude;
                if(delta<=tolerance)break;
                if(k%160==95)Debug.Log($"ROADS_SAIL p={coast.boat:F2} to={to} depth={hunt.Tides.BoatDepth:F2} heading={coast.heading:F2} pace={coast.knots:F2}");
                hunt.Driven=new HuntInput{move=d.normalized*Min(1,delta*1.13f),stroll=delta<1.36f};
                if(k==92 && capture!=null)yield return Still(capture,1);
                else yield return Wait(1);
                worst=Min(worst,hunt.Tides.BoatDepth);
                moves++;
                if(k%75==0)Check(hunt.State.Valid(),"Offshore invalid "+coast.boat);
            }
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(hunt.Host?3:12);
            coast=hunt.State.tide;
            Debug.Log($"ROADS_WAY p={coast.boat:F3} to={to} steps={moves} least={worst:F3} dx={(coast.boat-to).magnitude:F4} tip={hunt.Prompt}");
            if((to-coast.boat).magnitude>tolerance+.119f)yield return Still("stuck",6);
            Check(coast.belayed && (to-coast.boat).magnitude<=tolerance+.119f,"Missed berth "+coast.boat+" to "+to);
        }

        IEnumerator OutToSea()
        {
            Tap("hunt");hunt.Select(1);hunt.Begin(false,false,false);
            yield return Wait(17);
            var s=hunt.State;
            Debug.Log("RUNE_FIXTURE calm morning after the address plates are returned. No boat on load.");
            s.stage=10;s.time=1243;s.keep.under.delivered=true;
            s.keep.under.finds=15;s.fight.enemies[0].hp=0;
            s.homeAt=s.time-1;
            s.wardrobe.Discover(10);
            yield return Design(Part(Works.Pier,6,20));
            yield return WalkTo(6,16);
            yield return WalkTo(6,20,.68f);
            hunt.CameraYaw=0;hunt.CameraPitch=16;
            yield return ActionAt();
            Check(Traveler.boat,"Failed to board");
            yield return Still("01-cross",8);
            yield return Pilot(new Vector2(8.64f,34.073f));
            hunt.CameraYaw=91;hunt.CameraPitch=8;
            yield return Pilot(new Vector2(45.86f,34.073f),"02-way");
            var berth=BerthAt(3,2.612f);
            yield return Still("03-horizon",10);
            yield return Pilot(new Vector2(64.54f,berth.z),"04-east");
            yield return Still("05-mouth",6);
            yield return Pilot(berth.Flat());
            Check(hunt.Tides.Moored && s.tide.hull==100 && s.Valid(),"Broken arrival "+s.tide.hull);
            Debug.Log($"ROADS_ARRIVE ship={s.tide.boat:F3} gap={hunt.Tides.BoatDepth:F3} time={s.time:F2}");
            hunt.CameraYaw=45;hunt.CameraPitch=31;
            yield return Still("06-moor",12);
            yield return ActionAt();
            yield return Wait(10);
            Check(!Traveler.boat && Traveler.ground && Abs(Traveler.pos.y-Deck)<.028f &&
                Roadstead.Wood(Traveler.pos.Flat(),-.175f),"Missed dock "+Traveler.pos);
            hunt.CameraYaw=90;hunt.CameraPitch=12;
            yield return Foot(BerthAt(3,.123f,2.43f));
            yield return Still("07-pier",10);
            yield return LaneTo(Berth(3)+.122f,9.66f);
            yield return Still("08-line",9);
            yield return LaneTo(.012f,8.24f);
        }

        IEnumerator HuntRoads()
        {
            yield return OutToSea();
            var s=hunt.State;
            var island=hunt.Roads;
            var book=s.registry;
            Check(book.opening==0,"Office doors moving without actors");
            hunt.CameraPitch=5;
            yield return Still("09-office",14);
            PlugIn();
            yield return Wait(12);
            yield return HoldFor(40,Key.W);
            Unplug();
            Debug.Log($"ROADS_FRONT p={Traveler.pos:F3} doors={book.opening:F4} yaw={hunt.CameraYaw:F2} pitch={hunt.CameraPitch:F1}");
            yield return Still("10-in",8);
            Check(book.opening>.995f && Abs(DeltaAngle(island.Door(0).localEulerAngles.y,98))<.02f,"No threshold");
            yield return Foot(OfficeAt(0,1.859f));
            yield return Foot(Visitor);
            Check(island.InOffice(Traveler.pos),"Entrance");
            hunt.CameraPitch=14;
            yield return Still("11-clerk",8);
            yield return ActionAt();
            Check(book.met && book.stamps==1,"Clerk "+Traveler.notice);
            yield return Still("12-paper",6);
            int touches=0;
            float error=0,raise=0;
            for(int k=0;k<226;k++)
            {
                float y=island.Nib.position.y-island.Page.position.y;
                if(island.PenLift<.0001f){touches++;error=Max(error,Abs(y));}
                else raise=Max(raise,y);
                yield return Wait(1);
            }
            Debug.Log($"ROADS_PEN touches={touches} error={error:F7} withdrawn={raise:F6} door={book.opening:F3} round={book.round:F2}");
            Check(touches>67 && error<.002f && raise>.014f,"Clerk wrist");
            yield return Foot(OfficeAt(.111f,.014f));
            yield return Foot(DrawerPoint(0));
            Check(book.opening==0,"Did not close");
            for(int j=0;j<6;j++)
            {
                yield return Foot(DrawerPoint(j));
                hunt.CameraPitch=LookAtSlip(j);
                yield return Wait(6);
                PlugIn();
                yield return Stroke(Key.E);
                Unplug();
                yield return Wait(19);
                Debug.Log($"ROADS_SLIDE expected={j} got={book.drawer} reach={island.OpenLength:F4} notice={Traveler.notice} prompt={hunt.Prompt}");
                yield return Still("13-slide-"+j,6);
                Check(book.drawer==j+1 && island.OpenLength>.318f,"Wrong file");
                yield return Wait(79);
                Check(island.OpenLength<.003f,"Still open");
            }
            Check(book.drawers==63 && !book.found,"Too soon");
            yield return Foot(OfficeAt(0,2.617f));
            hunt.CameraYaw=-90;hunt.CameraPitch=12;
            yield return LaneTo(0,7.35f);
            yield return Still("14-home",9);
            yield return LaneTo(Berth(3)+.136f,9.36f);
            yield return Foot(BerthAt(3,.362f,3.3f));
            Check(hunt.Save(),"Offshore archive");
            Debug.Log($"RUNE_ROADS_OK slips={book.drawers} doors={book.opening:F2} pen={error:F6} hull={s.tide.hull} feet={Traveler.pos:F3} mooring={s.tide.boat:F3}");
        }

        static float LookAtSlip(int j)=>j<2?1:j<4?13:29;
    }
}
