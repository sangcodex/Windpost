using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator TidePadProof()
        {
            Check(Trial && Has("--hunt-tidepad"),"Expected a dedicated controller trial");
            Tap("hunt");
            hunt.Select(0);
            hunt.Begin(false,false,false);
            Check(hunt.Running && hunt.Host,"Controller trial needs a solo session");
            yield return Wait(12);
            PlugIn();
            Gamepad pad=InputSystem.AddDevice<Gamepad>();
            try
            {
                IEnumerator Hold(GamepadState state,int frames)
                {
                    InputSystem.QueueStateEvent(pad,state);
                    yield return Wait(frames);
                    InputSystem.QueueStateEvent(pad,new GamepadState());
                    yield return Wait(2);
                }
                var h=hunt.State.players[0];
                var d=hunt.State.fight.duel[0];
                yield return Hold(new GamepadState(GamepadButton.Start),2);
                Check(hunt.IsMoored,"Controller pause");
                yield return Hold(new GamepadState(GamepadButton.East),2);
                Check(!hunt.IsMoored && d.dodges==0,"Controller resume leaked into dodge");
                yield return Wait(7);
                float angle=hunt.CameraYaw;
                yield return Hold(new GamepadState{rightStick=Vector2.right},6);
                Check(hunt.UsingPad && Mathf.Abs(Mathf.DeltaAngle(angle,hunt.CameraYaw))>2,"Controller look");
                yield return Hold(new GamepadState(GamepadButton.RightStick),2);
                Check(Mathf.Abs(Mathf.DeltaAngle(h.yaw,hunt.CameraYaw))<.05f,"Controller recenter");
                yield return Hold(new GamepadState(GamepadButton.North),2);
                Check(hunt.PackVisible,"Controller inventory");
                yield return Hold(new GamepadState(GamepadButton.East),2);
                Check(!hunt.PackVisible && d.dodges==0,"Inventory close leaked into dodge");
                yield return Wait(9);
                InputSystem.QueueStateEvent(pad,new GamepadState{leftTrigger=1});
                yield return Wait(4);
                Check(d.cut==Cut.Guard,"Controller guard");
                yield return Still("pad-guard");
                InputSystem.QueueStateEvent(pad,new GamepadState());
                yield return Wait(6);
                int series=d.series;
                yield return Hold(new GamepadState{rightTrigger=1},2);
                Check(d.series>series,"Controller attack");
                yield return Wait(24);
                yield return Hold(new GamepadState(GamepadButton.RightShoulder),2);
                yield return Wait(12);
                Check(d.cool>0 && d.casts==1,"Controller spell");
                yield return Still("pad-skill");
                yield return Wait(20);
                yield return Hold(new GamepadState(GamepadButton.LeftShoulder),2);
                Check(h.weapon==HuntMoves.Bow,"Controller weapon");
                Vector3 position=h.pos;
                yield return Hold(new GamepadState{leftStick=Vector2.right},10);
                Check((h.pos-position).sqrMagnitude>.005f,"Controller movement");
                yield return Hold(new GamepadState(GamepadButton.East),2);
                Check(d.dodges==1,"Controller dodge");
                yield return Wait(20);
                yield return Stroke(Key.F);
                Check(!hunt.UsingPad && h.weapon==HuntMoves.Staff,"Keyboard handover");
                Debug.Log("TIDE_PAD_OK pause=1 resume=1 inventory=1 guard=1 attack=1 spell=1 move=1 dodge=1 handover=1");
            }
            finally
            {
                InputSystem.RemoveDevice(pad);
                Unplug();
            }
        }
    }
}
