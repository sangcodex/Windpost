using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator BenchPress(int code,bool click=true)
        {
            float s=Min(Screen.width/1440f,Screen.height/860f);
            var at=HuntGame.BenchRect(code,Screen.width/s,Screen.height/s).center;
            yield return PointMouse(UITarget(at.x,at.y),click);
        }

        IEnumerator HuntCraftProof()
        {
            Tap("hunt");PlugIn();
            hunt.Begin(false,false,false);
            hunt.CameraYaw=0;
            yield return Wait(34);
            var sea=hunt.Tides;
            var coast=hunt.State.tide;
            var parts=coast.works;
            var guide=sea.Guide;
            var start=Traveler.pos;
            phase="Builder overlay";
            yield return Stroke(Key.B);
            Check(sea.Building,"Build toggle");
            yield return BenchPress(16);
            yield return Still("01-manual");
            Check(sea.Instructions && parts.Count==0,"Guide opened without placing "+Mouse.current.position.ReadValue());
            yield return Stroke(Key.Escape);
            yield return Wait(7);
            Check(!sea.Instructions && sea.Building,"Escape did not return to palette");
            yield return HoldFor(17,Key.A,Key.W);
            Check(sea.Pan.x< -4 && sea.Pan.y>4 && (Traveler.pos-start).sqrMagnitude<.004f,"Camera pan "+sea.Pan);
            IEnumerator Aim(float x,float z,float y,bool click=false,MouseButton button=MouseButton.Left)
            {
                var pixel=lens.WorldToScreenPoint(new Vector3(x,y,z));
                phase=$"Craft {guide.type} on {x},{z} y={y}";
                yield return PointMouse(pixel,click,button);
                Debug.Log($"RUNE_POINTER target={x},{z} aim={guide.at:F3} yaw={guide.yaw} id={sea.SelectedId} tier={guide.tier} n={parts.Count} wood={hunt.State.wood} note={Traveler.notice} mode={sea.Instruction}");
            }
            yield return BenchPress(9);
            yield return BenchPress(4);
            Check(guide.type==OakFloor && parts.Count==0,"Choose floor");
            yield return Stroke(Key.RightBracket);
            Check(guide.lift==1,"Raise");
            yield return Stroke(Key.LeftBracket);
            yield return Aim(-7,19,sea.Ocean,true);
            Check(parts.Count==1 && parts[0].at==new Vector2(-7,19),"Terrain probe");
            float y=parts[0].Elevation;
            yield return Aim(-7.071f,22.64f,sea.Ocean,true);
            Check(parts.Count==2 && parts[1].at==new Vector2(-7,23) && parts[1].Elevation==y,"Deck edge");
            yield return BenchPress(10);
            yield return BenchPress(2);
            yield return Aim(-7.19f,21.15f,y,true);
            Check(parts.Count==3 && parts[^1].type==OakDoor && parts[^1].at==new Vector2(-7,21),"Door snap");
            yield return Stroke(Key.Digit2);
            yield return Aim(-5.22f,23.09f,y,true);
            Check(parts.Count==4 && parts[^1].at==new Vector2(-5,23) && parts[^1].yaw==90,"Window snap");
            yield return Aim(-7,24.77f,y,true);
            Check(parts.Count==5 && parts[^1].at==new Vector2(-7,25) && parts[^1].yaw==0,"Joined corner");
            yield return Still("02-dryfit");
            yield return Aim(-7,25,y+2.65f);
            int at=parts[^1].id;
            Check(sea.SelectedId==at,"Select upper edge");
            int wood=hunt.State.wood;
            yield return Stroke(Key.C);
            yield return Stroke(Key.J);
            Check(parts.Count==5 && parts[^1].dye==1 && hunt.State.wood==wood,"Lacquer");
            yield return Stroke(Key.LeftShift,Key.J);
            Check(parts[^1].type==StoneWindow && parts[^1].dye==1 && hunt.State.wood==wood-1,"Masonry");
            yield return Stroke(Key.Digit8);
            yield return Stroke(Key.Period);
            yield return Aim(-7,23,y+3,true);
            Check(parts.Count==6 && parts[5].type==Gable && parts[5].tier==1,"Raised roof");
            yield return Still("03-raised");
            yield return Stroke(Key.Comma);
            yield return BenchPress(18);
            yield return BenchPress(12);
            yield return BenchPress(1,false);
            yield return Still("04-gallery");
            yield return BenchPress(1);
            Check(guide.type==LampChair && guide.tier==0 && sea.LowOnly,"Layer switch");
            yield return Stroke(Key.Space);
            yield return Stroke(Key.E);
            yield return Stroke(Key.LeftShift,Key.R);
            Check(!sea.Grid,"Free placement");
            yield return Aim(-8.163f,23.481f,y,true);
            Check(parts.Count==7 && parts[^1].yaw==16 &&
                Vector2.Distance(parts[^1].at,new Vector2(-8.163f,23.481f))<.015f,"Precise chair and fine turn");
            var chair=parts[^1];
            yield return Aim(chair.at.x,chair.at.y,y+.45f);
            Check(sea.SelectedId==chair.id,"Pick chair");
            yield return Stroke(Key.X);
            yield return Aim(-8.31f,23.54f,y,true);
            Check(parts.Count==7 && !sea.Moving && parts[^1].at.x< -8.28f,"Move chair");
            yield return Stroke(Key.Space);
            yield return Still("05-cutaway");
            yield return Stroke(Key.V);
            yield return Aim(-10,18,sea.Ocean);
            yield return Stroke(Key.L);
            yield return Aim(-4,26,sea.Ocean);
            yield return Still("06-selection");
            yield return Stroke(Key.L);
            Check(coast.pattern.Count==7 && coast.drawing>0,"Plan size "+coast.pattern.Count);
            wood=hunt.State.wood;
            yield return Stroke(Key.P);
            yield return Aim(-15,20,sea.Ocean);
            Check(sea.Printing && !sea.Blocked && sea.PlanCost==80-wood,"Blueprint estimate "+sea.Instruction);
            yield return Still("07-outline");
            yield return Aim(-15,20,sea.Ocean,true);
            Check(parts.Count==14 && hunt.State.wood==wood*2-80,"Blueprint stamp");
            yield return Aim(-15,20,sea.Ocean,true);
            Check(parts.Count==14 && Traveler.notice=="works.overlap","Overlapping plan accepted");
            yield return Stroke(Key.Z);
            Check(parts.Count==7 && hunt.State.wood==wood,"Undo");
            yield return Stroke(Key.LeftShift,Key.P);
            yield return Aim(-15,20,sea.Ocean,true);
            Check(parts.Count==7 && parts[0].at.x< -11 && hunt.State.wood==wood,"Group relocation");
            yield return Stroke(Key.Z);
            yield return Stroke(Key.Backspace);
            Check(parts.Count==7,"Unconfirmed batch removal");
            yield return Stroke(Key.Backspace);
            Check(parts.Count==0 && hunt.State.wood==80,"Removal refund");
            yield return Stroke(Key.Z);
            Check(parts.Count==7 && hunt.State.wood==wood,"Batch reversion");
            yield return Stroke(Key.Z);
            Check(parts.Count==7 && parts[^1].at==chair.at,"Stacked undo");
            yield return Stroke(Key.Z);
            Check(parts.Count==6,"Third undo");
            yield return BenchPress(8);
            // Reset the heading before dragging along a line of integer survey marks.
            for(int i=0;i<=20 && guide.yaw!=0;i++)
            {
                yield return Aim(-7,28,sea.Ocean);
                if(guide.yaw==0)break;
                yield return Stroke(guide.yaw<=180?Key.Q:Key.E);
                if(i>=20)Check(false,"Angle "+guide.yaw);
            }
            yield return HoldFor(8,Key.W);
            int before=parts.Count;
            for(int j=0;j<=16;j++)
            {
                var mouse=new MouseState{position=lens.WorldToScreenPoint(new Vector3(-11+j*.5f,sea.Ocean,28))};
                InputSystem.QueueStateEvent(proofMouse,mouse.WithButton(MouseButton.Left));
                yield return Wait(2);
                if(j%2==0)Debug.Log($"RUNE_DRAG x={-11+j*.5f} at={guide.at} yaw={guide.yaw} sampled={sea.LivePreview} n={parts.Count} note={Traveler.notice} tip={sea.Instruction}");
            }
            InputSystem.QueueStateEvent(proofMouse,new MouseState());
            yield return Wait(4);
            yield return Still("08-drag");
            Check(parts.Count==before+3 && parts[^1].at.x== -3 && parts[^2].at.x== -7,"Dragged wall "+parts.Count);
            yield return Aim(-7,28,.82f,true,MouseButton.Right);
            Check(parts.Count==before+2 && parts.Exists(w=>w.type==Gable) &&
                !parts.Exists(w=>w.type==Dam && w.at==new Vector2(-7,28)),"Pointer removed wrong piece");
            yield return BenchPress(21);
            Check(sea.Pan==Vector2.zero,"Reset");
            yield return BenchPress(23);
            Check(!sea.Building && hunt.State.Valid(),"Close");
            yield return Wait(8);
            Unplug();
            Debug.Log($"RUNE_CRAFT_OK cards=48 grid=1 manual=16 level=2 tint=1 cutaway=1 blueprint={coast.pattern.Count} group=1 undo=3 drag=3 wood={hunt.State.wood}");
        }
    }
}
