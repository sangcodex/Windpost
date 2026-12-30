using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static Windpost.StarfallWardrobe;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator PortraitChecks()
        {
            Check(Trial && Has("--hunt-portraits"),"Isolated portrait route required");
            Tap("hunt");
            yield return Wait(6);
            PlugIn();
            var pad=InputSystem.AddDevice<Gamepad>();
            try
            {
                IEnumerator Pad(GamepadButton button)
                {
                    InputSystem.QueueStateEvent(pad,new GamepadState().WithButton(button));
                    yield return Wait(2);
                    InputSystem.QueueStateEvent(pad,new GamepadState());
                    yield return Wait(2);
                }
                yield return Stroke(Key.Digit6);
                yield return Still("01-drift",18);
                Check(Traveler.appearance==Drift && Traveler.weapon==HuntMoves.Twins,"Drift selection");
                CheckStarfallModel(0);
                var distance=Vector3.Distance(lens.transform.position,Traveler.pos);
                hunt.PreviewLens(1);
                yield return Still("02-portrait",19);
                Check(Vector3.Distance(lens.transform.position,Traveler.pos)<distance*.7f,"Portrait dolly");
                hunt.PreviewLens(1,true);
                yield return Still("03-grip",19);
                hunt.PreviewLens(0);
                yield return Wait(14);
                yield return Pad(GamepadButton.RightShoulder);
                Check(Traveler.appearance==Strand && Traveler.weapon==HuntMoves.Heavy,"Pad hunter switch");
                CheckStarfallModel(0);
                yield return Still("04-strand",18);
                var duel=hunt.State.fight.duel[0];
                yield return Stroke(Key.C);
                Check(duel.cut==Cut.Slash,"Combo did not start");
                yield return Still("05-strike",10);
                yield return Wait(21);
                Check(duel.cut==Cut.Back,"Combo did not continue");
                yield return Stroke(Key.Space);
                Check(duel.cut==Cut.Roll,"Roll interrupt");
                yield return Still("06-roll",5);
                yield return Stroke(Key.Digit8);
                Check(Traveler.appearance==Lyssia && duel.cut==Cut.Idle,"Change did not cancel roll");
                CheckStarfallModel(0);
                yield return Stroke(Key.Q);
                Check(duel.cut==Cut.Cast,"Cast preview");
                yield return Still("07-astral",10);
                yield return Stroke(Key.X);
                Check(duel.cut==Cut.Idle,"Pose reset");
                yield return Stroke(Key.Digit6);
                hunt.Begin(false,false,false);
                yield return Wait(96);
                Check(hunt.Running && Traveler.appearance==Drift,"Start changed loadout");
                yield return Stroke(Key.I);
                Check(hunt.PackVisible,"Pack open");
                yield return Stroke(Key.Digit5);
                yield return Stroke(Key.P);
                yield return Still("08-armory",9);
                yield return Stroke(Key.Digit4);
                yield return Stroke(Key.Enter);
                Check(Traveler.weapon==HuntMoves.Twins,"Pinned item changed numeric address");
                yield return Stroke(Key.Tab);
                yield return Stroke(Key.Tab);
                yield return Pad(GamepadButton.RightShoulder);
                yield return Stroke(Key.Digit9);
                Check(hunt.VisibleAppearance(0)==MoonRose && !hunt.State.wardrobe.Owns(MoonRose),"Locked fitting");
                int revision=Traveler.gear.revision;
                yield return Stroke(Key.Enter);
                yield return Still("09-locked",7);
                Check(Traveler.appearance==Drift && Traveler.gear.revision==revision,"Preview granted clothing");
                yield return Stroke(Key.Equals);
                Check(hunt.VisibleAppearance(0)==Strand,"Provisional Strand");
                yield return Stroke(Key.K);
                yield return Still("10-reveal",25);
                Check(Traveler.appearance==Drift && Traveler.gear.revision==revision,"Replay issued order");
                yield return Stroke(Key.Space);
                yield return Stroke(Key.Enter);
                yield return Still("11-dressed",26);
                Check(Traveler.appearance==Strand && Traveler.gear.revision==revision+1,"Dress order");
                yield return Stroke(Key.J);
                yield return HoldFor(14,Key.A);
                yield return Still("12-orbit",5);
                var center=lens.WorldToViewportPoint(Traveler.pos+Vector3.up*.87f);
                Check(Mathf.Abs(center.x-.5f)<.03f,"Inspection did not center");
                yield return Stroke(Key.J);
                yield return Pad(GamepadButton.East);
                Check(!hunt.PackVisible && hunt.VisibleAppearance(0)==Strand,"Pad return");
                yield return Wait(10);
                yield return Stroke(Key.E);
                Check(hunt.State.stage==1 && hunt.State.wardrobe.Owns(Evelyn) && hunt.State.wardrobe.Owns(Kael),
                    "Ferry did not award both adventure outfits");
                yield return Still("13-award",15);
                Check(Traveler.appearance==Strand && Traveler.gear.revision==revision+1,"Award changed outfit");
                Debug.Log("TIDE_PORTRAITS_OK looks=3 combo=1 roll=1 cast=1 locked=1 replay=1 gear=1 centered=1 award=1 virtualPad=1");
            }
            finally
            {
                InputSystem.RemoveDevice(pad);
                Unplug();
            }
        }
    }
}
