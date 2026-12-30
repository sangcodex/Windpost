using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntCoast()
        {
            Tap("hunt");
            hunt.Select(2);
            hunt.Begin(false,false,false);
            yield return Wait(16);
            yield return WalkTo(8,16);
            hunt.CameraYaw=0;
            for(int i=0;i<65;i++)
            {
                float depth=hunt.Tides.Level(Traveler.pos.Flat())-hunt.World.field.Ground(Traveler.pos.Flat());
                if(depth>.1f && depth<1.22f && Traveler.pos.y<.95f)break;
                hunt.Driven=new HuntInput{move=Vector2.up*.54f};
                yield return Wait(1);
            }
            hunt.Driven=new HuntInput{tide=true};
            yield return Wait(2);
            Check(Traveler.tide,"Shallow-water charge "+Traveler.pos);
            var before=Traveler.pos;
            hunt.Driven=new HuntInput{tide=true,yaw=90};
            yield return Wait(13);
            Debug.Log($"RUNE_SLIDE from={before} to={Traveler.pos}");
            Check(!Traveler.tide && Traveler.pos.x-before.x>2,"Tide slide");
            hunt.Driven=new HuntInput{move=Vector2.down};
            yield return Wait(16);
            hunt.Driven=default;
            yield return Wait(12);
            hunt.CameraYaw=149;
            yield return WalkTo(13,15.5f);
            var target=hunt.State.fight.enemies[2];
            var duel=hunt.State.fight.duel[0];
            bool saw=false;
            float next=0;
            int armor=RoundToInt(target.armor);
            for(int n=0;n<960 && target.hp>0 && Traveler.hp>0;n++)
            {
                var delta=target.pos-Traveler.pos;
                float yaw=Atan2(delta.x,delta.z)*Rad2Deg;
                hunt.CameraYaw=yaw;
                var input=new HuntInput{yaw=yaw};
                if(delta.magnitude>5.6f)input.move=delta.Flat().normalized;
                if(target.wind>0 && target.wind<.16f)input.block=true;
                if(duel.lasso<=0 && target.armor>0 && delta.magnitude<7)input.cable=true;
                if(hunt.State.time>next)
                {
                    input.skill=duel.cool<=0 && delta.magnitude<6;
                    input.attack=!input.skill;
                    next=hunt.State.time+.65f;
                }
                input.heal=Traveler.hp<=55;
                hunt.Driven=input;
                yield return Wait(1);
                if(!saw && target.hits>=1)
                {
                    saw=true;
                    yield return Still("01-copperback");
                }
            }
            hunt.Driven=default;
            Debug.Log($"RUNE_TORTOISE hp={target.hp} hits={target.hits} armor={target.armor} initial={armor} hero={Traveler.hp} skill={duel.casts}");
            Check(target.hp<=0 && Traveler.hp>0 && target.hits>=3 && target.armor<=0,"Coast fight");
            yield return Still("02-victory");
        }
    }
}
