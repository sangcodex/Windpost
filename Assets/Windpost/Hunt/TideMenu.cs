using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Input is consumed at the state boundary, before either the world or IMGUI sees a submit.
    public sealed partial class HuntGame
    {
        const float OpeningSeconds=6, SailTime=.38f;
        const int LastChoice=6;
        bool atSea,titleOnly,titleHold,titleMatte,duoPage,exitQuestion,folio,showSamples;
        bool leaving,departResume,departNetwork,departGuest;
        float departure,openingLanded,seaTime,focusRow,needle;
        int menuIndex,seaLight,skipFrame=-1,returnSlot=-1;
        float confirmAt;
        bool acceptReplacement;
        internal bool Replacing=>confirm;
        internal int ActiveSlot=>book.Slot;
        void ConfirmNewVoyage()
        {
            if(confirm || !book.Exists)return;
            GUIFocusOff();
            confirm=true;
            acceptReplacement=false;
            confirmAt=PortraitClock+.38f;
        }
        void GUIFocusOff()
        {
            if(Event.current!=null)GUI.FocusControl(null);
            editingIp=false;
        }
        readonly string[] voyageDates=new string[HuntArchive.Slots];
        internal bool UsingPad{get;private set;}
        internal bool OpeningVisible=>atSea;
        internal float OpeningTime=>seaTime;
        internal int SelectedEntry=>menuIndex;
        internal int SkyChoice{get=>seaLight;set=>seaLight=Clamp(value,0,3);}
        internal bool PaperEdition{get=>folio;set=>folio=value;}
        internal bool InCabin=>comfort;
        bool HasContinue=>voyages[book.Slot].world!=null;
        bool EntryAvailable(int i)=>i switch
        {
            0=>HasContinue,
            2=>!DirectorEnabled && Application.platform!=RuntimePlatform.WebGLPlayer,
            5=>!DirectorEnabled,
            6=>Application.platform!=RuntimePlatform.WebGLPlayer,
            _=>true
        };

        internal void ReplayOpening(bool skip=false)
        {
            if(Running)return;
            EndPreview();
            atSea=true;
            titleOnly=!skip && bay.Has("--tide-title");
            showSamples=bay.Has("--tide-components");
            folio=bay.Has("--tide-folio");
            titleHold=titleMatte=exitQuestion=editingIp=confirm=duoPage=about=comfort=leaving=false;
            seaTime=skip || ReducedMotion?OpeningSeconds:0;
            toastTime=departure=0;
            if(returnSlot>=0 && voyages[returnSlot].world!=null && book.Slot!=returnSlot)SelectSlot(returnSlot);
            returnSlot=-1;
            if(!HasContinue)
                for(int i=0;i<voyages.Length;i++)if(voyages[i].world!=null){SelectSlot(i);break;}
            menuIndex=HasContinue?0:1;
            focusRow=menuIndex;
            skipFrame=Time.frameCount;
            SetMouse();
        }

        void CloseOpening()
        {
            atSea=titleOnly=editingIp=about=comfort=exitQuestion=false;
            if(seaSet)seaSet.gameObject.SetActive(false);
        }

        internal void ChooseEntry(int n)
        {
            if(Running || !atSea || !EntryAvailable(n) || leaving)return;
            if(n!=0)Sound("vellum",1,.55f);
            menuIndex=n;
            switch(n)
            {
                case 0:RequestDeparture(true,false,false);break;
                case 1:
                case 2:
                    duoPage=n==2;
                    returnSlot=book.Slot;
                    int slot=book.Slot;
                    if(!duoPage)
                        for(int k=0;k<voyages.Length;k++)if(!voyages[k].Present){slot=k;break;}
                    SelectSlot(slot);
                    CloseOpening();
                    break;
                case 3:preferenceRow=0;comfort=true;break;
                case 4:about=true;break;
                case 5:Exit=true;break;
                case 6:exitQuestion=true;break;
            }
        }

        void RequestDeparture(bool resume,bool network,bool guest)
        {
            if(leaving || Running)return;
            if(guest && !HuntLink.ValidInvitation(Invitation)){Toast(T("voyage.ask"));return;}
            if(!guest && !resume && book.Exists)
            {
                if(!confirm){ConfirmNewVoyage();return;}
                if(PortraitClock<confirmAt)return;
            }
            if(!guest && !resume && voyages[book.Slot].newer){Toast(T("voyage.newer"));return;}
            leaving=true;
            departure=0;
            departNetwork=network;departResume=resume;departGuest=guest;
            Sound("seal",1,.38f);
        }

        void FocusEntry(int n)
        {
            if(menuIndex==n || !EntryAvailable(n))return;
            menuIndex=n;
            Sound("shell",.97f+n*.012f,.36f);
        }

        // Queue one small load at a time. Skip never waits for the queue.
        int warmIndex;
        ResourceRequest loadingPortrait;
        void PrepareCards()
        {
            if(warmIndex>=8 || seaTime<.16f+.27f*warmIndex || loadingPortrait!=null && !loadingPortrait.isDone)return;
            int card=warmIndex++;
            if(card<3)
            {
                int look=StarfallWardrobe.Starter(StarfallWardrobe.Evelyn+card);
                loadingPortrait=Resources.LoadAsync<Texture2D>(StarfallWardrobe.Look(look).Card);
            }
            else if(card==3)loadingPortrait=Resources.LoadAsync<Texture2D>("Hunt/TideMarks");
            else if(card<7)
            {
                int look=StarfallWardrobe.Starter(StarfallWardrobe.Evelyn+card-4);
                if(bay.prefs.quality>0 && look!=Me.appearance)
                    loadingPortrait=Resources.LoadAsync<GameObject>("Models/"+HunterLivery.Key(look));
            }
            else loadingPortrait=null;
        }

        bool TideFrame(float dt,bool usable)
        {
            var pad=Gamepad.current;
            var mouse=Mouse.current;
            if(usable)
            {
                if(pad!=null && pad.wasUpdatedThisFrame &&
                   (pad.startButton.isPressed || pad.dpad.IsPressed() || pad.buttonSouth.isPressed || pad.buttonEast.isPressed ||
                    pad.buttonNorth.isPressed || pad.buttonWest.isPressed || pad.rightStick.ReadValue().sqrMagnitude>.05f))
                    UsingPad=true;
                else if(Keyboard.current?.anyKey.wasPressedThisFrame==true ||
                   mouse!=null && (mouse.leftButton.isPressed || mouse.delta.ReadValue().sqrMagnitude>1))UsingPad=false;
            }
            openingLanded=Max(0,openingLanded-dt);
            if(leaving)
            {
                departure+=dt;
                if(departure>=(ReducedMotion?.035f:SailTime))
                {
                    leaving=false;
                    Begin(departResume,departNetwork,departGuest);
                    openingLanded=Running && !ReducedMotion?.39f:0;
                    departure=0;
                }
                return true;
            }
            if(openingLanded>0)return true;
            if(!usable && !atSea)return false;
            bool cancel=usable && (Press(Key.Escape) || pad?.buttonEast.wasPressedThisFrame==true);
            bool submit=usable && (Press(Key.Enter) || Press(Key.NumpadEnter) || pad?.buttonSouth.wasPressedThisFrame==true);
            if(comfort || about)
            {
                if(cancel){comfort=about=false;guardClick=.17f;}
                else if(comfort && usable)PreferenceKeys(pad,submit);
                else if(about && submit)about=false;
                return true;
            }
            if(!atSea)
            {
                if(!Running && cancel)
                {
                    if(confirm)confirm=freeChoice=false;
                    else ReplayOpening(true);
                    return true;
                }
                if(!Running && usable && !editingIp)
                {
                    if(Press(Key.PageUp) || pad?.leftStick.left.wasPressedThisFrame==true){SelectSlot((book.Slot+2)%3);return true;}
                    if(Press(Key.PageDown) || pad?.leftStick.right.wasPressedThisFrame==true){SelectSlot((book.Slot+1)%3);return true;}
                    if(!confirm && (Press(Key.N) || pad?.rightStickButton.wasPressedThisFrame==true))
                    {
                        ConfirmNewVoyage();
                        return true;
                    }
                    if(confirm)
                    {
                        if(PortraitClock<confirmAt)return true;
                        if(Press(Key.RightArrow) || pad?.dpad.right.wasPressedThisFrame==true)acceptReplacement=true;
                        if(Press(Key.LeftArrow) || pad?.dpad.left.wasPressedThisFrame==true)acceptReplacement=false;
                        if(submit)
                        {
                            if(acceptReplacement)RequestDeparture(false,duoPage,false);
                            else confirm=freeChoice=false;
                            return true;
                        }
                        if(UsingPad && pad?.dpad.IsPressed()==true)return true;
                    }
                }
                return false;
            }
            if(showSamples)
            {
                if(cancel)showSamples=false;
                return true;
            }
            if(titleOnly && usable)
            {
                if(cancel){ReplayOpening(true);return true;}
                if(Press(Key.Space))titleHold=!titleHold;
                if(Press(Key.B))titleMatte=!titleMatte;
                if(Press(Key.R)){seaTime=0;titleHold=false;}
            }
            if(!titleOnly)PrepareCards();
            float before=seaTime;
            if(!titleHold)seaTime+=dt;
            if(before<.78f && seaTime>=.78f)Sound("bell",.46f,.59f);
            if(before<3.54f && seaTime>=3.54f)Sound("splash",.63f,.38f);
            if(before<4.76f && seaTime>=4.76f)Sound("chime",.76f,.54f);
            if(titleOnly)return true;
            float ease=ReducedMotion?1:1-Exp(-dt*18);
            focusRow=Lerp(focusRow,menuIndex,ease);
            needle=LerpAngle(needle,menuIndex==1?22:menuIndex==2?-25:0,ease);
            if(!usable || Time.frameCount==skipFrame)return true;
            if(before<OpeningSeconds)
            {
                if(Keyboard.current?.anyKey.wasPressedThisFrame==true || mouse?.leftButton.wasPressedThisFrame==true ||
                   pad?.buttonSouth.wasPressedThisFrame==true || pad?.startButton.wasPressedThisFrame==true || cancel)
                {
                    seaTime=OpeningSeconds;
                    skipFrame=Time.frameCount;
                    Sound("click",.86f,.4f);
                }
                return true;
            }
            if(exitQuestion)
            {
                if(cancel)exitQuestion=false;
                else if(submit && !bay.Trial)Application.Quit();
                return true;
            }
            if(cancel){exitQuestion=true;return true;}
            int step=Press(Key.DownArrow) || Press(Key.S) || pad?.dpad.down.wasPressedThisFrame==true?1:
                Press(Key.UpArrow) || Press(Key.W) || pad?.dpad.up.wasPressedThisFrame==true?-1:0;
            if(step!=0)
            {
                int j=menuIndex;
                do j=(j+step+LastChoice+1)%(LastChoice+1);while(!EntryAvailable(j));
                FocusEntry(j);
            }
            if(Press(Key.T) || pad?.buttonNorth.wasPressedThisFrame==true)CycleLight();
            if(submit || Press(Key.Space))ChooseEntry(menuIndex);
            return true;
        }

        void CycleLight()
        {
            seaLight=(seaLight+1)%4;
            Sound("paper",.72f,.3f);
        }
    }
}
