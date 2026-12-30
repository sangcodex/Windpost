using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        int sizeChoice=2,windowIndex,readingSize;
        internal bool ReducedMotion{get;private set;}
        float TideScale=>.86f+sizeChoice*.07f;
        static readonly Vector2Int[] Windows={new(1280,720),new(1600,900),new(1920,1080),new(2560,1440)};
        int preferenceRow;
        bool PreferenceTrial=>bay.PreferenceTrial;
        bool StorePreferences=>LocalConfig || PreferenceTrial;
        string PrefPrefix=>PreferenceTrial?"proof.tide.":"rune.tide.";
        string ComfortPrefix=>PreferenceTrial?"proof.comfort.":"rune.comfort.";
        internal float UIScale=>TideScale;
        internal bool IsMoored=>paused;

        void ReadTidePreferences()
        {
            LoadEngraving();
            bay.sound.Ambience=.78f;
            if(StorePreferences)
            {
                ReducedMotion=PlayerPrefs.GetInt(PrefPrefix+"quiet")==1;
                sizeChoice=Clamp(PlayerPrefs.GetInt(PrefPrefix+"size",2),0,2);
                readingSize=Clamp(PlayerPrefs.GetInt(PrefPrefix+"read",0),0,1);
                bay.sound.Ambience=Clamp01(PlayerPrefs.GetFloat(PrefPrefix+"sea",.78f));
            }
            for(int i=0;i<Windows.Length;i++)if(Windows[i].x==Screen.width)windowIndex=i;
        }
        void RememberTide()
        {
            if(!StorePreferences)return;
            PlayerPrefs.SetInt(PrefPrefix+"quiet",ReducedMotion?1:0);
            PlayerPrefs.SetInt(PrefPrefix+"size",sizeChoice);
            PlayerPrefs.SetInt(PrefPrefix+"read",readingSize);
            PlayerPrefs.SetFloat(PrefPrefix+"sea",bay.sound.Ambience);
            PlayerPrefs.Save();
            if(!bay.files.Remember(bay.prefs))Toast(T("error.save"));
        }
        void RestoreTideDefaults()
        {
            var fresh=new Preferences();
            bay.prefs.music=fresh.music;bay.prefs.sounds=fresh.sounds;
            bay.prefs.quality=fresh.quality;
            bay.lighting.SetQuality(fresh.quality);
            bay.sound.Ambience=.78f;
            ReducedMotion=false;sizeChoice=2;readingSize=0;
            RememberTide();
        }
        void PreferenceKeys(Gamepad pad,bool submit)
        {
            int move=Press(Key.DownArrow) || pad?.dpad.down.wasPressedThisFrame==true?1:
                Press(Key.UpArrow) || pad?.dpad.up.wasPressedThisFrame==true?-1:0;
            if(move!=0)
            {
                preferenceRow=(preferenceRow+move+16)%16;
                Sound("shell",1,.38f);
                return;
            }
            int turn=Press(Key.LeftArrow) || pad?.dpad.left.wasPressedThisFrame==true?-1:
                Press(Key.RightArrow) || pad?.dpad.right.wasPressedThisFrame==true?1:0;
            if(preferenceRow>=14)
            {
                if(!submit)return;
                if(preferenceRow==14)ResetCabin();
                else comfort=false;
            }
            else if(turn!=0 || submit)AdjustPreference(preferenceRow,submit?1:turn);
            else return;
            Sound("shell",1.08f,.46f);
        }
        void ResetCabin()
        {
            shake=flash=halt=numbers=free=0;
            RestoreTideDefaults();
            PersistComfort();
        }
        void AdjustPreference(int i,int d)
        {
            if(i>=9)
            {
                int Step(int value,int count=3)=>(value+count+d)%count;
                switch(i)
                {
                    case 9:shake=Step(shake);break;
                    case 10:halt=Step(halt);break;
                    case 11:flash=Step(flash);break;
                    case 12:numbers=Step(numbers,2);break;
                    case 13:free=Step(free,2);break;
                    default:return;
                }
                PersistComfort();
                return;
            }
            var prefs=bay.prefs;
            switch(i)
            {
                case 0:
                    int count=Application.platform==RuntimePlatform.WebGLPlayer?2:3;
                    prefs.quality=(prefs.quality+count+d)%count;
                    bay.lighting.SetQuality(prefs.quality);break;
                case 1:Screen.fullScreen=!Screen.fullScreen;break;
                case 2:
                    windowIndex=(windowIndex+d+Windows.Length)%Windows.Length;
                    var window=Windows[windowIndex];
                    Screen.SetResolution(window.x,window.y,FullScreenMode.Windowed);break;
                case 3:sizeChoice=(sizeChoice+3+d)%3;break;
                case 4:ReducedMotion=!ReducedMotion;break;
                case 5:prefs.music=Clamp01(prefs.music+d*.1f);break;
                case 6:bay.sound.Ambience=Clamp01(bay.sound.Ambience+d*.1f);break;
                case 7:prefs.sounds=Clamp01(prefs.sounds+d*.1f);break;
                case 8:readingSize=1-readingSize;break;
            }
            RememberTide();
        }
        void TideControls(float x,float y)
        {
            var prefs=bay.prefs;
            string Volume(float v)=>RoundToInt(v*100)+"%";
            for(int i=0;i<9;i++)
            {
                float top=y+i*54;
                if(i==preferenceRow)Bar(x-11,top+6,3,32,Gold);
                Text(T("sig.pref."+i),x,top,204,45,19,Paper);
                string value=i switch
                {
                    0=>T("sig.quality."+prefs.quality),
                    1=>T(Screen.fullScreen?"sig.full":"sig.window"),
                    2=>Screen.width+" × "+Screen.height,
                    3=>Volume(TideScale),
                    4=>T(ReducedMotion?"comfort.yes":"comfort.no"),
                    5=>Volume(prefs.music),6=>Volume(bay.sound.Ambience),7=>Volume(prefs.sounds),
                    _=>T("sig.size."+readingSize)
                };
                Text(value,x+248,top,168,45,18,Green,true);
                int d=Button("<",x+201,top,45,45)?-1:Button(">",x+417,top,45,45)?1:0;
                if(d==0)continue;
                preferenceRow=i;
                AdjustPreference(i,d);
            }
        }
    }
}
