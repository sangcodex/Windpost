using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntAnvil()
        {
            Tap("hunt");hunt.Select(4,4,1);
            hunt.Begin(false,false,false);
            yield return Wait(18);
            var s=hunt.State;
            var forge=hunt.Keep;
            Debug.Log("RUNE_FIXTURE castle pass and daylight for anvil");
            s.stage=3;s.fight.enemies[0].hp=0;
            yield return WalkTo(0,4.45f);
            yield return ActionAt(4);
            yield return WalkTo(6.67f,5.671f,420);
            hunt.CameraYaw=121;hunt.CameraPitch=15;
            yield return Still("01-flame",16);
            yield return WalkTo(6.644f,3.719f,420);
            hunt.CameraYaw=78;hunt.CameraPitch=8;
            float high=0,low=1000,grip=0,edge=0,crank=0,foot=0,bath=0,wet=0;
            bool spark=false;
            int hits=forge.ForgeCount;
            for(int j=0;j<250;j++)
            {
                high=Max(high,forge.RivetHeight);low=Min(low,forge.RivetHeight);
                grip=Max(grip,Max(forge.PalmGap,forge.GrindError));
                edge=Max(edge,forge.PlaneError);
                crank=Max(crank,forge.RodError);
                foot=Max(foot,forge.SoleError);
                if(!spark && forge.Flash>1)
                {
                    spark=true;yield return Still("02-anvil",0);
                }
                if(forge.Plunge>.998f)
                {
                    wet=Max(wet,forge.CoolingDepth);bath=Max(bath,forge.WetGap);
                    if(j%5==0)Debug.Log($"RUNE_BATH local={forge.BathLocal:F3} depth={forge.CoolingDepth:F3}");
                }
                if(j==73)
                {
                    hunt.CameraYaw=103;hunt.CameraPitch=14;
                    yield return Still("03-raise",2);
                }
                yield return Wait(1);
            }
            hits=forge.ForgeCount-hits;
            string result=$"hits={hits} up={high:F3} down={low:F3} gap={forge.ImpactGap:F6} grip={grip:F6} sparks={spark} edge={edge:F6} rod={crank:F6} foot={foot:F6} water={wet:F4} bath={bath:F3}";
            Debug.Log("RUNE_ANVIL_SAMPLE "+result);
            yield return WalkTo(6.66f,5.766f,420);
            yield return WalkTo(8.18f,5.944f,420);
            hunt.CameraYaw=110;hunt.CameraPitch=11;
            yield return Still("04-stone",12);
            yield return WalkTo(8.839f,6.458f,420);
            hunt.CameraYaw=118;hunt.CameraPitch=14;
            for(int j=0;j<237 && forge.Plunge<.93f;j++)yield return Wait(1);
            yield return Still("05-temper",9);
            yield return WalkTo(8.186f,5.662f,420);
            PlugIn();yield return Wait(14);
            yield return HoldFor(2,Key.E);
            Check(hunt.PackVisible && Traveler.ore==2,"Open anvil");
            yield return Still("06-work",15);
            hits=forge.ForgeCount;
            yield return HoldFor(2,Key.U);
            yield return Still("07-orders",13);
            var player=hunt.Eye.WorldToViewportPoint(Traveler.pos+Vector3.up*1.15f);
            var smith=hunt.Eye.WorldToViewportPoint(HuntKeep.SmithFace);
            var stamp=hunt.Eye.WorldToViewportPoint(hunt.Combat.Stance(0).SupportHand.Center);
            var shot=$"face={player:F3} smith={smith:F3} die={stamp:F3} at={hunt.Eye.transform.position:F2}";
            Debug.Log("RUNE_ORDER "+shot);
            Check(player.x>.64f && player.x<.962f && smith.x>.64f && smith.x<.96f &&
                Abs(player.x-smith.x)>.114f && stamp.x>.614f && stamp.x<.97f,shot);
            yield return Wait(8);
            Check(Traveler.level==2 && Traveler.ore==1 && forge.ForgeCount>hits,"Hammer missed workpiece");
            yield return HoldFor(2,Key.I);
            Unplug();
            yield return WalkTo(8.842f,6.467f,420);
            yield return WalkTo(9.41f,7.009f,420);
            hunt.CameraYaw=98;hunt.CameraPitch=5;
            yield return ActionAt();
            Check(Traveler.weapon==0,"Longsword "+Traveler.notice);
            yield return Still("08-blades",7);
            yield return WalkTo(9.52f,8.126f,420);
            yield return ActionAt();
            Check(Traveler.weapon==4,"Broadsword "+Traveler.notice);
            yield return WalkTo(8.573f,6.599f,420);
            yield return WalkTo(6.219f,5.71f,420);
            yield return WalkTo(6.102f,1.076f,420);
            yield return WalkTo(9.615f,1.548f,420);
            yield return ActionAt();
            Check(Traveler.weapon==3,"Hooks "+Traveler.notice);
            yield return WalkTo(9.638f,.524f,420);
            yield return ActionAt();
            Check(Traveler.weapon==1,"Recurve "+Traveler.notice);
            yield return WalkTo(6.061f,.886f,420);
            yield return WalkTo(6.125f,-5.566f,420);
            yield return WalkTo(6.718f,-6.192f,420);
            hunt.CameraYaw=-157;
            yield return ActionAt();
            Check(Traveler.weapon==2,"Astrolabe "+Traveler.notice);
            yield return WalkTo(5.593f,-5.956f,420);
            yield return ActionAt();
            Check(Traveler.weapon==5,"Pike "+Traveler.notice);
            yield return Still("09-muster",12);
            Check(grip<.001f && edge<.018f && crank<.0001f && foot<.001f && wet>0 && bath<.48f &&
                high-low>.394f && low>1.101f && low<1.118f && spark &&
                forge.ImpactGap<.001f && s.Valid(),result);
            Debug.Log($"RUNE_ANVIL_OK {result} allSix=1 order=1");
        }
    }
}
