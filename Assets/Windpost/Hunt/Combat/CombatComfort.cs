using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        bool comfort;
        int shake,halt,flash,numbers,free;
        internal float Shake=>1-.5f*shake;
        internal float Feedback=>1-.5f*flash;
        internal bool ShowNumbers=>numbers==0;
        internal bool ManualAim=>free!=0;
        bool LocalConfig=>!DirectorEnabled && !bay.Trial && !bay.Has("--hunt-preview");

        // Blocking UI input is not a button-up event. An already raised shield
        // may remain raised through the brief click lock after resuming.
        void ReadCombatFocus(ref HuntInput input)
        {
            input.suspension=halt;
            input.freeAim=ManualAim;
            bool modal=paused || inventory || !focused || !ready || Building || furnishing || surveying;
            if(!modal && guardClick<=0)return;
            input.sheltered=true;
            if(!modal && State.fight.duel[Local].cut==Cut.Guard && Mouse.current!=null &&
                Mouse.current.rightButton.isPressed)
            {
                input.block=true;
                input.yaw=Me.yaw;
            }
        }

        void LoadComfort()
        {
            if(!StorePreferences)return;
            int Read(string name,int max=2)=>Clamp(PlayerPrefs.GetInt(ComfortPrefix+name),0,max);
            shake=Read("shake");
            flash=Read("flash");
            halt=Read("stop");
            numbers=Read("read",1);
            free=Read("aim",1);
        }

        void PersistComfort()
        {
            if(!StorePreferences)return;
            PlayerPrefs.SetInt(ComfortPrefix+"shake",shake);
            PlayerPrefs.SetInt(ComfortPrefix+"flash",flash);
            PlayerPrefs.SetInt(ComfortPrefix+"stop",halt);
            PlayerPrefs.SetInt(ComfortPrefix+"read",numbers);
            PlayerPrefs.SetInt(ComfortPrefix+"aim",free);
            PlayerPrefs.Save();
        }

        void ComfortPanel()
        {
            float x=width*.5f-509,y=height*.5f-324;
            Bar(0,0,width,height,new Color(.016f,.041f,.086f,.44f));
            Bar(x-34,y-34,1086,718,Dark,4);
            Bar(x+502,y+12,1,550,Gold);
            Sigil(x+31,y+37,56,Gold);
            Text(T("sig.prefs"),x+79,y+5,365,64,35,Paper,false,true);
            TideControls(x,y+87);
            float start=x;
            x+=548;
            Text(T("feedback"),x,y+5,447,64,33,Gold,false,true);
            void Setting(string name,int row,ref int value,int steps=3)
            {
                float at=y+86+row*62;
                if(preferenceRow==9+row)Bar(x-9,at+7,3,32,Gold);
                Text(T("comfort."+name),x+4,at,224,49,20,Paper);
                for(int j=0;j<steps;j++)
                {
                    float w=217f/steps;
                    string word=steps==2?T("comfort."+(j==0?"yes":"no")):100-50*j+"%";
                    if(Button(word,x+235+w*j,at,w-6,46,j==value))
                    {
                        preferenceRow=9+row;
                        value=j;
                        PersistComfort();
                    }
                }
            }
            Setting("shake",0,ref shake);
            Setting("stop",1,ref halt);
            Setting("flash",2,ref flash);
            Setting("read",3,ref numbers,2);
            Setting("aim",4,ref free,2);
            Text(T("comfort.timing"),x+4,y+410,448,93,17,Green);
            if(Button(T("comfort.reset"),start,y+593,220,49,preferenceRow==14))ResetCabin();
            Text(T(UsingPad?"sig.setPad":"sig.setKey"),start+232,y+593,517,49,16,Green,true);
            if(Button(T("back"),x+216,y+593,245,49,preferenceRow==15))comfort=false;
        }
    }
}
