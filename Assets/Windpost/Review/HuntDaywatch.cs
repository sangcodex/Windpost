using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntDaywatch()
        {
            Tap("hunt");hunt.Select(1,1,1);
            hunt.Begin(false,false,false);
            yield return Wait(22);
            var s=hunt.State;
            var keep=hunt.Keep;
            Debug.Log("RUNE_FIXTURE daywatch after the letter and at selected hours");
            s.stage=3;s.fight.enemies[0].hp=0;
            s.time=33.926f;
            hunt.CameraPitch=-19;
            yield return Still("01-bridge",12);
            Check(!keep.Seaward,"Outside extra camera");
            s.time=(16-15.45f)/.016f-.07f;
            float chime=0;
            for(int k=0;k<21;k++)
            {
                yield return Wait(1);
                chime=Max(chime,Abs(keep.Peal));
            }
            Check(chime>5,"Stationary crown bell "+chime);
            Vector3 dial=keep.ClockAngles;
            float hour=PortLedger.Clock(s.time);
            Check(Abs(DeltaAngle(dial.x,hour*30))<.05f && Abs(DeltaAngle(dial.y,hour*360))<.05f &&
                Abs(DeltaAngle(dial.z,hunt.Tides.Ocean/TideGrid.High*110))<.4f,"Tide clock "+dial);
            yield return WalkTo(0,4.32f);
            yield return ActionAt(4);
            yield return WalkTo(0,2.08f,420);
            yield return ActionAt();
            hunt.CameraPitch=33;hunt.CameraYaw=-171;
            yield return Still("02-needle",7);
            float expected=Atan2(s.marker.x,s.marker.z+6)*Rad2Deg;
            Check(Abs(DeltaAngle(keep.Compass,expected))<1.26f && keep.PinRise<.01f,"Chart compass");
            yield return WalkTo(2.91f,5.05f,420);
            hunt.CameraPitch=9;hunt.CameraYaw=0;
            lighting.SetQuality(2);
            yield return Still("03-long",22);
            yield return WalkTo(2.89f,7.86f,420);
            yield return Still("04-view",21);
            float offset=(keep.Projection-(hunt.Eye.transform.position+new Vector3(0,-418.8f,-6))).magnitude;
            Check(keep.Seaward && keep.Width==864 && offset<.001f,"Harbour alignment "+offset);
            PlugIn();
            yield return LeanThrough("04-lookout");
            Unplug();
            yield return WalkTo(3.99f,5.65f,420);
            yield return WalkTo(4,-5.75f,424);
            hunt.CameraPitch=4;hunt.CameraYaw=-153;
            yield return Still("05-bay",17);
            yield return WalkTo(0,-5.82f,424);
            hunt.CameraYaw=0;hunt.CameraPitch=17;
            yield return Still("06-aisle",16);
            yield return WalkTo(-8,-5.82f,424);
            yield return WalkTo(-8,5.96f,424);
            hunt.CameraYaw=14;hunt.CameraPitch=8;
            yield return Still("07-west",12);
            yield return WalkTo(-7.629f,7.82f,424);
            PlugIn();
            yield return LeanThrough("07-berth");
            Unplug();
            s.time=542;yield return Still("08-midnight",14);
            s.time=981;yield return Still("09-mist",22);
            Check(keep.Seaward && !hunt.Weather.Visible,"Rain on stairs");
            lighting.SetQuality(0);
            yield return Still("10-salt",13);
            Check(keep.Width==352,"Window quality");
            lighting.SetQuality(2);
            yield return WalkTo(-8,-5.82f,424);
            yield return WalkTo(4,-5.75f,424);
            yield return WalkTo(4,5.65f,420);
            s.time=1264;
            hunt.CameraPitch=22;hunt.CameraYaw=-64;
            yield return Still("11-sun",23);
            yield return WalkTo(0,5.66f,420);
            yield return WalkTo(-4,5.66f,420);
            yield return WalkTo(-4,-5.66f,416);
            Check(!keep.Seaward,"Underworld camera");
            s.stage=10;
            yield return WalkTo(-4,5.66f,420);
            yield return WalkTo(0,5.66f,420);
            yield return WalkTo(0,1.59f,420);
            hunt.CameraYaw=181;hunt.CameraPitch=46;
            yield return Still("12-seventh",16);
            Check(keep.PinRise>.19f,"Seventh absent");
            yield return WalkTo(0,7.59f,420);
            yield return ActionAt();
            Check(!keep.Seaward && Traveler.pos.y<4,"Exterior camera");
            yield return Still("13-harbour",13);
            Debug.Log($"RUNE_DAYWATCH_OK peak={chime:F3} clock={dial:F2} offset={offset:F6} width=352/864 under=0 quay=0");
        }

        IEnumerator LeanThrough(string title)
        {
            yield return Wait(8);
            var point=new MouseState{position=new Vector2(Screen.width*.57f,Screen.height*.47f)};
            InputSystem.QueueStateEvent(proofMouse,point.WithButton(MouseButton.Right));
            yield return Still(title,7);
            Check(hunt.Watching && hunt.Keep.Seaward,"Opening "+title+" "+Traveler.pos+" "+hunt.Prompt);
            InputSystem.QueueStateEvent(proofMouse,new MouseState{position=point.position});
            yield return Wait(7);
            Check(!hunt.Watching && hunt.Bodies[hunt.Local].root.gameObject.activeSelf,"No return "+title);
        }
    }
}
