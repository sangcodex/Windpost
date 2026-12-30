using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntKitchen()
        {
            Tap("hunt");hunt.Select(0,2,1);
            hunt.Begin(false,false,false);
            yield return Wait(19);
            var s=hunt.State;
            var k=hunt.Keep;
            Debug.Log("RUNE_FIXTURE The receipt and two fish, including one copper bream");
            s.stage=3;s.fight.enemies[0].hp=0;
            Traveler.fish=2;Traveler.basket.copper=1;
            yield return WalkTo(0,4.55f);
            yield return ActionAt(4);
            yield return WalkTo(-8.92f,5.62f,420);
            yield return WalkTo(-8.92f,3.35f,420);
            hunt.CameraYaw=154;hunt.CameraPitch=24;
            yield return Still("01-seven",18);
            Check(k.AtTable,"Dinner missing");
            yield return WalkTo(-5.973f,3.3f,420);
            yield return WalkTo(-5.973f,.636f,420);
            yield return WalkTo(-7.233f,.551f,420);
            hunt.CameraYaw=-127;hunt.CameraPitch=12;
            yield return Still("02-kitchen",17);
            yield return WalkTo(-8.29f,.37f,420);
            yield return ActionAt();
            Check(Traveler.notice=="keep.recipe" && hunt.Station(Traveler)==GearPlace.Kitchen,"Recipe");
            hunt.CameraPitch=25;hunt.CameraYaw=-158;
            float gap=0,top=-1000,bottom=1000,handGap=0;
            for(int i=0;i<88;i++)
            {
                var p=k.Blade;
                gap=Max(gap,(p-k.KitchenHand).magnitude);
                top=Max(top,p.y);bottom=Min(bottom,p.y);
                if(i==11)yield return Still("03-cleaver",2);
                else yield return Wait(1);
            }
            Check(gap<.001f && top-bottom>.056f,"Knife "+gap+" "+(top-bottom));
            yield return WalkTo(-6.768f,.471f,420);
            yield return WalkTo(-6.589f,-1.308f,420);
            yield return ActionAt();
            Check(Traveler.notice=="keep.stock" && hunt.Station(Traveler)==GearPlace.Store,"Pantry");
            hunt.CameraYaw=76;
            yield return Still("04-store",12);
            yield return WalkTo(-6.02f,.596f,420);
            yield return WalkTo(-5.983f,3.234f,420);
            yield return WalkTo(-8.5f,3.414f,420);
            hunt.CameraYaw=160;hunt.CameraPitch=16;
            PlugIn();yield return Wait(8);yield return HoldFor(3,Key.E);Unplug();
            Check(s.stage==5,"Seventh handoff");
            yield return Still("05-tray",18);
            yield return WalkTo(-9.717f,4.934f,420);
            hunt.CameraYaw=93;
            yield return Still("06-follow",24);
            for(int j=0;j<180 && s.time-s.keep.supper.call<5.94f;j++)
            {
                var pose=k.Runner;
                var rest=(pose.Joint("HandL").position+pose.Joint("HandR").position)*.5f;
                var at=rest+pose.Joint("Spine").TransformDirection(new Vector3(0,.0325f,.161f));
                handGap=Max(handGap,(at-k.ServingTray.position).magnitude);
                if(j==54)
                {
                    hunt.CameraYaw=62;
                    yield return Still("07-carry",1);
                }
                else yield return Wait(1);
            }
            yield return WalkTo(-9.939f,5.71f,420);
            hunt.CameraYaw=18;hunt.CameraPitch=26;
            yield return Still("08-landing",22);
            Check(k.Loaded && !k.AtTable && k.Travel<.002f && s.keep.supper.cargo==1 && handGap<.001f,
                "Seventh bowl "+k.Loaded+" "+k.Travel+" "+handGap);
            yield return ActionAt(6);
            yield return ActionAt();
            Check(Traveler.notice=="keep.busy" && Traveler.fish==2,"Repeated crank");
            float error=0,furthest=0,braking=0;
            void Inspect()
            {
                float y=k.Travel;
                error=Max(error,Abs(k.CounterTravel-y));
                error=Max(error,Abs((k.FallLength.x-1)*2.316f-y));
                error=Max(error,Abs((1-k.FallLength.y)*5.4f-y));
                error=Max(error,Abs(DeltaAngle(y/.221f*Rad2Deg,k.Drum))*.01f);
                braking=Max(braking,k.Brake);
                furthest=Max(furthest,y);
            }
            for(int j=0;j<33;j++){Inspect();yield return Wait(1);}
            hunt.CameraPitch=36;
            yield return Still("09-down",4);
            Check(hunt.Save() && s.keep.lift>.22f && s.keep.lift<.36f && k.Loaded,"Half load");
            hunt.Leave();yield return Wait(10);Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(8);
            s=hunt.State;k=hunt.Keep;
            Check(s.keep.lift>.24f && s.keep.supper.cargo==1 && k.Loaded,"Mid-journey restore");
            for(int j=0;j<150;j++)
            {
                Inspect();
                if(j==105)yield return Still("10-up",1);
                else yield return Wait(1);
            }
            Check(k.Delivered && !k.Loaded && s.keep.supper.waiting==1 && s.keep.supper.rounds==1 &&
                error<.001f && braking>17.6f && furthest>3.99f && k.Travel<.001f && k.Brake<.01f,
                "Lift "+error+" "+braking+" "+furthest+" "+s.keep.lift);
            yield return ActionAt();
            Check(Traveler.fish==2 && Traveler.notice=="keep.takeFirst","Duplicated bowl");
            yield return CellarWalk(true);
            hunt.CameraYaw=-36;hunt.CameraPitch=13;
            yield return Still("12-warm",21);
            int carried=Traveler.supplies;
            yield return ActionAt();
            yield return ActionAt();
            Check(Traveler.supplies==carried+1 && !k.Delivered && s.keep.supper.claimed==1,"Cart");
            yield return CellarWalk(false);
            yield return ActionAt();
            yield return Wait(22);
            yield return ActionAt();
            Check(Traveler.fish==1 && Traveler.basket.copper==1 && s.keep.supper.cargo==3,"Bream payment");
            yield return CellarWalk(true);
            yield return Wait(48);
            Check(k.Delivered && s.keep.supper.waiting==3,"Second steaming cart");
            yield return ActionAt();
            Check(s.keep.supper.claimed==2 && s.keep.supper.rounds==2 && Traveler.supplies==carried+4 &&
                Traveler.fish==1 && !k.Delivered && s.Valid() && hunt.Save(),"Meal count");
            yield return Still("13-sent",18);
            Debug.Log($"RUNE_KITCHEN_OK cleaver={top-bottom:F4} gap={gap:F5} tray={handGap:F5} drum={error:F6} travel={furthest:F3} brake={braking:F2} sent=2 fish=1 meals=4 restore=1");
        }

        IEnumerator CellarWalk(bool down)
        {
            if(down)
            {
                yield return WalkTo(-4,5.636f,420);
                yield return WalkTo(-4,-5.66f,416);
                yield return WalkTo(-7.537f,-5.66f,416);
                hunt.CameraYaw=0;hunt.CameraPitch=11;
                yield return Still("11-west",16);
                yield return WalkTo(-7.541f,3.863f,416);
                yield return WalkTo(-8.397f,4.32f,416);
            }
            else
            {
                yield return WalkTo(-7.556f,3.899f,416);
                yield return WalkTo(-7.558f,-5.66f,416);
                yield return WalkTo(-4,-5.66f,416);
                yield return WalkTo(-4,5.645f,420);
                yield return WalkTo(-9.945f,5.644f,420);
            }
        }
    }
}
