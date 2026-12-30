using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator PairSpire()
        {
            bool guest=Has("--hunt-guest-spire");
            yield return PairOpen("spire",guest);
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE pass, quay and elevated bridge, opposite landings");
                for(int i=1;i<=6;i++)hunt.Story(i);
                hunt.State.fight.enemies[0].hp=0;
                hunt.Warp(0,new Vector3(.13f,1.28f,6.615f));
                hunt.Warp(1,new Vector3(-4.731f,431.81f,6.614f));
            }
            yield return Until("bridge",()=>Passenger.pos.y>431 && Passenger.ground);
            hunt.CameraYaw=guest?5:-147;
            hunt.CameraPitch=guest?17:-24;
            yield return Still("01-signal",14);
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("ready at landing",()=>hunt.State.markOwner==1);
            if(!guest)
            {
                Check(hunt.Bodies[1].root.position.y<14 && hunt.Bodies[1].root.position.y>12.5f,"Invisible lookout");
                hunt.Warp(0,new Vector3(-7.671f,424.061f,4.269f));
                hunt.Warp(1,new Vector3(-7.671f,431.758f,6.627f));
            }
            yield return Until("stairs",()=>Navigator.pos.y>423 && Passenger.pos.x< -7.1f);
            PlugIn();
            hunt.Focus(true);
            yield return Wait(18);
            hunt.CameraYaw=-90;hunt.CameraPitch=17;
            yield return Wait(6);
            InputSystem.QueueStateEvent(proofKeys,new KeyboardState(Key.W));
            bool saw=false,exited=false;
            float gap=10,minRad=1.2f,maxRad=1,tip=0;
            int contacts=0,missed=0;
            float timeout=Time.realtimeSinceStartup+11;
            while(Time.realtimeSinceStartup<timeout)
            {
                var p=Traveler.pos;
                float span=(Navigator.pos-Passenger.pos).magnitude;
                gap=Min(gap,span);
                if(Winding.Track(p,out var arc,.8f))
                {
                    contacts++;
                    minRad=Min(minRad,arc.radius);
                    maxRad=Max(maxRad,arc.radius);
                    tip=Max(tip,hunt.Motion[hunt.Local].Gap);
                    if(!Traveler.ground)missed++;
                }
                if(!saw && span<.87f){saw=true;yield return Still("02-crossing",1);}
                if(!exited && Abs(p.y-(guest?424:431.7f))<.145f && p.x> -7.743f)
                {
                    exited=true;
                    InputSystem.QueueStateEvent(proofKeys,new KeyboardState());
                }
                if(exited && Navigator.pos.y>431.57f && Passenger.pos.y<424.136f)break;
                yield return Wait(1);
            }
            InputSystem.QueueStateEvent(proofKeys,new KeyboardState());
            yield return Wait(3);
            Unplug();
            Debug.Log($"SPIRE_STEP seat={hunt.Local} gap={gap:F4} contacts={contacts} missed={missed} radius={minRad:F4}..{maxRad:F4} tip={tip:F4} host={Navigator.pos:F4} guest={Passenger.pos:F4}");
            Check(saw && exited && contacts>60 && gap>.43f && gap<.815f,"Did not pass");
            yield return Still("03-exit",3);
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("reached archive",()=>hunt.State.marker.y>423 && hunt.State.marker.y<425);
            if(!guest)
            {
                hunt.Warp(0,new Vector3(-.427f,431.77f,4.431f));
                hunt.Warp(1,new Vector3(.466f,431.77f,4.53f));
            }
            yield return Until("winders",()=>Navigator.pos.x> -1 && Passenger.pos.x>0 && Passenger.ground && Navigator.ground);
            hunt.CameraYaw=-70;hunt.CameraPitch=17;
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("both block work area",()=>Navigator.notice=="rest.busy" && Passenger.notice=="rest.busy");
            Check(!Navigator.AtRest && !Passenger.AtRest && hunt.State.keep.watch.peals==0,"Wound through player");
            hunt.Driven=new HuntInput{move=guest?Vector2.right:Vector2.left,stroll=true};
            yield return Until("elbow space",()=>guest?Passenger.pos.x>.662f:Navigator.pos.x<-.751f);
            hunt.Driven=default;
            yield return Until("take positions",()=>Passenger.pos.x>.662f && Navigator.pos.x<-.751f &&
                Passenger.speed<.01f && Navigator.speed<.01f);
            // The winner immediately moves onto the crank. Wait for both views to
            // sample the approach before either E edge can erase that condition.
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("two ready elbows",()=>hunt.State.markOwner==1 && hunt.State.marker.x>.662f &&
                hunt.State.marker.y>431.6f);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("one winding",()=>Navigator.rest==Resting.Pealing || Passenger.rest==Resting.Pealing);
            yield return Until("grip denied",()=>Navigator.notice=="spire.busy" || Passenger.notice=="spire.busy");
            Check(Navigator.AtRest!=Passenger.AtRest,"Both winding");
            yield return Still("04-crank",9);
            yield return Until("one stroke",()=>hunt.State.keep.watch.peals==1 && !Navigator.AtRest && !Passenger.AtRest);
            Check(Navigator.recorded!=Passenger.recorded,"Bell copied to both");
            if(!guest)
            {
                hunt.State.time=305;
                hunt.Warp(1,new Vector3(3.626f,431.759f,7.143f));
                hunt.Warp(0,new Vector3(-.062f,431.759f,4.399f));
            }
            yield return Until("storm at spyglass",()=>Passenger.pos.z>7 && Navigator.ground && Passenger.ground && hunt.State.time>305.917f);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("two controls",()=>Navigator.rest==Resting.Pealing && Passenger.rest==Resting.Scope);
            if(guest)hunt.Driven=new HuntInput{sighting=true,yaw=11,elevation=-35};
            yield return Until("lens aim",()=>Abs(hunt.State.keep.watch.azimuth-11)<.1f);
            yield return Still("05-rain",12);
            if(guest)hunt.Driven=new HuntInput{sighting=true,yaw=11,elevation=-35,mark=true};
            yield return Until("chart",()=>hunt.State.markOwner==1 && hunt.State.marker.y<6);
            yield return Until("answer",()=>hunt.State.keep.watch.peals==2 && !Navigator.AtRest);
            Check(hunt.Weather.Visible && hunt.State.keep.watch.tilt==35 && Passenger.rest==Resting.Scope,"Shared storm");
            var seal=hunt.State.marker;
            if(guest)
            {
                hunt.Link.Disconnect();
                yield return Until("rejoin",()=>hunt.Link.Connected && Passenger.active && hunt.State.markOwner==0,17);
            }
            else
            {
                yield return Until("release lens",()=>!Passenger.active && !Passenger.AtRest);
                hunt.State.markOwner=0;
                Check(hunt.Save(),"Archive tower");
                yield return Until("return to loft",()=>Passenger.active,18);
            }
            Check(!Passenger.AtRest && Passenger.pos.z>6 && (hunt.State.marker-seal).magnitude<.061f &&
                hunt.State.Valid() && hunt.State.keep.watch.peals==2,"After tower rejoin");
            hunt.CameraYaw=guest?169:-44;
            hunt.CameraPitch=18;
            yield return Still("06-crew",17);
            Debug.Log($"PAIR_SPIRE_OK seat={hunt.Local} pass={gap:F4} steps={contacts} strokes=2 reconnect=1 mark={seal:F3} ping={hunt.Link.Ping}");
            if(!guest)yield return Wait(43);
        }
    }
}
