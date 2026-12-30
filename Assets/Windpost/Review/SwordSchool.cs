using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator SwordSchool()
        {
            Tap("hunt");
            hunt.Select(0);
            hunt.Begin(false,false,false);
            yield return Wait(9);
            new TempoProof(hunt).Run();
            var s=hunt.State;
            var h=Traveler;
            var d=s.fight.duel[0];
            var rack=s.fight.enemies[1];
            var body=hunt.Combat.Stance(0);
            int touches=0;
            float worst=0;
            for(int w=0;w<6;w++)
            {
                h.role=w%5;
                h.weapon=w;
                h.appearance=w%5;
                h.yaw=180;
                hunt.CameraYaw=Missile(w)?180:140;
                hunt.Warp(0,rack.pos+Vector3.forward*(Missile(w)?4.8f:1.288f));
                d.Interrupt();
                yield return Wait(14);
                int count=rack.hits;
                hunt.Driven=new HuntInput{attack=true,yaw=180};
                var span=Timing(Cut.Slash,w);
                for(int j=0;j<40;j++)
                {
                    if(j==0 || j==RoundToInt(span.start*19) || j==RoundToInt(span.start*30) ||
                       j==RoundToInt((span.start+span.end)*15) || j==RoundToInt((span.start+span.end)*15)+2 ||
                       j==RoundToInt(span.end*30)+3 ||
                       j==RoundToInt(span.total*30)+2)yield return Still($"move-{w}-{j:D2}",1);
                    else yield return Wait(1);
                    if(d.stop<=0 || d.damage<=0 || Missile(w))continue;
                    float best=float.PositiveInfinity;
                    int hands=w==Twins?2:1;
                    for(int m=0;m<hands;m++)
                    {
                        var weapon=body.Held(w,m==1);
                        float gap=HuntCombat.Separation(weapon.position,weapon.position+weapon.up*Length[w],d.point,out _);
                        best=Min(best,gap);
                    }
                    touches++;
                    worst=Max(worst,best);
                    if(best>.003f)Debug.Log($"TOUCH_MISS w={w} cut={d.cut} age={d.age:F5} gap={best:F5}");
                }
                Check(rack.hits-count==(w==Twins?2:1),$"Training hit {w} got {rack.hits-count}");
                hunt.Driven=new HuntInput{attack=true,held=true,yaw=180};
                yield return Still($"draw-{w}",32);
                Check(d.cut==Cut.Draw && d.charge>.73f,"Windup "+w);
                hunt.Driven=new HuntInput{release=true,yaw=180};
                yield return Still($"loose-{w}",6);
                yield return Wait(40);
            }
            Debug.Log($"HUNT_TOUCH poses={touches} worst_m={worst:F6}");
            Check(touches>3 && worst<.004f,"Blade through stop");
            hunt.Warp(0,rack.pos+Vector3.forward*1.04f);
            h.weapon=h.appearance=h.role=0;
            d.Interrupt();
            yield return Wait(12);
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(8);
            Check(!h.ground,"Air start");
            int old=rack.hits;
            hunt.Driven=new HuntInput{attack=true,yaw=180};
            yield return Still("air-start",3);
            Check(d.cut==Cut.Plunge,"Plunge start");
            for(int j=0;j<25 && rack.hits==old;j++)yield return Wait(1);
            yield return Still("air-impact",1);
            Check(rack.hits==old+1 && Abs(h.pos.y-1.2f)<.15f,"Plunge fall");
            yield return Wait(26);
            for(int role=0;role<5;role++)
            {
                hunt.Warp(0,rack.pos+Vector3.forward*1.69f);
                d.Interrupt();d.cool=0;
                h.weapon=h.role=h.appearance=role;
                hunt.CameraYaw=158;
                yield return Wait(12);
                int before=d.casts;
                hunt.Driven=new HuntInput{skill=true,yaw=180};
                yield return Still("cast-"+role,6);
                yield return Still("release-"+role,9);
                yield return Wait(22);
                Check(d.casts==before+1 && d.cool>0,"Spell "+role);
            }
            Debug.Log($"RUNE_TEMPO_OK poses={touches} worst_m={worst:F6} weapons=6 plunge=1 spells=5");
        }
    }
}
