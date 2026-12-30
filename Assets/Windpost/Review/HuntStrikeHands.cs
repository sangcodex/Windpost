using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class BayGame
    {
        // Exercise the real dressed rigs. Only the preview clock is scrubbed,
        // leaving inventory and character unlocks untouched.
        IEnumerator StrikeFittings()
        {
            var stance=hunt.Combat.Stance(0);
            var body=hunt.Bodies[0];
            var actor=body.expedition;
            var hand=hunt.State.fight.duel[0];
            int combinations=0,samples=0,arrows=0;
            float grip=0,contact=0,nock=0,bend=0;
            for(int style=0;style<StarfallWardrobe.Count;style++)
            for(int weapon=0;weapon<Length.Length;weapon++)
            {
                hunt.Select(StarfallWardrobe.Look(style).Role,style,weapon);
                Traveler.yaw=178;
                hand.Interrupt();
                hand.strike=weapon;
                yield return Wait(2);
                CheckStarfallModel(0);
                bool custom=actor.Kit;
                bool bespoke=custom && weapon==StarfallWardrobe.Look(style).Weapon;
                bool twin=weapon==Twins;
                if(custom)Check(actor.Blade(0).gameObject.activeSelf==bespoke,"Stale signature "+style+" / "+weapon);
                Check(CrewSurface(stance.Held(weapon,false))!=bespoke,"Wrong weapon renderer "+style+"/"+weapon);
                if(twin)Check(CrewSurface(stance.Held(weapon,true))!=bespoke,"Wrong second blade "+style);
                for(int w=0;w<Length.Length;w++)
                    Check(stance.Held(w,false).gameObject.activeSelf==(w==weapon),"Stale weapon "+style+" / "+weapon);
                Check(stance.Held(weapon,true).gameObject.activeSelf==twin,"Stale second hand");
                combinations++;
                float localGrip=0,localContact=0,localNock=0,localBend=0;
                void Observe(bool draw)
                {
                    samples++;
                    localGrip=Max(localGrip,stance.Offset(weapon));
                    if(custom)localBend=Max(localBend,actor.GripError);
                    if(hand.cut==Cut.Guard)return;
                    if(Missile(weapon))
                    {
                        if(!draw)return;
                        var item=stance.Held(weapon,false);
                        var origin=stance.Launch(weapon);
                        var expected=HuntGrip.Launch(Cut.Crush,weapon,hand.charge,hand.elevation);
                        localContact=Max(localContact,Vector3.Distance(origin,body.root.TransformPoint(expected)));
                        if(weapon==Bow)
                        {
                            arrows++;
                            var stringTip=origin-item.forward*.64f;
                            localNock=Max(localNock,Vector3.Distance(stringTip,stance.Primary.Center));
                            var n=stance.Primary.Center-item.TransformPoint(-.032f,.047f,-HuntGrip.Pull(hand.charge));
                            localNock=Max(localNock,n.magnitude);
                        }
                        return;
                    }
                    var cut=draw?Cut.Crush:hand.cut;
                    var flow=draw?0:Timing(cut,weapon).Flow(hand.age);
                    for(int side=0;side<(twin?2:1);side++)
                    {
                        var item=bespoke?actor.Blade(side):stance.Held(weapon,side!=0);
                        Blade(cut,weapon,flow,out _,out var tip,side!=0);
                        var end=item.position+item.up*Length[weapon];
                        localContact=Max(localContact,Vector3.Distance(end,body.root.TransformPoint(tip)));
                    }
                }
                hand.cut=Cut.Guard;
                hand.age=.5f;
                yield return Wait(1);
                Observe(false);
                hand.cut=Cut.Draw;
                hand.preparation=Cut.Slash;
                hand.charge=1;
                hand.age=1.1f;
                foreach(float elevation in new[]{0f,37f,-29f,59f})
                {
                    hand.elevation=elevation;
                    yield return Wait(1);
                    Observe(true);
                    if(!Missile(weapon))break;
                }
                hand.elevation=0;
                if(!Missile(weapon))
                foreach(var cut in new[]{Cut.Slash,Cut.Back,Cut.Point,Cut.Crush,Cut.Turn,Cut.Finish,Cut.Counter})
                {
                    hand.cut=cut;
                    var span=Timing(cut,weapon);
                    for(int j=0;j<=4;j++)
                    {
                        hand.age=Lerp(span.start,span.end,j/4f);
                        yield return Wait(1);
                        Observe(false);
                    }
                }
                grip=Max(grip,localGrip);
                contact=Max(contact,localContact);
                nock=Max(nock,localNock);
                bend=Max(bend,localBend);
                if(localGrip>.002f || localContact>.002f || localNock>.002f || localBend>.002f)
                    Debug.Log($"STRIKE_HAND_EXAM style={style} w={weapon} hold={localGrip:F4} reach={localBend:F4} tip={localContact:F4} string={localNock:F4}");
            }
            hand.Interrupt();
            Check(grip<.002f && contact<.002f && nock<.002f && bend<.002f,"Separated hands or tips");
            Debug.Log($"STRIKE_HANDS fittings={combinations} poses={samples} nocks={arrows} grip={grip:F6} tip={contact:F6} string={nock:F6} reach={bend:F6}");
        }
    }
}
