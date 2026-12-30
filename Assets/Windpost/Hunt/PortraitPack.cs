using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Inspection changes the local camera only. Orders still take the authoritative path.
    public sealed partial class HuntGame
    {
        int supplyFocus;
        const string ArmoryPreference="rune.armory.pinned";
        int pinnedArms=-1;
        readonly int[] rackOrder=new int[HuntMoves.Labels.Length];
        bool IsPinned(int index)=>(pinnedArms & (1<<index))!=0;
        void ArrangeRack()
        {
            if(pinnedArms<0)
                pinnedArms=LocalConfig?PlayerPrefs.GetInt(ArmoryPreference,0)&((1<<rackOrder.Length)-1):0;
            int at=0;
            for(int pass=0;pass<2;pass++)
                for(int i=0;i<rackOrder.Length;i++)
                    if(IsPinned(i)==(pass==0))rackOrder[at++]=i;
        }

        void TogglePinned()
        {
            pinnedArms^=1<<packSlot;
            ArrangeRack();
            if(!LocalConfig)return;
            PlayerPrefs.SetInt(ArmoryPreference,pinnedArms);
            PlayerPrefs.Save();
        }

        int SupplyCount=>Station(Me)==GearPlace.Store?6:4;
        int PackSelection=>packTab switch
        {
            0=>packSlot,1=>packMark,2=>packPin,3=>packStyle,4=>supplyFocus,_=>leaf
        };

        void FocusPackItem(int index)
        {
            switch(packTab)
            {
                case 0:packSlot=index;break;
                case 1:packMark=index;break;
                case 2:packPin=index;break;
                case 3:packStyle=index;break;
                case 4:supplyFocus=index;break;
                case 5:leaf=index;break;
            }
        }

        void ClosePack()
        {
            inventory=false;
            guardClick=.2f;
            SetMouse();
        }

        void ResetFitting()
        {
            ArrangeRack();
            packOrbit=packFocus=packTarget=0;
            admiring=packDrag=false;
            replayAt=-100;
            supplyFocus=0;
            lastGarment=Me.appearance;
        }

        internal void ReplayLook()
        {
            if(!inventory || packTab!=3 || !CanInspect || packStyle<StarfallWardrobe.LegacyCount ||
               !State.wardrobe.Owns(packStyle))return;
            replayAt=showSince=PortraitClock;
            Sound("chime",.93f,.42f);
        }

        bool FittingKeys()
        {
            var pad=Gamepad.current;
            var mouse=Mouse.current;
            if(!CanInspect){admiring=false;replayAt=-100;}
            if(ReplayingLook)
            {
                if(Press(Key.K) || Press(Key.Enter) || Press(Key.Space) ||
                    mouse?.leftButton.wasPressedThisFrame==true || pad?.buttonEast.wasPressedThisFrame==true ||
                    pad?.buttonSouth.wasPressedThisFrame==true)replayAt=-100;
                return true;
            }
            if(CanInspect && (Press(Key.J) || pad?.rightStickButton.wasPressedThisFrame==true))
            {
                admiring=!admiring;
                return true;
            }
            if(pad?.buttonEast.wasPressedThisFrame==true)
            {
                if(admiring)admiring=false;
                else ClosePack();
                return true;
            }
            if(Press(Key.K) || pad?.buttonNorth.wasPressedThisFrame==true)ReplayLook();
            if(CanInspect)
            {
                if(mouse!=null)
                {
                    bool inFrame=PackCentered || mouse.position.ReadValue().x>943*scale;
                    if(mouse.leftButton.wasPressedThisFrame)packDrag=inFrame;
                    if(!mouse.leftButton.isPressed)packDrag=false;
                    if(packDrag)packOrbit+=mouse.delta.ReadValue().x*.36f;
                    if(inFrame)packTarget+=Clamp(mouse.scroll.ReadValue().y,-1,1)*.125f;
                }
                float turn=(Down(Key.D)?1:0)-(Down(Key.A)?1:0);
                if(pad!=null)
                {
                    turn+=pad.rightStick.ReadValue().x;
                    packTarget+=(pad.rightTrigger.ReadValue()-pad.leftTrigger.ReadValue())*PortraitStep;
                }
                packTarget=Clamp01(packTarget);
                packOrbit=Repeat(packOrbit+turn*116*PortraitStep,360);
            }
            if(admiring || ReplayingLook || CleanFrame)return true;
            if(packTab==0 && (Press(Key.P) || pad?.buttonNorth.wasPressedThisFrame==true))
                TogglePinned();
            int columns=packTab==3?StarfallWardrobe.Count/2:1;
            int count=packTab switch {2=>4,3=>StarfallWardrobe.Count,4=>SupplyCount,_=>6};
            int advance=0;
            if(Press(Key.DownArrow) || pad?.dpad.down.wasPressedThisFrame==true)advance=packTab==4?2:1;
            if(Press(Key.UpArrow) || pad?.dpad.up.wasPressedThisFrame==true)advance=packTab==4?-2:-1;
            if(Press(Key.RightArrow) || pad?.dpad.right.wasPressedThisFrame==true)advance=columns;
            if(Press(Key.LeftArrow) || pad?.dpad.left.wasPressedThisFrame==true)advance=-columns;
            if(advance!=0)
            {
                int current=packTab==0?System.Array.IndexOf(rackOrder,packSlot):PackSelection;
                int row=(current+count+advance)%count;
                FocusPackItem(packTab==0?rackOrder[row]:row);
            }
            return false;
        }

        void FittingCaption()
        {
            if(CleanFrame)return;
            if(ReplayingLook)
            {
                float t=(PortraitClock-replayAt)/ReplayDuration;
                float x=(width-420)*.5f,y=height-125;
                var color=GUI.color;
                GUI.color=new Color(1,1,1,ReducedMotion?1:SmoothStep(0,1,Min(t*4,(1-t)*6)));
                Bar(x,y,420,83,Dark,4);
                Sigil(x+44,y+41,61,Gold,ReducedMotion?0:t*70);
                Text(T("outfit."+packStyle),x+96,y+4,307,42,28,Paper,false,true);
                Text(T("starfall.bio."+StarfallWardrobe.Look(packStyle).DefaultSkin),x+96,y+43,312,32,16,Gold);
                GUI.color=color;
                return;
            }
            if(admiring || !CanInspect)return;
            float mid=(943+width)*.5f;
            if(Button(T(UsingPad?"portrait.padInspect":"portrait.inspect"),mid-193,height-89,167,44))
                admiring=true;
            Bar(mid-17,height-89,215,44,Dark,4);
            Text(T(UsingPad?"portrait.controllerWide":"portrait.spinWide"),mid-10,height-89,200,44,16,Paper,true);
        }

        bool PackChoice(int index,float x,float y,float span,string label,int selected,Texture2D icon=null)
        {
            var rect=new Rect(x,y,span,45);
            var e=Event.current;
            bool hot=rect.Contains(e.mousePosition);
            if(hot && (e.type==EventType.MouseMove || e.type==EventType.Repaint && Mouse.current!=null &&
                Mouse.current.delta.ReadValue().sqrMagnitude>0))FocusPackItem(index);
            bool active=selected==index;
            Color ink=active?Teal:Paper;
            Bar(x,y,span,45,active?Paper:hot?Dark:Teal,3);
            float left=x+12;
            if(icon)
            {
                GUI.DrawTexture(new Rect(x+3,y+3,39,39),icon,ScaleMode.ScaleAndCrop);
                left+=39;
            }
            else if(packTab==0 || packTab==3)
            {
                TideIcon(packTab==0?index:6+StarfallWardrobe.Look(index).Role,x+25,y+22,31,active?Teal:Gold);
                left+=39;
            }
            Text(label,left,y,x+span-left-4,45,17,ink);
            if(packTab==0)
            {
                float edge=Me.gear.edge[index]*.01f;
                Bar(x+5,y+42,(span-10)*edge,3,edge<.2f?Brick:Green);
                if(IsPinned(index))Sigil(x+span-19,y+22,25,active?Teal:Gold);
            }
            if(hot || active)Bar(x,y,3,45,Gold);
            if(!GUI.Button(rect,GUIContent.none,GUIStyle.none))return false;
            Sound("click");
            return true;
        }
    }
}
