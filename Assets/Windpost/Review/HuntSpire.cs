using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntSpire()
        {
            Tap("hunt");hunt.Select(0);
            hunt.Begin(false,false,false);
            yield return Wait(15);
            hunt.State.stage=6;
            hunt.State.fight.enemies[0].hp=0;
            hunt.State.time=39;
            Debug.Log("RUNE_FIXTURE pass and supper complete from the front quay");
            hunt.CameraPitch=-18;
            yield return Still("01-tower",6);
            yield return WalkTo(0,4.32f);
            yield return ActionAt();
            yield return WalkTo(3.99f,5.65f,420);
            yield return WalkTo(4,-5.75f,424);
            yield return WalkTo(-8,-5.82f,424);
            hunt.CameraYaw=0;hunt.CameraPitch=18;
            yield return WalkTo(-8,1.217f,424);
            yield return Still("02-archive",9);
            yield return WalkTo(-8,4.27f,424,.047f);
            hunt.CameraYaw=-90;
            yield return Still("03-foot",12);
            int all=0;
            float gap=0,slide=0,wall=1,height=0,radius=0,hop=0;
            int lost=0,gone=0;
            PlugIn();
            void Hold(Key key)=>InputSystem.QueueStateEvent(proofKeys,new KeyboardState(key));
            void Release()=>InputSystem.QueueStateEvent(proofKeys,new KeyboardState());
            IEnumerator Climb(bool up)
            {
                yield return Wait(8);
                Hold(Key.W);
                int before=all;
                var previous=lens.transform.position;
                int peak=0;
                bool stop=false;
                for(int k=0;k<556;k++)
                {
                    yield return Wait(1);
                    var p=Traveler.pos;
                    if(k%50==12)Debug.Log($"SPIRE_WALK up={up} k={k} p={p:F4} eye={lens.transform.position:F3} yaw={hunt.CameraYaw:F2}");
                    if(Winding.Track(p,out var arc,.818f))
                    {
                        all++;
                        int t=RoundToInt(up?arc.step:42-arc.step);
                        float bump=(lens.transform.position-previous).magnitude;
                        if(bump>.302f)Debug.Log($"SPIRE_HOP {bump:F4} feet={p:F3} before={previous:F3} now={lens.transform.position:F3} step={arc.step:F3}");
                        hop=Max(hop,bump);
                        if(!Traveler.ground)lost++;
                        if(!hunt.Bodies[0].root.gameObject.activeSelf)gone++;
                        if(t>1 && t<41)
                        {
                            gap=Max(gap,hunt.Motion[0].Gap);
                            slide=Max(slide,hunt.Motion[0].Slip);
                            height=Max(height,Abs(arc.step*Winding.Rise+424-p.y));
                            radius=Max(radius,arc.radius);
                            wall=Min(wall,arc.radius);
                        }
                        if(t>peak && (t==4 || t==15 || t==26 || t==39))
                        {
                            peak=t;
                            yield return Still((up?"up-":"down-")+t,1);
                        }
                        if(up && t==18 && !stop)
                        {
                            Release();
                            yield return Still("04-wait",12);
                            var mid=Traveler.pos;
                            yield return HoldFor(12,Key.S);
                            Check(Traveler.pos.y<mid.y-.28f,"Stair reversal "+Traveler.pos);
                            Hold(Key.W);
                            stop=true;
                        }
                    }
                    else if(all-before>66 && p.x> -7.547f && Abs(p.y-(up?431.7f:424))<.14f)
                    {
                        Release();
                        yield return Wait(3);
                        Debug.Log($"SPIRE_FLIGHT up={up} samples={all-before} gap={gap:F4} slip={slide:F3} lost={lost} hidden={gone} error={height:F4} range={wall:F3}..{radius:F3} hop={hop:F3} end={Traveler.pos:F4}");
                        yield break;
                    }
                    previous=lens.transform.position;
                }
                Release();
                yield return Still(up?"blocked-up":"blocked-down",9);
                Check(false,"Lost stair "+up+" "+Traveler.pos.ToString("F5"));
            }
            yield return Climb(true);
            Unplug();
            yield return WalkTo(-4.757f,6.6f,431.7f);
            hunt.CameraYaw=92;hunt.CameraPitch=8;
            yield return Still("05-bridge",11);
            yield return WalkTo(-1.646f,6.447f,431.7f);
            hunt.CameraYaw=-2;hunt.CameraPitch=16;
            yield return Still("06-sea",12);
            Check(hunt.Keep.Seaward && hunt.Keep.Width>800,"Empty horizon");
            hunt.CameraYaw=127;hunt.CameraPitch=-4;
            yield return Still("07-rope",11);
            yield return UseLoft();
            yield return WalkTo(-6.055f,6.626f,431.7f,.06f);
            hunt.CameraYaw=-90;hunt.CameraPitch=13;
            yield return Still("08-return",12);
            PlugIn();
            yield return Climb(false);
            Unplug();
            Check(hunt.State.Valid() && hunt.Save(),"Bell tower archive");
            Check(gap<.024f && slide<.02f && gone<8 && wall>.786f && radius<1.345f,"Step contact");
            Debug.Log($"RUNE_SPIRE_OK samples={all} gap={gap:F5} slide={slide:F5} hidden={gone} lost={lost} radius={wall:F4}..{radius:F4}");
        }

        IEnumerator UseLoft()
        {
            yield return WalkTo(-1.464f,4.531f,431.7f,.055f);
            yield return WalkTo(-.069f,4.442f,431.7f,.055f);
            hunt.CameraYaw=201;hunt.CameraPitch=18;
            yield return Still("09-machinery",12);
            yield return ActionAt();
            Check(Traveler.rest==Resting.Pealing,"No handle "+hunt.Prompt);
            float revolutions=0,turns=0,travel=0,grip=0,maxError=0,maxPitch=0;
            int samples=0;
            var rig=hunt.Keep;
            var posture=hunt.Combat.Stance(0);
            while(Traveler.rest==Resting.Pealing && samples<115)
            {
                var age=rig.DriveAge;
                float a=rig.Driver,b=rig.Winder;
                revolutions+=DeltaAngle(Repeat(revolutions,360),a);
                turns+=DeltaAngle(Repeat(turns,360),b);
                maxError=Max(maxError,Abs(DeltaAngle(0,a+2*b)));
                if(age>.24f && age<2.55f)
                {
                    grip=Max(grip,(posture.Primary.Center-rig.ShaftGrip).magnitude);
                    travel=Max(travel,(posture.SupportHand.Center-rig.Brace).magnitude);
                }
                maxPitch=Max(maxPitch,Abs(rig.Peal));
                if(++samples==21 || samples==63)yield return Still("10-peal-"+samples,1);
                else yield return Wait(1);
            }
            Debug.Log($"SPIRE_REEL wind={revolutions:F3} return={turns:F3} teeth={maxError:F6} right={grip:F6} left={travel:F6} bell={maxPitch:F3} at={Traveler.pos:F3}");
            Check(!Traveler.AtRest && Traveler.recorded && Traveler.voice==Voice.Bell && hunt.State.keep.watch.peals==1 &&
                revolutions>719 && turns< -359 && maxError<.001f && maxPitch>11,"Peal, stroke or echo");
            yield return WalkTo(1.329f,4.574f,431.7f);
            yield return WalkTo(1.421f,5.842f,431.7f,.08f);
            yield return WalkTo(3.452f,7.119f,431.7f,.08f);
            hunt.CameraPitch=14;hunt.CameraYaw=6;
            yield return Still("11-lens",14);
            yield return ActionAt();
            Check(Traveler.rest==Resting.Scope,"No eyepiece "+hunt.Prompt);
            yield return Still("12-look",10);
            float hold=0;
            void Measure()
            {
                hold=Max(hold,(posture.Primary.Center-rig.GlassGrip(true)).magnitude);
                hold=Max(hold,(posture.SupportHand.Center-rig.GlassGrip(false)).magnitude);
                var offset=lens.transform.position+new Vector3(0,418.8f,6)-rig.FrontLens;
                Check(Abs(offset.magnitude-.070f)<.001f,"Astray lens "+lens.transform.position);
            }
            hunt.Driven=new HuntInput{sighting=true,yaw=-68,elevation=14};
            for(int k=0;k<29;k++){yield return Wait(1);Measure();}
            yield return Still("13-sunset",4);
            hunt.Driven=new HuntInput{sighting=true,yaw=52,elevation=-36};
            for(int k=0;k<44;k++){yield return Wait(1);Measure();}
            Debug.Log($"SPIRE_WATCH grip={hold:F6} to={rig.ScopeLens:F4} received={hunt.State.keep.watch.azimuth:F1} pitch={hunt.State.keep.watch.tilt:F1}");
            yield return Still("14-backwater",4);
            hunt.CameraYaw=6;hunt.CameraPitch=34;
            hunt.Driven=default;
            PlugIn();
            yield return Wait(19);
            InputSystem.QueueStateEvent(proofMouse,new MouseState{scroll=new Vector2(0,3)});
            yield return Wait(3);
            Check(lens.fieldOfView<23 && rig.PlotSight(out _,out _),"Mark a horizon or no zoom "+lens.fieldOfView);
            rig.PlotSight(out var aim,out _);
            yield return Stroke(Key.M);
            yield return Still("15-mark",4);
            Check((hunt.State.marker-aim).magnitude<.072f && hunt.State.markOwner==0,"Map projection "+hunt.State.marker+" expect "+aim);
            Check(hunt.Save(),"Save on glass");
            yield return Stroke(Key.E);
            Unplug();
            Check(!Traveler.AtRest,"Locked to glass");
            yield return Wait(4);
            yield return WalkTo(1.467f,6.012f,431.7f,.11f);
            yield return WalkTo(1.378f,7.525f,431.7f,.08f);
            yield return WalkTo(-1.563f,7.435f,431.7f,.08f);
            yield return WalkTo(-1.554f,6.589f,431.7f,.08f);
            Check(grip<.006f && travel<.006f && hold<.006f,"Lost contact with a handle");
        }
    }
}
