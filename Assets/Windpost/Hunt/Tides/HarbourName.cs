using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        Keyboard keyboard;
        bool oldIme, accept, cancel, refused;
        string draft="", composition="";
        int composedFrame;
        Vector2 target;
        GUIStyle lettering;
        public bool Naming=>keyboard!=null;

        string Title(WaterName name)=>name==null?game.T("works.pool"):
            !string.IsNullOrEmpty(name.title)?name.title:game.T("works.name"+name.name);
        internal string WaterTitle(Vector2 p)=>grid.Inside(p)?Title(Named(grid.Basin(p))):null;

        void BeginName(Vector2 at)
        {
            if(!grid.Inside(at) || game.State.players[game.Local].boat)return;
            target=at;
            draft=Named(grid.Basin(at))?.title??"";
            composition="";
            composedFrame=-1;
            accept=cancel=refused=false;
            keyboard=Keyboard.current;
            oldIme=keyboard.imeSelected.isPressed;
            keyboard.onTextInput+=Append;
            keyboard.onIMECompositionChange+=Compose;
            keyboard.SetIMEEnabled(true);
            keyboard.SetIMECursorPosition(new Vector2(Screen.width*.5f,Screen.height*.5f));
        }

        void EndName()
        {
            if(keyboard==null)return;
            keyboard.onTextInput-=Append;
            keyboard.onIMECompositionChange-=Compose;
            if(keyboard.added)keyboard.SetIMEEnabled(oldIme);
            keyboard=null;
        }

        void Append(char next)
        {
            if(char.IsControl(next) || keyboard.ctrlKey.isPressed || keyboard.leftMetaKey.isPressed || keyboard.rightMetaKey.isPressed)return;
            if(draft.Length<WaterName.Limit)draft+=next;
            refused=draft.Length>=WaterName.Limit && draft[draft.Length-1]!=next;
        }

        void Compose(IMECompositionString text)
        {
            composition=text.ToString();
            composedFrame=Time.frameCount;
        }

        void EditName(ref HuntInput input)
        {
            input=new HuntInput{yaw=input.yaw};
            var h=game.State.players[game.Local];
            if(!keyboard.added || h.hp<=0 || h.pos.y>=64 || cancel)
            {
                EndName();
                return;
            }
            if(composition.Length!=0 || composedFrame==Time.frameCount)return;
            if(keyboard.escapeKey.wasPressedThisFrame){EndName();return;}
            if(keyboard.backspaceKey.wasPressedThisFrame && draft.Length>0)
            {
                draft=draft.Substring(0,draft.Length-1);
                refused=false;
            }
            bool modifier=keyboard.ctrlKey.isPressed || keyboard.leftMetaKey.isPressed || keyboard.rightMetaKey.isPressed;
            if(modifier && keyboard.vKey.wasPressedThisFrame)
            {
                string pasted=GUIUtility.systemCopyBuffer;
                if(WaterName.Valid(pasted)){draft=pasted;refused=false;}
                else refused=true;
            }
            if(!accept && !keyboard.enterKey.wasPressedThisFrame && !keyboard.numpadEnterKey.wasPressedThisFrame)return;
            accept=false;
            if(!WaterName.Valid(draft)){refused=true;return;}
            input.works=new WorksInput{command=9,at=target,title=draft};
            EndName();
        }

        public void DrawName()
        {
            if(!Naming)return;
            if(lettering==null)lettering=new GUIStyle(GUIStyle.none)
            {
                font=Resources.Load<Font>("Fonts/sans"),alignment=TextAnchor.MiddleCenter,
                richText=false,wordWrap=false,clipping=TextClipping.Clip
            };
            float scale=GUI.matrix.m00;
            float x=Screen.width/(2*scale)-245,y=Screen.height/(2*scale)-118;
            Color ink=new Color32(17,52,57,255),paper=new Color32(255,241,206,255);

            Paint(new Rect(x,y,490,236),ink,10);
            Label(new Rect(x,y+10,490,38),game.T("works.ledger"),Chalk,21);
            var field=new Rect(x+25,y+57,440,52);
            Paint(field,paper,6);
            Label(field,draft+composition+(Time.unscaledTime%1<.6f?"|":""),ink,24);
            Label(new Rect(x+12,y+118,466,29),game.T(refused?"works.badname":"works.advice",draft.Length),paper,16);
            var no=new Rect(x+25,y+164,211,46);
            var yes=new Rect(x+254,y+164,211,46);
            Paint(no,SeaInk,6);Paint(yes,Chalk,6);
            Label(no,game.T("works.dismiss"),ink,18);
            Label(yes,game.T("works.submit"),ink,18);
            if(GUI.Button(no,GUIContent.none,GUIStyle.none))cancel=true;
            if(GUI.Button(yes,GUIContent.none,GUIStyle.none))accept=true;

            void Label(Rect rect,string text,Color c,int size)
            {
                lettering.fontSize=size;
                lettering.normal.textColor=c;
                GUI.Label(rect,text,lettering);
            }
            void Paint(Rect rect,Color c,float r)
            {
                if(Event.current.type==EventType.Repaint)
                    GUI.DrawTexture(rect,Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,c.linear,0,r);
            }
        }
    }
}
