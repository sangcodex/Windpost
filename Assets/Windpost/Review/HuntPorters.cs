using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Roadstead;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntPorters()
        {
            Tap("hunt");hunt.Select(0);hunt.Begin(false,false,false);
            yield return Wait(17);
            Debug.Log("RUNE_FIXTURE fill wardrobe, jump to six stacks for arm measurement, desk duty and closing lights");
            var s=hunt.State;
            var book=s.registry;
            var port=hunt.Roads;
            s.stage=10;s.time=1081;s.wardrobe.Discover(10);
            s.keep.under.delivered=true;s.keep.under.finds=15;
            s.homeAt=1000;s.fight.enemies[0].hp=0;
            float reach=0,error=0,wrist=0,tip=0;
            // Offsets already describe the displayed tray in metres.
            var rightHandle=new Vector3(-.23f,.061f,-.146f);
            var leftHandle=new Vector3(.23f,.061f,-.146f);
            int high=0,hands=0;
            for(int i=0;i<StarfallWardrobe.Count;i++)
            {
                int j=i%6;
                phase="Carry "+i;
                hunt.Warp(0,StackAt(j)+Vector3.up*.323f);
                var who=StarfallWardrobe.Look(i);
                Traveler.appearance=i;
                Traveler.weapon=who.Weapon;
                hunt.CameraYaw=-90;hunt.CameraPitch=12;
                yield return Wait(14);
                CheckStarfallModel(0);
                hunt.Driven=new HuntInput{interact=true};
                var skin=hunt.Bodies[0].expedition;
                for(int k=0;k<91;k++)
                {
                    yield return Wait(1);
                    Check(book.first==j+1 && !port.Load(j).gameObject.activeSelf &&
                        port.Parcel(j).gameObject.activeSelf,"Invisible cargo "+k+" "+Traveler.notice);
                    hands++;
                    error=Max(error,port.BasketGap);
                    reach=Max(reach,port.RigTravel);
                    if(skin.Kit)wrist=Max(wrist,skin.HandAngle);
                    else
                    {
                        var crate=port.Parcel(j);
                        var stance=hunt.Combat.Stance(0);
                        var right=crate.position+crate.rotation*rightHandle;
                        var left=crate.position+crate.rotation*leftHandle;
                        error=Max(error,(stance.Primary.Center-right).magnitude);
                        error=Max(error,(stance.SupportHand.Center-left).magnitude);
                    }
                    if(Traveler.ground)tip=Max(tip,hunt.Motion[0].Gap);
                    if(!Traveler.ground && Traveler.pos.y>1.678f)high++;
                    Vector2 motion=k<18?Vector2.zero:k<31?Vector2.right:k<45?Vector2.up:
                        k<60?Vector2.down:k<71?Vector2.left:Vector2.zero;
                    hunt.Driven=new HuntInput{move=motion,jump=k==32,sprint=k>32 && k<55};
                    if(k==33)hunt.CameraYaw=-147;
                    if(k==86)
                    {
                        hunt.CameraYaw=120;hunt.CameraPitch=4;
                        yield return Still("01-carry-"+i,2);
                    }
                }
                Debug.Log($"PORT_RIG suit={i} pos={Traveler.pos:F3} palms={error:F7} reach={reach:F4} wrist={wrist:F2} foot={tip:F4} high={high}");
                hunt.Driven=default;
                yield return Foot(StackAt(j));
                yield return ActionAt();
                Check(book.first==0 && port.Load(j).gameObject.activeSelf &&
                    !port.Parcel(j).gameObject.activeSelf && s.Valid(),"Wrong manifest "+i);
            }
            Check(book.visited==63 && book.sealedAt==0 && high>StarfallWardrobe.Count*7 &&
                error<.001 && reach<.005f && wrist<82,
                $"Carrier hands visited={book.visited} sealed={book.sealedAt} lift={high} palms={error:F7} reach={reach:F4} wrist={wrist:F2}");
            Traveler.appearance=6;
            Traveler.weapon=StarfallWardrobe.Look(6).Weapon;
            float drift=0,minMotion=100;
            for(int j=0;j<6;j++)
            {
                hunt.Warp(0,CounterAt(j)+Vector3.up*.08f);
                Traveler.yaw=hunt.CameraYaw=90;hunt.CameraPitch=9;
                var hand=port.Utensil(j);
                var owner=port.Tradesman(j);
                Check(hand.parent==owner.Joint("HandR") && hand.gameObject.activeInHierarchy,"Missing hand tool");
                yield return Wait(9);
                var tool=hand.position;
                float span=0;
                for(int k=0;k<142;k++)
                {
                    yield return Wait(1);
                    drift=Max(drift,(hand.parent.TransformPoint(.014f,-.075f,.020f)-hand.position).magnitude);
                    span=Max(span,(hand.position-tool).magnitude);
                    if(k==60)
                    {
                        yield return Still("02-work-"+j,1);
                        hunt.CameraYaw=63;
                    }
                }
                Debug.Log($"PORT_HAND stand={j} span={span:F4} wrist={drift:F6}");
                minMotion=Min(minMotion,span);
                var at=owner.root.position;
                book.sealedAt|=1<<j;
                book.lastOrder=book.signedAt[j]=s.time;
                hunt.CameraYaw=90;
                yield return ActionAt();
                yield return Wait(77);
                var shift=(owner.root.position-at).magnitude;
                yield return Still("02-call-"+j,1);
                Check(!hand.gameObject.activeSelf && shift>.043f && shift<1.24f && s.Valid(),"No greeting "+j+" "+shift);
                yield return Wait(110);
                Check((owner.root.position-at).sqrMagnitude<.00001f && hand.gameObject.activeSelf,"Lost station");
            }
            Check(drift<.0002f && minMotion>.02f,"Worker tool stationary or disconnected");
            book.sealedAt=0;
            System.Array.Clear(book.signedAt,0,book.signedAt.Length);
            s.time=2028;
            hunt.Warp(0,WorldAt(-6,Market+.03f,7));
            hunt.CameraYaw=53;hunt.CameraPitch=4;
            yield return Still("03-night",27);
            hunt.Warp(0,Visitor+Vector3.up*.12f);
            Traveler.yaw=90;
            book.round=70.03f;
            hunt.CameraYaw=90;
            yield return Wait(31);
            Check(port.Standing && hunt.Prompt==hunt.T("roles.sign"),"Wrong office hours");
            yield return ActionAt();
            Check(book.met && book.stamps==1 && Traveler.notice=="roles.desk","Empty office");
            yield return Still("04-press",5);
            yield return Foot(OfficeAt(2.911f,1.765f));
            yield return ActionAt();
            var halt=port.Writer.position;
            yield return Wait(14);
            yield return Still("05-hail",4);
            Check(book.stamps==1 && book.looked>book.printer && book.paused &&
                (halt-port.Writer.position).sqrMagnitude<.00001f,"Walking through greeting "+Traveler.notice);
            yield return Foot(Visitor);
            yield return Wait(340);
            Check(!port.Standing && (halt-port.Writer.position).sqrMagnitude>4 && hunt.Save(),"Clerk failed to return");
            Debug.Log($"RUNE_PORTERS_OK appearances={StarfallWardrobe.Count} hands={hands} lift={high} grip={error:F7} reach={reach:F4} angle={wrist:F2} foot={tip:F5} tool={drift:F6} minMotion={minMotion:F4} stamps={book.stamps}");
        }
    }
}
