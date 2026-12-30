using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntQuarters()
        {
            Tap("hunt");hunt.Select(1,1,1);hunt.Begin(false,false,false);
            yield return Wait(16);
            Debug.Log("RUNE_FIXTURE admitted at the port with a wound");
            var s=hunt.State;
            s.stage=3;s.fight.enemies[0].hp=0;
            Traveler.hp=38;
            yield return WalkTo(0,4.423f);
            yield return ActionAt(4);
            yield return WalkTo(5.926f,5.695f,420);
            yield return WalkTo(5.926f,-2.38f,420);
            hunt.CameraYaw=85;hunt.CameraPitch=21;
            yield return ActionAt();
            Check(Traveler.rest==Resting.Seated,"Table "+hunt.Prompt);
            yield return Still("01-board",21);
            int stock=Traveler.supplies;
            hunt.Driven=new HuntInput{heal=true};
            yield return Still("02-bowl",14);
            Check(Traveler.rest==Resting.Seated && stock-1==Traveler.supplies && Traveler.hp>79 &&
                Traveler.gesture==Chore.Bowl,"Food and seat");
            yield return WalkTo(5.907f,5.678f,420);
            yield return WalkTo(4,5.707f,420);
            yield return WalkTo(4,-5.82f,424);
            yield return WalkTo(-8,-5.82f,424);
            yield return WalkTo(-8,.012f,424);
            yield return ActionAt();
            Check(Traveler.notice=="keep.archiveBefore","Archive");
            yield return WalkTo(-9.63f,.015f,424);
            yield return ActionAt();
            Check(Traveler.rest==Resting.Seated,"Reading seat");
            yield return Still("03-archive",21);
            yield return ActionAt();
            yield return WalkTo(-8.32f,.06f,424);
            yield return WalkTo(-7.341f,2.697f,424);
            yield return ActionAt();
            Check(s.keep.readLog,"Secret not pulled "+hunt.Prompt);
            yield return Wait(14);
            yield return StudyClose("04-desk");
            yield return WalkTo(-8.26f,.32f,424);
            yield return WalkTo(-8,-5.812f,424);
            yield return WalkTo(8,-5.812f,424);
            yield return WalkTo(8,0,424);
            hunt.CameraYaw=-16;hunt.CameraPitch=18;
            yield return Still("05-room",16);
            var a=s.keep.chamber;
            a.Put(0,a.Get(0));
            Check(a.Valid(),"First plan");
            Check(HuntKeep.InRoom(Traveler),"Room floor");
            yield return ArrangeQuarter();
            yield return WalkTo(8.886f,-.06f,424);
            yield return ActionAt();
            Check(s.keep.lampOff,"Still lit");
            yield return StudyClose("11-writing");
            yield return WalkTo(8.912f,2.23f,424);
            yield return StudyClose("12-coats");
            PlugIn();yield return Wait(12);yield return Stroke(Key.E);
            Check(hunt.PackVisible,"Wardrobe");
            yield return Stroke(Key.Escape);Unplug();
            yield return WalkTo(9.206f,3.844f,424);
            yield return StudyClose("13-chest");
            PlugIn();yield return Wait(12);yield return Stroke(Key.E);
            Check(hunt.PackVisible && hunt.Station(Traveler)==GearPlace.Store,"Chest");
            yield return Stroke(Key.Escape);Unplug();
            yield return WalkTo(9.013f,5.853f,424);
            yield return ActionAt();
            Check(s.keep.nightBox,"Open mirror");
            yield return Wait(17);
            yield return StudyClose("14-birds");
            yield return WalkTo(9.19f,7.225f,424);
            yield return ActionAt();
            Check(Traveler.rest==Resting.Seated,"Settle "+hunt.Prompt);
            yield return Still("15-window",22);
            yield return ActionAt();
            yield return WalkTo(7.273f,7.543f,424);
            PlugIn();yield return Wait(11);yield return LeanThrough("16-pane");Unplug();
            yield return WalkTo(7.273f,6.261f,424);
            yield return ActionAt();
            Check(Traveler.notice=="room.tea","Moved tea "+hunt.Prompt);
            yield return StudyClose("17-tea");
            yield return WalkTo(7.378f,3.8f,424);
            yield return ActionAt();
            Check(Traveler.notice is "room.flood" or "room.ebb","Globe");
            yield return StudyClose("18-globe");
            yield return WalkTo(7.505f,0,424);
            yield return StudyClose("19-cherry");
            yield return ActionAt();
            yield return Still("20-turn",9);
            yield return Still("20-sleep",29);
            Check(Traveler.hp==100 && Traveler.notice=="keep.sleep" && Traveler.rest==Resting.Asleep,"Not asleep "+Traveler.notice);
            var stand=Traveler.stand;
            var bed=Traveler.pos;
            hunt.Leave();yield return Wait(10);Tap("hunt");hunt.Begin(true,false,false);
            yield return Still("21-dawn",25);
            var room=hunt.State.keep;
            var cup=room.chamber.Get(2);
            Check(room.nightBox && room.readLog && room.lampOff && room.chamber.revision==3 &&
                cup.Same(new Setting(630,620,15)) && Traveler.rest==Resting.Asleep && (Traveler.pos-bed).sqrMagnitude<.01f,
                "Interrupted night");
            yield return ActionAt();
            Check(!Traveler.AtRest && (Traveler.pos-stand).sqrMagnitude<.012f,"Wake point");
            yield return WalkTo(8,-5.717f,424);
            Debug.Log($"RUNE_QUARTERS_OK revision={room.chamber.revision} yaw={cup.yaw} supper={Traveler.supplies} lamp={!room.lampOff}");
        }

        IEnumerator ArrangeQuarter()
        {
            var k=hunt.State.keep;
            PlugIn();yield return Wait(12);yield return Stroke(Key.B);yield return Wait(6);
            Vector2 Pixel(float x,float z)=>hunt.Eye.WorldToScreenPoint(new Vector3(x,424,z));
            Check(hunt.Decorating && hunt.Eye.orthographic,"Overhead");
            yield return PointMouse(Pixel(5.94f,1.57f));
            yield return Still("06-layout");
            yield return PointMouse(Pixel(5.94f,1.57f),true);
            Check(hunt.Carried==2,"Wrong piece");
            yield return PointMouse(Pixel(10.33f,5.84f),true);
            yield return Still("07-collision");
            Check(hunt.Carried==2 && hunt.CannotPlace=="room.jammed","Crossed mirror "+hunt.CannotPlace);
            yield return PointMouse(Pixel(7.98f,.01f));
            Check(hunt.CannotPlace=="room.person","Crossed player");
            yield return PointMouse(Pixel(5.27f,3.712f));
            Check(hunt.CannotPlace=="room.walls","Crossed wall");
            yield return Stroke(Key.Escape);
            Check(hunt.Carried<0 && k.chamber.revision==0,"Cancel");
            yield return PointMouse(Pixel(6.39f,6.13f));
            yield return Stroke(Key.Digit3);
            yield return Stroke(Key.R);
            yield return Stroke(Key.Q);
            yield return Still("08-drop");
            Check(hunt.CannotPlace==null,"Move "+hunt.CannotPlace);
            yield return Stroke(Key.Enter);
            Check(k.chamber.revision==1 && k.chamber.Get(2).Same(new Setting(640,610,75)),"Rotate");
            yield return Stroke(Key.Z);
            Check(k.chamber.revision==2 && k.chamber.Get(2).Same(RoomPlan.Pieces[2].start),"Undo");
            yield return PointMouse(Pixel(5.94f,1.57f),true);
            yield return PointMouse(Pixel(6.3f,6.2f));
            yield return Stroke(Key.E);
            yield return PointMouse(Pixel(6.3f,6.2f),true);
            yield return Still("09-moved");
            Check(k.chamber.revision==3 && k.chamber.Valid(),"Move again");
            yield return Stroke(Key.B);
            Unplug();
            Check(!hunt.Decorating && !hunt.Eye.orthographic,"Reset lens");
            yield return Still("10-return",19);
        }
    }
}
