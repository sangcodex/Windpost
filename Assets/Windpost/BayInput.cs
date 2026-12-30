using UnityEngine;
using UnityEngine.InputSystem;

namespace Windpost
{
    public sealed partial class BayGame
    {
        Vector2 lastMouse, previousDown;
        float lastTap=-2;
        static bool Web=>Application.platform==RuntimePlatform.WebGLPlayer;
        static bool Held(Key key)=>Keyboard.current!=null && Keyboard.current[key].isPressed;
        static bool Press(Key key)=>Keyboard.current!=null && Keyboard.current[key].wasPressedThisFrame;
        static bool Shift=>Held(Key.LeftShift) || Held(Key.RightShift);
        static bool Mod=>Held(Key.LeftCtrl) || Held(Key.RightCtrl) || Held(Key.LeftMeta) || Held(Key.RightMeta);
        static Vector2 MoveAxis()=>new Vector2((Held(Key.D)?1:0)-(Held(Key.A)?1:0),
            (Held(Key.W)?1:0)-(Held(Key.S) && !Mod?1:0)).normalized;

        void SetPointer()
        {
            bool capture=page==Page.Play && (hero.Walking || view.Photo) && !Web && !Driven;
            Cursor.lockState=capture?CursorLockMode.Locked:CursorLockMode.None;
            Cursor.visible=!capture;
        }

        public void Pointer(Vector2 pixel,bool down,bool pressed,bool release,Vector2 delta,bool right,
            bool pan,float wheel,bool precise,bool alternate)
        {
            bool captured=Cursor.lockState==CursorLockMode.Locked;
            string hit=captured?"":ui.Hit(pixel);
            ui.Pointer=pixel;
            if(down && hit.Length>0)
            {
                sound.Sound("click",1.09f,.43f);
                Act(hit);
                return;
            }
            if(page==Page.Gallery)
            {
                if(right || pressed)gallery.Rotate(delta);
                if(Mathf.Abs(wheel)>.001f)gallery.Scroll(Mathf.Exp(-wheel*.092f));
                return;
            }
            if(page!=Page.Play)return;
            if(Mathf.Abs(wheel)>.001f)view.Zoom(Mathf.Exp(-wheel*.101f));
            if(view.Photo || hero.Walking)
            {
                if(!Web || right || pressed)view.Orbit(delta);
                if(!Web && down && hero.Walking && !view.Photo)Interact();
                return;
            }
            if(down)
            {
                if(brush.tool==Tool.Survey && !alternate && !Hidden)
                {
                    bool twice=Time.unscaledTime-lastTap<.37f && (pixel-previousDown).sqrMagnitude<121;
                    lastTap=Time.unscaledTime;
                    previousDown=pixel;
                    if(twice)
                    {
                        Vector2 point=view.WorldPoint(pixel,out var id);
                        Lot o=State.map.Find(id);
                        if(o!=null && o.kind.House())point=o.Door;
                        if(Field.Inside(point))
                        {
                            view.Visit(point,o!=null && o.kind.House()?o.yaw:State.heading);
                            rotating=panning=false;
                            lastTap=-2;
                            SetPointer();
                            sound.Sound("paper",.76f);
                            return;
                        }
                    }
                }
                rotating=alternate;
                panning=!alternate && (brush.tool==Tool.Survey || Hidden);
                if(!rotating && !panning)
                {
                    var q=view.WorldPoint(pixel,out int lot);
                    brush.Begin(q,precise,lot);
                }
            }
            if(right || rotating && pressed)view.Orbit(delta);
            else if(pan || panning && pressed)
                view.Pan(new Vector2(delta.x,-delta.y)*(view.Distance*.65f/Screen.height));
            else if(!Hidden && brush.tool!=Tool.Survey && !release)
            {
                if(hit.Length>0 && !brush.drawing)brush.Hide();
                else if(delta.sqrMagnitude>.01f || lastMouse!=pixel || !brush.visible || Mathf.Abs(wheel)>.01f)
                {
                    Vector2 q=view.WorldPoint(pixel,out int lot);
                    brush.Hover(q,precise,lot);
                }
            }
            if(release)
            {
                panning=rotating=false;
                if(brush.drawing)
                {
                    if(hit.Length>0)brush.Cancel();
                    else Committed(brush.Release(view.WorldPoint(pixel,out _),precise));
                }
            }
            lastMouse=pixel;
        }

        void InputTick(float dt)
        {
            if(Press(Key.Escape)){Back();return;}
            if(page==Page.Play)
            {
                if(Press(Key.F1)){Act("help");return;}
                if(Press(Key.S) && Mod)Act("save");
                if(Press(Key.T)){Act("time");return;}
                if(Press(Key.M)){Act("mail");return;}
                if(Press(Key.F12))Act("capture");
                if(Press(Key.H))Act("hidden");
                if(Press(Key.Tab)){Act("switch");return;}
                if(Press(Key.P)){Act("photo");return;}
                if(view.Photo)
                {
                    var direction=MoveAxis();
                    view.Drift(new Vector3(direction.x,(Held(Key.E)?1:0)-(Held(Key.Q)?1:0),direction.y),dt*(Shift?2.35f:1));
                }
                else if(hero.Walking)
                {
                    if(Press(Key.V))view.First=!view.First;
                    if(Press(Key.E)){Interact();return;}
                }
                else
                {
                    var input=MoveAxis();
                    if(!Mod)view.Pan(new Vector2(-input.x,-input.y)*dt*view.Distance*.388f);
                    if(Press(Key.Home))view.Home();
                    if(Press(Key.Z))Act(Shift?"redo":"undo");
                    if(Press(Key.Y))Act("redo");
                    if(Press(Key.R))brush.Rotate(Shift?15:90);
                    if(Press(Key.C))brush.Pigment();
                    if(Press(Key.LeftBracket))brush.Adjust(-.4f);
                    if(Press(Key.RightBracket))brush.Adjust(.4f);
                    for(int i=0;i<9;i++)
                        if(Press((Key)((int)Key.Digit1+i)))brush.Choose((Tool)i);
                }
            }
            else if(page==Page.Gallery)
            {
                if(Press(Key.LeftArrow))Act("before");
                if(Press(Key.RightArrow))Act("after");
                if(Press(Key.H))Hidden=!Hidden;
                if(Press(Key.Space))gallery.Auto=!gallery.Auto;
                if(Press(Key.C))Act("clay");
                if(Press(Key.F12))Act("capture");
            }
            Mouse m=Mouse.current;
            if(m==null)return;
            float scroll=m.scroll.ReadValue().y;
            if(Mathf.Abs(scroll)>6)scroll=Mathf.Sign(scroll)*Mathf.Clamp(Mathf.Abs(scroll)/110f,.65f,5f);
            Pointer(m.position.ReadValue(),m.leftButton.wasPressedThisFrame,m.leftButton.isPressed,
                m.leftButton.wasReleasedThisFrame,m.delta.ReadValue(),m.rightButton.isPressed,
                m.middleButton.isPressed,scroll,Shift,Held(Key.LeftAlt)||Held(Key.RightAlt));
        }
    }
}
