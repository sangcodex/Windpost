using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator StarfallProof()
        {
            Tap("hunt");
            hunt.Select(3,StarfallWardrobe.Evelyn,Twins);
            hunt.Begin(false,false,false);
            yield return Wait(12);
            HuntCombatAudit.Run();
            HuntCombatAudit.Verify(hunt);
            var state=hunt.State;
            state.stage=10;
            state.wardrobe.Discover(state.stage);
            var rack=state.fight.enemies[1];
            var duel=state.fight.duel[0];
            var player=Traveler;
            var actor=hunt.Bodies[0].expedition;
            int strikes=0,samples=0;
            float gap=0,edge=0;
            for(int style=5;style<StarfallWardrobe.Count;style++)
            {
                var look=StarfallWardrobe.Look(style);
                player.appearance=style;
                player.weapon=look.Weapon;
                player.role=look.Role;
                player.stowed=false;
                duel.Interrupt();
                duel.retry=0;
                hunt.CameraYaw=180;
                hunt.Warp(0,new Vector3(4,1.29f,14));
                player.yaw=180;
                yield return Wait(12);
                CheckStarfallModel(0);
                var stance=hunt.Combat.Stance(0);
                string name=actor.Kit?actor.Kit.name:System.IO.Path.GetFileName(HunterLivery.Key(style));
                if(!actor.Kit)
                {
                    Check(CrewSurface(stance.Held(player.weapon,false)),"Hidden weapon "+name);
                    if(player.weapon==Twins)Check(CrewSurface(stance.Held(Twins,true)),"Hidden offhand "+name);
                }
                yield return Still(name+"-quay",1);
                hunt.Driven=new HuntInput{move=Vector2.left,sprint=true,yaw=-90};
                yield return Still(name+"-run",7);
                hunt.Driven=new HuntInput{move=Vector2.left,sprint=true,dodge=true,yaw=-90};
                yield return Wait(1);
                hunt.Driven=default;
                yield return Still(name+"-roll",5);
                Check(duel.cut==Cut.Roll,"Roll failed "+name);
                yield return Wait(29);
                duel.Interrupt();
                duel.retry=0;
                int w=player.weapon;
                hunt.Warp(0,rack.pos+Vector3.forward*(Missile(w)?3.7f:1.038f));
                hunt.CameraYaw=151;
                player.yaw=180;
                yield return Wait(8);
                int previous=rack.hits,series=duel.series,events=duel.contacts;
                int wanted=w==Twins?4:w==Heavy?3:1;
                for(int j=0;j<wanted;j++)
                {
                    hunt.Driven=new HuntInput{attack=true,yaw=180};
                    yield return Wait(1);
                    hunt.Driven=default;
                    int guard=0;
                    while(duel.series==series && guard++<12)yield return Wait(1);
                    Check(duel.series==series+1,$"Strike not accepted {name} {j} cut={duel.cut}");
                    series=duel.series;
                    var cut=duel.cut;
                    Check(cut==(j==3?Cut.Turn:(Cut)(1+j)),$"Unexpected cut {name} {j} {cut}");
                    strikes++;
                    var span=Timing(cut,w);
                    bool took=false;
                    for(int n=0;n<45 && duel.cut==cut;n++)
                    {
                        gap=Max(gap,actor.Kit?actor.GripError:stance.Offset(w));
                        if(duel.age>=span.start && duel.age<=span.end)
                        {
                            for(int side=0;side<(w==Twins?2:1);side++)
                            {
                                var tool=stance.Held(w,side==1);
                                Vector3 expected;
                                if(actor.Kit)expected=actor.Blade(side).Find("BladeTip").position;
                                else
                                {
                                    Blade(cut,w,span.Flow(duel.age),out _,out var tip,side==1,duel.tilt);
                                    expected=hunt.Bodies[0].root.TransformPoint(tip);
                                    Check(CrewSurface(tool),"Blade disappeared during strike "+name);
                                }
                                edge=Max(edge,Vector3.Distance(expected,tool.position+tool.up*Length[w]));
                                samples++;
                            }
                        }
                        if(!took && span.Flow(duel.age)>.48f)
                        {
                            took=true;
                            yield return Still(name+"-"+cut,1);
                        }
                        else yield return Wait(1);
                        if(duel.age>Lerp(span.end,span.total,.47f))break;
                    }
                    Check(took,"Missed timing "+name);
                }
                yield return Wait(32);
                bool wood=false;
                for(int eventId=Max(events+1,duel.contacts-4);eventId<=duel.contacts;eventId++)
                {
                    var trace=eventId==duel.contacts?duel.Trace:duel.previous[eventId%4];
                    wood|=trace.effect==Impact.Splinter && trace.damage>0;
                }
                Debug.Log($"STARFALL_RACK actor={name} hits={rack.hits-previous} series={wanted} wood={wood} last={duel.effect} grip={gap:F6} edge={edge:F6}");
                Check(rack.hits-previous==wanted*(w==Twins?2:1) && wood,"No contact on rack "+name);
                Check(edge<.002f && gap<.002f,"Socket deviation");
                hunt.Driven=new HuntInput{sheathe=true};
                yield return Wait(1);
                hunt.Driven=default;
                yield return Still(name+"-carry",5);
                Check(player.stowed && stance.Carried,"Stow failed");
                if(!actor.Kit)Check(CrewSurface(stance.Held(w,false)),"Stowed weapon missing "+name);
            }
            Debug.Log($"STARFALL_LAKE_OK looks={StarfallWardrobe.Count-StarfallWardrobe.LegacyCount} strikes={strikes} samples={samples} grip={gap:F7} tip={edge:F7}");
        }
    }
}
