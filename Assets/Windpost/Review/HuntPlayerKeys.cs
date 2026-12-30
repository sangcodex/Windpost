using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Windpost
{
    public sealed partial class BayGame
    {
        Keyboard proofKeys;
        Mouse proofMouse;
        InputSettings.BackgroundBehavior background;

        void PlugIn()
        {
            Check(Trial,"Proof input belongs to the isolated player only");
            background=InputSystem.settings.backgroundBehavior;
            InputSystem.settings.backgroundBehavior=InputSettings.BackgroundBehavior.IgnoreFocus;
            proofKeys=InputSystem.AddDevice<Keyboard>();
            proofMouse=InputSystem.AddDevice<Mouse>();
            InputSystem.onAfterUpdate+=SelectProofControls;
            hunt.DeviceProof=true;
        }

        void SelectProofControls()
        {
            if(Keyboard.current!=proofKeys)proofKeys.MakeCurrent();
            if(Mouse.current!=proofMouse)proofMouse.MakeCurrent();
        }

        void Unplug()
        {
            hunt.DeviceProof=false;
            InputSystem.onAfterUpdate-=SelectProofControls;
            InputSystem.RemoveDevice(proofKeys);
            InputSystem.RemoveDevice(proofMouse);
            InputSystem.settings.backgroundBehavior=background;
        }

        IEnumerator HoldFor(int frames,params Key[] keys)
        {
            InputSystem.QueueStateEvent(proofKeys,new KeyboardState(keys));
            yield return Wait(frames);
            InputSystem.QueueStateEvent(proofKeys,new KeyboardState());
            yield return Wait(2);
        }

        IEnumerator Stroke(params Key[] keys)=>HoldFor(1,keys);

        IEnumerator PointMouse(Vector2 pixel,bool click=false,MouseButton button=MouseButton.Left)
        {
            Check(pixel.x>0 && pixel.x<Screen.width && pixel.y>0 && pixel.y<Screen.height,
                "Off screen "+pixel);
            var pose=new MouseState{position=pixel};
            InputSystem.QueueStateEvent(proofMouse,pose);
            yield return Wait(3);
            if(!click)yield break;
            InputSystem.QueueStateEvent(proofMouse,pose.WithButton(button));
            yield return Wait(1);
            InputSystem.QueueStateEvent(proofMouse,new MouseState{position=pixel});
            yield return Wait(3);
        }

        Vector2 UITarget(float x,float y)
        {
            float scale=Mathf.Min(Screen.width/1440f,Screen.height/860f);
            return new Vector2(x*scale,Screen.height-y*scale);
        }
    }
}
