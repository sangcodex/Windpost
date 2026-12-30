using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntStrikeProof()
        {
            Check(Trial && Has("--hunt-strike"),"Strike checks require the isolated test player");
            Time.captureFramerate=60;
            Tap("hunt");
            yield return Wait(3);
            yield return StrikeFittings();
            hunt.Select(0);
            hunt.Begin(false,false,false);
            yield return Wait(18);
            int failures=new HuntStrikeChecks(hunt).Run();
            void Expect(bool ok,string detail)
            {
                if(ok)return;
                failures++;
                Debug.LogWarning("STRIKE_MISS "+detail);
            }
            var rack=hunt.State.fight.enemies[1];
            var hand=hunt.State.fight.duel[0];
            var stance=hunt.Combat.Stance(0);
            void Setup(int weapon,float distance)
            {
                hand.Interrupt();
                Traveler.weapon=weapon;
                Traveler.yaw=180;
                hunt.CameraYaw=160;
                hunt.Driven=default;
                hunt.Warp(0,rack.pos+Vector3.forward*distance);
            }

            foreach(int weapon in new[]{0,Twins,Heavy,Spear})
            {
                Setup(weapon,1.6f);
                yield return Wait(8);
                hunt.Driven=new HuntInput{attack=true,yaw=180};
                yield return Wait(3);
                for(int j=0;j<80 && hand.cut!=Cut.Idle;j++)yield return Wait(1);
                hunt.Driven=new HuntInput{attack=true,held=true,yaw=180};
                yield return Still("second-"+weapon+"-ready",weapon==Heavy?16:12);
                var right=stance.Held(weapon,false);
                var left=stance.Held(weapon,true);
                var previous=right.up;
                var off=left.up;
                Expect(hand.cut==Cut.Draw && hand.preparation==Cut.Back,"second attack setup "+hand.cut);
                hunt.Driven=new HuntInput{release=true,yaw=180};
                yield return Still("second-"+weapon+"-return",1);
                float gap=Vector3.Angle(previous,right.up);
                float other=weapon==Twins?Vector3.Angle(off,left.up):0;
                Debug.Log($"STRIKE_POSE w={weapon} right={gap:F3} left={other:F3} state={hand.cut}");
                Expect(gap<4 && other<4,"release snapped "+weapon);
                yield return Wait(58);
            }

            Setup(Bow,3.5f);
            hunt.CameraYaw=174;
            yield return Wait(64);
            var shield=hunt.Combat.TrainingShield;
            var bull=Art.Find(shield,"Hit");
            Vector3 idle=bull.position;
            Expect(Vector3.Distance(idle,rack.pos+new Vector3(0,.953f,.405f))<.002f,"post pivot");
            int beforeHit=rack.hits;
            hunt.Driven=new HuntInput{attack=true,held=true,yaw=hunt.CameraYaw};
            float liftHand=0,liftBow=0;
            var wrist=stance.Primary.Center;
            var grip=stance.SupportHand.Center;
            for(int j=0;j<67;j++)
            {
                if(j==66)yield return Still("post-draw",1);
                else yield return Wait(1);
                liftHand=Mathf.Max(liftHand,Vector3.Distance(wrist,stance.Primary.Center));
                liftBow=Mathf.Max(liftBow,Vector3.Distance(grip,stance.SupportHand.Center));
                wrist=stance.Primary.Center;
                grip=stance.SupportHand.Center;
            }
            Debug.Log($"STRIKE_LIFT wrist={liftHand:F5} bow={liftBow:F5}");
            Expect(liftHand<.145f && liftBow<.128f,"bow hand jumped during nocking");
            var head=hunt.Bodies[0].Joint("Head");
            var eye=hunt.Eye.transform.position;
            bool locked=hunt.Combat.Sight(0,hunt.CameraYaw,out var anchor);
            float clearance=HuntCombat.Separation(eye,anchor,head.position,out _);
            Debug.Log($"STRIKE_SIGHT gap={clearance:F4} lock={locked}");
            Expect(locked && clearance>.31f,"helmet blocking locked target");
            Expect(Vector3.Distance(anchor,bull.position)<.002f,"crosshair missed shield centre");
            foreach(float yaw in new[]{180f,190f})
            {
                hunt.CameraYaw=yaw;
                hunt.Driven=new HuntInput{held=true,yaw=yaw};
                yield return Still("post-sight-"+(int)yaw,22);
                var screen=hunt.Eye.WorldToViewportPoint(stance.SupportHand.Center);
                Expect(stance.Equipment.gameObject.activeInHierarchy && screen.z>2 &&
                    screen.x>.1f && screen.x<.9f && screen.y>.1f && screen.y<.9f,"lost bow at "+yaw);
            }
            hunt.CameraYaw=180;
            hunt.Driven=new HuntInput{held=true,yaw=180};
            yield return Wait(19);
            hunt.Driven=new HuntInput{release=true,yaw=180};
            float releaseSpeed=0;
            var drawHand=stance.Primary.Center;
            for(int j=0;j<60 && rack.hits==beforeHit;j++)
            {
                yield return Wait(1);
                releaseSpeed=Mathf.Max(releaseSpeed,(drawHand-stance.Primary.Center).magnitude);
                drawHand=stance.Primary.Center;
            }
            Debug.Log($"STRIKE_LOOSE jump={releaseSpeed:F5}");
            Expect(releaseSpeed<.064f,"bow hand dropped on release");
            var shaft=hunt.State.fight.bolts[0];
            Expect(shaft.stuck>0 && shaft.joint==PracticeSpring.ShieldSocket,"arrow lost on post");
            Expect(rack.hits==beforeHit+1 && hand.effect==Impact.Splinter,"post contact");
            float returnSpeed=0;
            for(int j=0;j<8;j++)
            {
                if(j==7)yield return Still("post-bell",1);
                else yield return Wait(1);
                returnSpeed=Mathf.Max(returnSpeed,(drawHand-stance.Primary.Center).magnitude);
                drawHand=stance.Primary.Center;
            }
            Debug.Log($"STRIKE_RETURN jump={returnSpeed:F5}");
            Expect(returnSpeed<.127f,"drawing arm snapped during recovery");
            float deflection=Vector3.Distance(idle,bull.position);
            bool tracking=hunt.Combat.Sight(0,180,out var contact);
            Expect(tracking && Vector3.Distance(contact,bull.position)<.002f,"lost moving bullseye");
            float embedded=Vector3.Distance(shaft.pos,shield.TransformPoint(shaft.stud));
            Expect(embedded<.001f && Vector3.Dot(shaft.velocity,shield.TransformDirection(shaft.shaft))>.999f,
                "arrow did not travel with shield");
            Expect(deflection>.04f && deflection<.305f,"post response");
            yield return Wait(112);
            Debug.Log($"STRIKE_POST travel={deflection:F5} binding={embedded:F6} rest={Vector3.Distance(idle,bull.position):F5}");
            Expect(shaft.stuck<=0 && shaft.joint==0 && shaft.time<=0,"retired arrow active");
            Expect(Vector3.Distance(idle,bull.position)<.002f,"post did not settle");

            Setup(Bow,3.5f);
            int prior=rack.hits;
            yield return Wait(15);
            hunt.CameraYaw=180;
            PlugIn();
            InputSystem.QueueStateEvent(proofMouse,new MouseState().WithButton(MouseButton.Left));
            yield return Wait(67);
            Check(hand.cut==Cut.Draw && hand.charge>.95f,"device draw did not start");
            yield return Stroke(Key.I);
            yield return Wait(24);
            Debug.Log($"STRIKE_PACK pack={hunt.PackVisible} hits={rack.hits-prior} cut={hand.cut}");
            Expect(hunt.PackVisible && rack.hits==prior && hand.cut==Cut.Idle,"pack released arrow");
            InputSystem.QueueStateEvent(proofMouse,new MouseState());
            yield return Stroke(Key.I);
            yield return Wait(18);

            // Cycle the actual shortcut, starting while the string is taut.
            InputSystem.QueueStateEvent(proofMouse,new MouseState().WithButton(MouseButton.Left));
            yield return Wait(36);
            Check(hand.cut==Cut.Draw,"gear change draw");
            float worst=0;
            for(int slot=1;slot<=Length.Length;slot++)
            {
                yield return Stroke(Key.F);
                if(slot==1)InputSystem.QueueStateEvent(proofMouse,new MouseState());
                yield return Wait(20);
                int expected=(Bow+slot)%Length.Length;
                Expect(Traveler.weapon==expected && hand.cut==Cut.Idle && !stance.Carried &&
                    rack.hits==prior,"F failed to cancel or switch "+slot);
                for(int w=0;w<Length.Length;w++)
                    Expect(stance.Held(w,false).gameObject.activeInHierarchy==(w==expected),"leftover weapon "+w);
                Expect(stance.Held(Twins,true).gameObject.activeInHierarchy==(expected==Twins),
                    "leftover twin after F");
                worst=Mathf.Max(worst,stance.Offset(expected));
            }
            Debug.Log($"STRIKE_SHORTCUT switches={Length.Length} grip={worst:F6} hits={rack.hits-prior}");
            Expect(worst<.002f,"loose grip after F");
            Unplug();
            yield return Wait(39);

            Setup(Bow,3.5f);
            prior=rack.hits;
            yield return Wait(4);
            hunt.Driven=new HuntInput{attack=true,held=true,yaw=180};
            yield return Wait(69);
            Check(hand.cut==Cut.Draw,"archive setup");
            hunt.Leave();
            yield return Wait(8);
            Tap("hunt");
            hunt.Begin(true,false,false);
            yield return Wait(33);
            var s=hunt.State;
            hand=s.fight.duel[0];
            rack=s.fight.enemies[1];
            Debug.Log($"STRIKE_LOAD hits={rack.hits-prior} state={hand.cut} gear={Traveler.weapon}");
            Expect(hunt.Running && hand.cut==Cut.Idle && rack.hits==prior && Traveler.weapon==Bow,"save released arrow");

            Setup(Bow,3.5f);
            prior=rack.hits;
            yield return Wait(7);
            hunt.Driven=new HuntInput{attack=true,yaw=180};
            for(int j=0;j<23 && s.fight.bolts[0].time==0;j++)yield return Wait(1);
            Check(s.fight.bolts[0].time>0 && rack.hits==prior,"missing outgoing arrow");
            hunt.Leave();
            yield return Wait(9);
            Tap("hunt");
            hunt.Begin(true,false,false);
            yield return Wait(44);
            s=hunt.State;
            rack=s.fight.enemies[1];
            hand=s.fight.duel[0];
            Debug.Log($"STRIKE_REPLAY hits={rack.hits-prior} state={hand.cut}");
            Expect(hunt.Running && rack.hits==prior+1,"shot was lost or replayed");

            // Resume between the two contacts of a single attack.
            Setup(Twins,1.25f);
            yield return Wait(5);
            prior=rack.hits;
            hunt.Driven=new HuntInput{attack=true,yaw=180};
            for(int j=0;j<24 && rack.hits==prior;j++)yield return Wait(1);
            Check(rack.hits==prior+1 && ((hand.mask^hand.offMask)&2)!=0,"twin archive setup");
            hunt.Leave();
            yield return Wait(9);
            Tap("hunt");
            hunt.Begin(true,false,false);
            yield return Wait(45);
            s=hunt.State;
            hand=s.fight.duel[0];
            rack=s.fight.enemies[1];
            Debug.Log($"STRIKE_BOTH hits={rack.hits-prior} series={hand.series}");
            Expect(rack.hits==prior+2 && ((hand.mask&hand.offMask)&2)!=0 && hand.cut==Cut.Idle,"duplicate or missing wrist on resume");

            // Simulate the pre-patch reservation in a real archive. The
            // previous build charged a skill at the start of the wind-up.
            Setup(0,1.71f);
            yield return Wait(8);
            prior=rack.hits;
            int casts=hand.casts;
            hunt.Driven=new HuntInput{skill=true,yaw=180};
            yield return Wait(7);
            Check(hand.cut==Cut.Cast && !hand.sent && hand.cool==0,"skill archive setup");
            hand.cool=Cooldown-hand.age;
            hand.casts++;
            hunt.Leave();
            yield return Wait(9);
            Tap("hunt");
            hunt.Begin(true,false,false);
            yield return Wait(46);
            s=hunt.State;
            hand=s.fight.duel[0];
            rack=s.fight.enemies[1];
            Debug.Log($"STRIKE_ARCHIVE_SPELL casts={hand.casts-casts} hits={rack.hits-prior} cool={hand.cool:F3}");
            Expect(hand.casts==casts+1 && rack.hits==prior+1 && hand.cool>0,"double charged older spell");

            Setup(0,2.1f);
            yield return Wait(8);
            hunt.Driven=new HuntInput{jump=true,yaw=180};
            yield return Wait(6);
            float altitude=Traveler.pos.y;
            Check(!Traveler.ground && Traveler.vertical>2,"jump archive setup");
            hunt.Leave();
            yield return Wait(9);
            Tap("hunt");
            hunt.Begin(true,false,false);
            yield return Wait(5);
            s=hunt.State;
            hand=s.fight.duel[0];
            Debug.Log($"STRIKE_AIR height={Traveler.pos.y-altitude:F4} speed={Traveler.vertical:F4}");
            Expect(Traveler.pos.y>altitude+.15f && Traveler.vertical>0,"lost upward velocity");
            yield return Wait(56);

            hand.Interrupt();
            hand.ward=0;
            Traveler.weapon=0;
            Traveler.hp=8;
            Traveler.yaw=hunt.CameraYaw=180;
            var crab=s.fight.enemies[0];
            hunt.Warp(0,crab.pos+Vector3.forward*1.32f);
            hunt.Driven=new HuntInput{guardTap=true,block=true,yaw=180};
            for(int j=0;j<100 && (crab.wind<=0 || crab.wind>.19f);j++)yield return Wait(1);
            Check(crab.wind>0 && hand.cut==Cut.Guard && hand.guard==0,"guard timing setup");
            PlugIn();
            InputSystem.QueueStateEvent(proofMouse,new MouseState().WithButton(MouseButton.Right));
            yield return Stroke(Key.Escape);
            int frozen=hunt.State.frame;
            yield return Wait(9);
            Expect(hunt.State.frame==frozen && hand.cut==Cut.Guard,"local pause advanced combat");
            yield return Stroke(Key.Escape);
            Debug.Log($"STRIKE_PAUSE world={hunt.State.frame-frozen} guard={hand.cut} fresh={hand.guard:F3}");
            Expect(hunt.State.frame>frozen && hand.cut==Cut.Guard && hand.guard==0,"resume cleared or renewed guard");
            Unplug();
            hunt.Leave();
            yield return Wait(9);
            Tap("hunt");
            hunt.Begin(true,false,false);
            PlugIn();
            InputSystem.QueueStateEvent(proofMouse,new MouseState().WithButton(MouseButton.Right));
            yield return Wait(18);
            hand=hunt.State.fight.duel[0];
            Debug.Log($"STRIKE_GUARD hp={Traveler.hp:F4} parries={hand.parries} action={hand.cut}");
            Expect(Traveler.hp>0 && Traveler.hp<8 && hand.parries==0,"held shield on resume");
            InputSystem.QueueStateEvent(proofMouse,new MouseState());
            yield return Wait(1);
            Unplug();
            Check(failures==0,"Strike behavior failures "+failures);
            Debug.Log("STRIKE_OK keyboard_mouse=1 archive=6 pause=1");
        }
    }
}
