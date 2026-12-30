using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntMotionProof()
        {
            Tap("hunt");
            hunt.Select(0);
            hunt.Begin(false,false,false);
            yield return Wait(12);
            var actor=Traveler;
            var stride=hunt.Motion[0];
            var h=hunt.State;
            var duel=h.fight.duel[0];
            hunt.CameraYaw=90;
            float worstGap=0,worstSlip=0;
            void Sample()
            {
                worstGap=Max(worstGap,stride.Gap);
                worstSlip=Max(worstSlip,stride.Slip);
            }
            IEnumerator Track(Vector2 move,int frames,string shot,bool slow=false,bool quick=false)
            {
                var a=actor.pos;
                int start=stride.Steps;
                worstGap=worstSlip=0;
                hunt.Driven=new HuntInput{move=move,stroll=slow,sprint=quick};
                for(int j=0;j<frames;j++)
                {
                    if(j==frames/2)yield return Still(shot,1);
                    else yield return Wait(1);
                    Sample();
                }
                hunt.Driven=default;
                Debug.Log($"MOTION_SEGMENT shot={shot} dist={(actor.pos-a).magnitude:F3} steps={stride.Steps-start} sole_error={worstGap:F4} slip={worstSlip:F4} end={actor.pos:F2}");
                Check(worstGap<.012f && worstSlip<.007f,"Lost sole contact "+shot);
            }

            yield return Track(Vector2.right,40,"01-walk",true);
            float first=actor.pos.x;
            yield return Track(Vector2.right,14,"02-jog");
            float second=actor.pos.x-first;
            yield return Track(Vector2.right,12,"03-sprint",false,true);
            Check(first>1.95f && second>1.98f && actor.pos.x-first-second>2.2f,"Paces");
            yield return Still("04-stop",3);
            hunt.Driven=new HuntInput{jump=true};
            yield return Still("05-jump",10);
            Check(!actor.ground && actor.pos.y>1.88f,"Jump and takeoff");
            yield return Wait(15);
            Check(actor.ground,"Landing");
            hunt.CameraYaw=-90;
            hunt.Driven=new HuntInput{sprint=true,move=Vector2.left,dodge=true};
            yield return Wait(1);
            hunt.Driven=default;
            Check(duel.cut==Cut.Roll,"Sprint dodge");
            yield return Still("06-roll",6);
            yield return Wait(18);
            Check(actor.pos.x<4.87f && duel.cut==Cut.Idle,"Roll movement and recovery");
            hunt.Driven=new HuntInput{sheathe=true};
            yield return Still("07-sheath");
            Check(actor.stowed && hunt.Combat.Stance(0).Carried,"Stow");
            hunt.Driven=new HuntInput{attack=true,yaw=-90};
            yield return Wait(5);
            Check(!actor.stowed && !hunt.Combat.Stance(0).Carried,"Unsheathe");
            yield return Wait(19);

            h.stage=4;
            hunt.Warp(0,new Vector3(4,420.09f,5.61f));
            actor.yaw=180;
            yield return Wait(12);
            int before=stride.Steps;
            yield return Track(Vector2.down,73,"08-flight");
            Check(actor.pos.y>423.82f && stride.Steps-before>=6 && actor.pos.z< -4.26f,"Climb");
            hunt.CameraYaw=0;
            yield return Track(Vector2.up,73,"09-descend");
            Check(Abs(actor.pos.y-420)<.14f,"Descent");
            hunt.Warp(0,new Vector3(-4,420.09f,5.71f));
            actor.yaw=hunt.CameraYaw=180;
            yield return Wait(12);
            yield return Track(Vector2.down,76,"10-cellar");
            Check(Abs(actor.pos.y-416)<.14f,"Lower stair");
            hunt.Warp(0,new Vector3(8,1.27f,16));
            actor.yaw=0;
            yield return Wait(10);
            hunt.Driven=new HuntInput{move=Vector2.up};
            for(int j=0;j<100 && !actor.swimming;j++)yield return Wait(1);
            Check(actor.swimming,"Enter water");
            yield return Still("11-swim");
            hunt.CameraYaw=180;
            hunt.Driven=new HuntInput{move=Vector2.down};
            int pulled=0;
            for(int j=0;j<130 && actor.pos.z>15.63f;j++)
            {
                yield return Wait(1);
                if(actor.scrambling && ++pulled==6)yield return Still("11b-climb",1);
            }
            hunt.Driven=default;
            hunt.CameraYaw=119;
            yield return Still("12-prints");
            Check(actor.ground && !actor.swimming && stride.WetPrints>1 && actor.wet>0 && pulled>=6,"Water exit");
            var stance=hunt.Combat.Stance(0);
            float lowest=float.PositiveInfinity;
            for(int w=0;w<6;w++)
            {
                hunt.Warp(0,new Vector3(3.43f,1.26f,16));
                actor.yaw=90;actor.stowed=true;
                actor.weapon=w;actor.appearance=w%5;
                hunt.CameraYaw=42;
                yield return Still("13-carry-"+w,14);
                Check(stance.Carried && actor.ground,"Weapon carry "+w);
                var live=stance.Held(w,false);
                void Ground()
                {
                    float low=w==1?.62f:w==2?.554f:w==4?.386f:w==5?.42f:.185f;
                    float high=HuntMoves.Length[w];
                    float bottom=Min(live.position.y+high*live.up.y,live.position.y-low*live.up.y)-actor.pos.y;
                    if(duel.cut==Cut.Roll)
                    {
                        Check(stance.Offset(w)<.001f,"Roll grip "+w+" height "+bottom);
                        Check(live.gameObject.activeInHierarchy,"Roll hidden by lamp "+w);
                    }
                    if(bottom<.003f)Debug.Log($"ROLL_EDGE w={w} y={bottom:F3} age={duel.age:F4}");
                    lowest=Min(lowest,bottom);
                }
                Ground();
                hunt.CameraYaw=w%2==0?103:133;
                hunt.Driven=new HuntInput{sprint=true,move=Vector2.right,dodge=true};
                yield return Wait(1);
                hunt.Driven=default;
                Check(duel.cut==Cut.Roll,"Weapon roll "+w);
                for(int j=0;j<21;j++)
                {
                    if(j==6)yield return Still("14-roll-"+w,1);
                    else yield return Wait(1);
                    Ground();
                }
            }
            Debug.Log($"ROLL_CLEARANCE h={lowest:F4}");
            Check(lowest>=-.01f,"Weapon through floor");
            Debug.Log($"RUNE_MOTION_OK steps={stride.Steps} prints={stride.WetPrints} jump=1 tumble=7 stairs=3 climb={pulled} clearance={lowest:F3}");
        }
    }
}
