using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        const float StickYaw=151,StickPitch=94;
        string lastWorldPrompt,padPrompt;

        void PilotLook(float dt)
        {
            var pad=Gamepad.current;
            if(pad==null){UsingPad=false;return;}
            if(pad.rightStickButton.wasPressedThisFrame)
            {
                UsingPad=true;
                yaw=Me.yaw;
            }
            var look=pad.rightStick.ReadValue();
            if(look.sqrMagnitude<=0)return;
            UsingPad=true;
            float step=Min(.066f,dt);
            if(Me.rest==Resting.Scope)step*=sightFov/51;
            yaw=Repeat(yaw+look.x*StickYaw*step+180,360)-180;
            pitch=Clamp(pitch-look.y*StickPitch*step,-24,64);
        }

        HuntInput PilotLens(HuntInput input,float dt)
        {
            var pad=Gamepad.current;
            if(pad==null)return input;
            int zoom=(pad.leftShoulder.isPressed?1:0)-(pad.rightShoulder.isPressed?1:0);
            if(zoom!=0 || pad.rightTrigger.isPressed)UsingPad=true;
            sightFov=Clamp(sightFov+zoom*Min(.066f,dt)*17,6,34);
            input.interact|=pad.buttonWest.wasPressedThisFrame || pad.buttonEast.wasPressedThisFrame;
            input.mark|=pad.rightTrigger.wasPressedThisFrame;
            return input;
        }

        void PilotCommands(Gamepad pad,ref HuntInput input)
        {
            var walk=pad.leftStick.ReadValue();
            if(walk.sqrMagnitude>0 && input.move.sqrMagnitude==0)
            {
                UsingPad=true;
                input.move=Vector2.ClampMagnitude(walk,1).Turn(yaw);
            }
            if(pad.leftTrigger.isPressed || pad.rightTrigger.isPressed || pad.leftShoulder.isPressed ||
                pad.rightShoulder.isPressed || pad.dpad.IsPressed() || pad.buttonEast.isPressed ||
                pad.buttonSouth.isPressed || pad.buttonWest.isPressed)UsingPad=true;
            input.sprint|=pad.leftStickButton.isPressed;
            input.attack|=pad.rightTrigger.wasPressedThisFrame;
            input.held|=pad.rightTrigger.isPressed;
            input.release=(input.release || pad.rightTrigger.wasReleasedThisFrame) && !input.held;
            input.block|=pad.leftTrigger.isPressed;
            input.guardTap|=pad.leftTrigger.wasPressedThisFrame;
            input.skill|=pad.rightShoulder.wasPressedThisFrame;
            input.switchWeapon|=pad.leftShoulder.wasPressedThisFrame;
            input.dodge|=pad.buttonEast.wasPressedThisFrame;
            input.jump|=pad.buttonSouth.wasPressedThisFrame;
            input.heal|=pad.dpad.up.wasPressedThisFrame;
            input.cable|=pad.dpad.down.wasPressedThisFrame;
            input.echo|=pad.dpad.left.wasPressedThisFrame;
            input.tide|=pad.dpad.right.wasPressedThisFrame;
        }

        string PilotPrompt(string message)
        {
            if(!UsingPad || string.IsNullOrEmpty(message))return message;
            if(lastWorldPrompt==message)return padPrompt;
            lastWorldPrompt=message;
            return padPrompt=message.Replace("X ",T("tidehud.south")+" ").Replace("G ",T("tidehud.west")+" ")
                .Replace("R ",T("tidehud.east")+" ").Replace("E ","X ");
        }
    }
}
