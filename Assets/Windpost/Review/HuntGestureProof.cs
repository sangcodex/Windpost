using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntGestureProof()
        {
            Tap("hunt");hunt.Select(4,4,0);
            hunt.Begin(false,false,false);
            yield return Wait(12);
            var h=Traveler;
            var pose=hunt.Bodies[0];
            var hand=pose.Joint("HandR");
            var hammer=Art.Find(pose.root,"Planishing hammer");
            var die=Art.Find(pose.root,"Mint die");
            var bowl=Art.Find(pose.root,"Supper");
            var page=Art.Find(pose.root,"Jetty dispatch");
            Check(hammer && bowl && page,"Missing hand props");
            var gear=hunt.Combat.Stance(0);
            float grip=0,gap=0;
            int samples=0,contacts=0;
            float face=0;
            for(int k=0;k<8;k++)
            {
                var act=(Chore)k;
                h.yaw=180;
                hunt.CameraYaw=k%2==0?47:-59;
                hunt.CameraPitch=11;
                yield return Wait(5);
                h.Act(act);
                int steps=RoundToInt(h.Duration*30);
                int raised=0;
                for(int j=0;j<steps+1;j++)
                {
                    if(j==steps/2)yield return Still("pose-"+act,1);
                    else if(act==Chore.Hammer && (j==6 || j==16))yield return Still("hammer-"+j,1);
                    else yield return Wait(1);
                    if(h.hands<=0)break;
                    bool tool=h.Progress>.09f && h.Progress<.915f;
                    bool any=hammer.gameObject.activeInHierarchy || page.gameObject.activeInHierarchy || bowl.gameObject.activeInHierarchy;
                    Check(gear.Carried,"Hands occupied by weapon "+act);
                    if(!tool)continue;
                    samples++;
                    if(act==Chore.Letter || act==Chore.Bowl)
                    {
                        var prop=act==Chore.Letter?page:bowl;
                        var edge=prop.right*(act==Chore.Letter?.115f:.136f);
                        grip=Max(grip,(gear.Primary.Center-(prop.position-edge)).magnitude);
                        grip=Max(grip,(gear.SupportHand.Center-(prop.position+edge)).magnitude);
                    }
                    if(act==Chore.Letter)Check(page.gameObject.activeInHierarchy && page.up.y>.6f,"Reading");
                    else if(act==Chore.Bowl)Check(bowl.gameObject.activeInHierarchy,"Broth");
                    else if(act==Chore.Hammer)
                    {
                        Check(hammer.gameObject.activeInHierarchy,"Hammer disappeared");
                        grip=Max(grip,(hammer.position-hand.TransformPoint(HuntGrip.Palm(true))).magnitude);
                        grip=Max(grip,(die.position-gear.SupportHand.Center).magnitude);
                        if(h.Progress is >=.56f and <.641f)
                        {
                            face=Max(face,StampError(hammer,die));
                            contacts++;
                        }
                        raised++;
                    }
                    else Check(!any,"Ghost prop "+act);
                    gap=Max(gap,hunt.Motion[0].Gap);
                    if(j==steps/2)
                    {
                        var l=pose.Joint("HandL");
                        var center=pose.root.InverseTransformPoint((l.position+hand.position)*.5f);
                        Debug.Log($"RUNE_CHORE act={act} mid={center:F3} span={Vector3.Distance(l.position,hand.position):F3} gap={gap:F4}");
                    }
                }
                if(act==Chore.Hammer)Check(raised>15,"Full hammer swing");
                yield return Wait(4);
                Check(!gear.Carried && h.hands==0,"Ready after "+act);
            }
            h.Act(Chore.Letter);
            yield return Wait(7);
            Check(page.gameObject.activeSelf,"Letter in hand");
            hunt.Driven=new HuntInput{attack=true,yaw=180};
            yield return Wait(1);
            Check(!page.gameObject.activeSelf && h.hands==0 && !gear.Carried,"Interrupt for defense");
            yield return Still("interrupt",5);
            Check(grip<.00001f && gap<.014f,"Prop or shoe detached "+grip+" "+gap);
            Check(contacts>0 && face<.0001f,"Missed die "+contacts+" "+face);
            Debug.Log($"RUNE_GESTURE_OK samples={samples} grip={grip:F6} gap={gap:F4} face={face:F6} contacts={contacts} interrupt=1");
        }

        static float StampError(Transform hammer,Transform die)=>
            Vector3.Distance(hammer.TransformPoint(0,.282f,.131f),die.TransformPoint(-.117f,.046f,0));
    }
}
