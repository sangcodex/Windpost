using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;
using Watch=Windpost.StormWatch;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator StormOpenWater()
        {
            var water=hunt.Tides;
            yield return Design(Part(Dam,6,24));
            yield return Design(Part(Gate,10,24));
            yield return Design(Part(OakFloor,8,21));
            yield return Design(Part(TidePump,8,22));
            yield return Design(Part(Pier,-8,20));
            yield return Design(Part(Beacon,-14,22));
            int wood=hunt.State.wood;
            yield return WalkTo(-8,16);
            yield return WalkTo(-8,19.93f,.68f);
            var request=new HuntInput();
            water.Offer(ref request);
            hunt.Driven=request;
            yield return Wait(3);
            var freighter=VoyageCoast.freight;
            Check(freighter.Present && freighter.lit,"Merchant route "+Traveler.notice);
            yield return ActionAt();
            Check(Traveler.boat && VoyageCoast.belayed && water.SummonStorm(3),"Launch");
            hunt.CameraYaw=-57;
            yield return WaitCrest(Watch.Crest);
            Check(freighter.phase==Visit.Market && freighter.stay>0 && freighter.speed==0,"Missing trader");
            int manifest=freighter.manifest;
            float stay=freighter.stay;
            var mooring=water.Boat;
            hunt.Driven=new HuntInput{trade=true,bill=manifest};
            yield return Wait(4);
            Check(Traveler.notice=="storm.trade","Sales on hold "+Traveler.notice);
            yield return Still("05-mooring",10);
            yield return WaitCrest(Watch.Blow-18);
            Check(Vector2.Distance(water.Boat,mooring)<.001f && water.Hull==100 && water.FerryPresent,
                "Anchor dragged");
            hunt.Driven=new HuntInput{move=Vector2.up*.23f};
            yield return Wait(4);
            hunt.Driven=default;
            yield return WaitCrest(Watch.Blow+2);
            var watch=VoyageCoast.storm;
            Debug.Log($"RUNE_SURGE_CRAFT pilot={VoyageCoast.pilot} mooring={mooring:F3} drift={water.Boat:F3} strike={watch.strike} wear={watch.wear} stay={stay:F2} next={freighter.stay:F2} trade={manifest} pend={freighter.remaining}");
            Check(watch.strike==9 && water.Hull==91 && watch.wear>=1 && (water.Boat-mooring).sqrMagnitude>.001f &&
                freighter.stay==stay && freighter.manifest==manifest && freighter.remaining==3,"Boat or manifest");
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(5);
            for(int i=0;i<2;i++)
            {
                hunt.Driven=new HuntInput{share=true};
                yield return Wait(5);
            }
            Check(water.Hull==100 && hunt.State.wood==wood-2 && Traveler.notice=="ship.intact","Repair "+Traveler.notice);
            yield return ActionAt();
            Check(!Traveler.boat,"Cannot disembark");
            var valve=VoyageCoast.works[1];
            yield return Design(Adjust(valve,13));
            yield return Design(Adjust(valve,13),"works.sound");
            Check(hunt.State.wood==wood-3,"Repair debt");
            Debug.Log("RUNE_FIXTURE move to pump deck overlooking flooded eastern basin");
            float deck=VoyageCoast.works[2].Elevation;
            hunt.Warp(0,new Vector3(8,deck+.043f,20.28f));
            hunt.CameraYaw=8;
            hunt.CameraPitch=21;
            yield return Wait(9);
            Vector2 inlet=new Vector2(8,20);
            float peak=water.Level(inlet);
            Check(peak>.54f && !water.Sealed,"Flood front "+peak+" coast "+water.Ocean);
            yield return Still("06-overtop",5);
            yield return WaitCrest(Watch.End);
            float stored=water.Level(inlet);
            Check(water.Sealed && stored>.64f && water.Ocean<stored-.23f,"Overtopped impoundment "+stored);
            Check(freighter.stay<stay && freighter.visits==1 && hunt.Save(),"Visit not restored");
            yield return DockSession(true);
            water=hunt.Tides;
            Check(water.Sealed && Abs(water.Level(inlet)-stored)<.002f,"Upper water line lost");
            var pump=VoyageCoast.works[3];
            Check(water.Home(Traveler)==pump,"Pump reach "+Traveler.pos+" "+hunt.Prompt);
            yield return ActionAt();
            yield return Wait(265);
            float drained=water.Level(inlet);
            Check(pump.open && pump.spin>0 && drained<stored-.09f,"Flood pump "+drained+" "+Traveler.notice);
            yield return Still("07-discharge",4);
            yield return ActionAt();
            valve=VoyageCoast.works[1];
            yield return Design(Notch(valve,1));
            yield return Wait(31);
            float spill=water.Level(inlet);
            yield return Design(Notch(valve,3));
            yield return Wait(187);
            float flushed=water.Level(inlet);
            Debug.Log($"RUNE_SURGE_PUMP crest={peak:F3} stored={stored:F3} drained={drained:F3} first={spill:F3} open={flushed:F3} sea={water.Ocean:F3}");
            Check(!water.Sealed && spill<drained && flushed<spill && valve.aperture==1 &&
                hunt.State.wood==wood-3 && hunt.State.Valid(),"Outflow");
        }
    }
}
