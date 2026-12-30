using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;
using Watch=Windpost.StormWatch;

namespace Windpost
{
    public sealed partial class BayGame
    {
        // The same pen deliberately overtopped twice. The signal protects fry,
        // never the pier's elevation, its cargo capacity or the player's timber.
        IEnumerator StormNet(bool rung)
        {
            var water=hunt.Tides;
            yield return Design(Part(Dam,6,24));
            yield return Design(Raised(Gate,10,24));
            yield return Design(Part(Pier,6,20));
            var lockGate=VoyageCoast.works[1];
            var pier=VoyageCoast.works[2];
            int stock=hunt.State.wood;
            yield return WalkTo(2.76f,16);
            yield return ActionAt();
            Check(Traveler.recorded && Traveler.voice==Voice.Bell,"Record quay bell");
            Check(water.SummonStorm(3) && !water.SignalStorm(0) && Traveler.recorded,
                "Unqualified sound from the old quay");
            yield return WalkTo(6,16);
            yield return WalkTo(6,17.35f);
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(4);
            CrewOrder(new WorksInput{command=10,at=pier.at});
            yield return Wait(6);
            Check(Traveler.fish==1 && pier.stocked,"Seeding before the flood");
            if(rung)Check(water.SignalStorm(0) && !water.SignalStorm(0) && !Traveler.recorded,"Echo consumption");
            yield return WaitCrest(Watch.Blow+4);
            float growth=pier.growth;
            Check(Abs(growth-(rung?1:.7f))<.001f && VoyageCoast.storm.nets==(rung?0:1) && !water.SignalStorm(0) &&
                !water.Sealed && water.StormSignaled==rung,"Exposed net "+growth+" at "+water.Level(pier.Net));
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(4);
            Check(Traveler.fish==1 && (Traveler.notice=="storm.pooled" || Traveler.notice=="storm.fish"),
                "Harvested in open surf "+Traveler.notice);
            yield return WaitCrest(Watch.End);
            // The local solver keeps draining the last millimetres over the
            // crest after the open sea has already returned to its daily tide.
            int settling=0;
            while(!water.Sealed && settling<300){settling++;yield return Wait(1);}
            float held=water.Level(pier.Net);
            Check(held>.79f && water.Sealed && hunt.State.wood==stock && hunt.State.catchBank==0 &&
                Abs(pier.growth-growth)<.001f && water.StormRating==(rung?1:0),
                $"Unprotected grant {water.StormRating} held={held:F4} pool={water.Sealed} growth={pier.growth:F3}");
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(6);
            Check(Traveler.notice=="storm.pooled" && Traveler.fish==1,"Submerged pier "+Traveler.notice);
            if(!rung)yield return Still("08-wetdeck");
            yield return Design(Notch(lockGate,3));
            for(int i=0;i<460 && water.Level(pier.Net)>.29f;i++)yield return Wait(1);
            yield return Design(Notch(lockGate,0));
            yield return Wait(303);
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(4);
            Debug.Log($"RUNE_SURGE_PEN signal={rung} growth={growth:F3} held={held:F3} settling={settling} dry={water.Level(pier.Net):F3} harvest={Traveler.fish} award={water.StormRating} wood={hunt.State.wood}");
            Check(water.Sealed && Traveler.fish==4 && VoyageCoast.catches==2 && pier.stocked &&
                hunt.State.wood==stock && hunt.State.Valid(),"Recovered fishery "+Traveler.notice);
        }
    }
}
