using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator StudyClose(string title)
        {
            PlugIn();yield return Wait(14);
            float yaw=hunt.CameraYaw,pitch=hunt.CameraPitch;
            var mouse=new MouseState{position=new Vector2(Screen.width*.57f,Screen.height*.47f)};
            InputSystem.QueueStateEvent(proofMouse,mouse.WithButton(MouseButton.Right));
            yield return Still(title,8);
            var body=hunt.Bodies[hunt.Local].root;
            Check(hunt.Watching && !body.gameObject.activeSelf,"No close study "+title+" "+Traveler.pos+" "+hunt.Prompt);
            float lens=hunt.Eye.fieldOfView;
            var scroll=mouse.WithButton(MouseButton.Right);
            scroll.scroll=new Vector2(0,3);
            InputSystem.QueueStateEvent(proofMouse,scroll);
            yield return Wait(3);
            Check(hunt.Eye.fieldOfView<lens,"Zoom "+title);
            InputSystem.QueueStateEvent(proofMouse,new MouseState{position=mouse.position});
            yield return Wait(10);
            Unplug();
            Check(!hunt.Watching && Abs(DeltaAngle(yaw,hunt.CameraYaw))+Abs(hunt.CameraPitch-pitch)<.05f,
                "View not restored "+title);
        }

        IEnumerator HuntCounter()
        {
            Tap("hunt");hunt.Select(3,StarfallWardrobe.Drift,HuntMoves.Twins);
            hunt.Begin(false,false,false);
            yield return Wait(15);
            var h=Traveler;
            var pose=hunt.Bodies[0];
            var actor=pose.expedition;
            var s=hunt.State;
            Debug.Log("RUNE_FIXTURE unlocked dressing for every outfit and workbench, first steps outside");
            s.stage=10;s.wardrobe.Discover(10);s.fight.enemies[0].hp=0;
            int hits=0,frames=0;
            float gap=0,reach=0;
            var hand=Art.Find(pose.root,"Planishing hammer");
            var die=Art.Find(pose.root,"Mint die");
            var soup=Art.Find(pose.root,"Supper");
            var note=Art.Find(pose.root,"Jetty dispatch");
            var stance=hunt.Combat.Stance(0);
            for(int k=StarfallWardrobe.LegacyCount;k<StarfallWardrobe.Count;k++)
            {
                h.appearance=k;
                h.weapon=StarfallWardrobe.Look(k).Weapon;
                h.yaw=180;hunt.CameraPitch=7;hunt.CameraYaw=32;
                yield return Wait(7);
                CheckStarfallModel(0);
                foreach(var action in new[]{Chore.Letter,Chore.Hammer,Chore.Bowl})
                {
                    h.Act(action);
                    var prop=action==Chore.Hammer?hand:action==Chore.Bowl?soup:note;
                    var visible=prop.GetComponentInChildren<Renderer>(true);
                    int sampled=0;
                    bool done=false;
                    for(int n=0;n<50;n++)
                    {
                        yield return Wait(1);
                        if(h.hands<=0)break;
                        if(h.Progress is <.09f or >.915f)continue;
                        Check(stance.Carried && visible.enabled && visible.gameObject.activeInHierarchy,
                            "Invisible "+action+" on "+k);
                        if(actor.Kit)gap=Max(gap,actor.GripError);
                        else
                        {
                            bool stamp=action==Chore.Hammer;
                            var span=prop.right*(action==Chore.Bowl?.136f:.115f);
                            var primary=stamp?hand.position:prop.position-span;
                            var other=stamp?die.position:prop.position+span;
                            gap=Max(gap,(stance.Primary.Center-primary).magnitude);
                            gap=Max(gap,(stance.SupportHand.Center-other).magnitude);
                        }
                        sampled++;frames++;
                        if(h.Progress<.56f || done)continue;
                        done=true;
                        if(action==Chore.Hammer)
                        {
                            reach=Max(reach,StampError(hand,die));hits++;
                        }
                        if(k==StarfallWardrobe.Evelyn || k==StarfallWardrobe.Kael)
                            yield return Still(k+"-"+action,0);
                    }
                    Check(sampled>14 && !visible.gameObject.activeInHierarchy,"Release "+action+" "+k);
                    yield return Wait(3);
                }
            }
            Check(StarfallWardrobe.Count-StarfallWardrobe.LegacyCount==hits && gap<.00014f && reach<.00014f,
                $"Starfall prop contact {hits} {gap} {reach}");
            h.appearance=StarfallWardrobe.Drift;h.weapon=HuntMoves.Twins;
            yield return WalkTo(0,4.45f);
            yield return ActionAt();
            yield return WalkTo(6.58f,5.615f,420);
            yield return WalkTo(6.681f,3.97f,420);
            yield return StudyClose("01-strike");
            yield return WalkTo(6.55f,5.644f,420);
            yield return WalkTo(8.79f,5.588f,420);
            yield return StudyClose("02-press");
            yield return WalkTo(6.508f,5.641f,420);
            yield return WalkTo(-9.833f,5.772f,420);
            yield return StudyClose("03-well");
            yield return WalkTo(-8.215f,3.669f,420);
            yield return StudyClose("04-plates");
            yield return WalkTo(-5.873f,3.513f,420);
            yield return WalkTo(-5.994f,.454f,420);
            yield return WalkTo(-8.331f,.427f,420);
            yield return StudyClose("05-fish");
            Check(s.Valid(),"After looking");
            Debug.Log($"RUNE_COUNTER_OK hits={hits} samples={frames} palm={gap:F6} die={reach:F6} zoom=5");
        }
    }
}
