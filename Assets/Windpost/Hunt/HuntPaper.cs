using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        readonly Dictionary<string,string> words=new Dictionary<string,string>();
        readonly Dictionary<int,GUIStyle> fonts=new Dictionary<int,GUIStyle>();
        Font ink,sans;
        float width,height,scale;
        static readonly Color Paper=new Color32(253,241,211,255), Gold=new Color32(235,193,124,255),
            Teal=new Color32(22,49,65,250),Dark=new Color32(9,25,43,236),Green=new Color32(128,215,203,255),
            Brick=new Color32(146,58,40,255);
        void PrepareUI()
        {
            ink=Resources.Load<Font>("Fonts/ink");sans=Resources.Load<Font>("Fonts/sans");
            foreach(var file in Resources.LoadAll<TextAsset>("Hunt"))
            {
                if(file.name=="settings")continue;
                foreach(var line in file.text.Split('\n'))
                {
                    int k=line.IndexOf('=');
                    if(k>0)words.Add(line.Substring(0,k),line.Substring(k+1).Trim().Replace("\u3000","  ").Replace("\\n","\n"));
                }
            }
        }
        public string T(string key,params object[] args)
        {
            string msg=words.TryGetValue(key,out string v)?v:key;
            return args.Length>0?string.Format(msg,args):msg;
        }
        GUIStyle Face(int size,TextAnchor align=TextAnchor.MiddleLeft,bool title=false)
        {
            int id=(int)align*100+size+(title?10000:0);
            if(!fonts.TryGetValue(id,out var style))
            {
                style=new GUIStyle(GUIStyle.none){font=title?ink:sans,fontSize=size,alignment=align,
                    richText=false,wordWrap=true,clipping=TextClipping.Clip};
                fonts[id]=style;
            }
            return style;
        }
        static void Bar(float x,float y,float w,float h,Color color,float r=0)
        {
            if(w>0)GUI.DrawTexture(new Rect(x,y,w,h),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color.linear,0,r);
        }
        void Text(string value,float x,float y,float w,float h,int size,Color color,bool center=false,bool display=false)
        {
            if(readingSize>0 && h>=59 && size>=16 && size<=20 && w>300)size+=2;
            if(display && (value.Contains('·') || value.Contains('²') || value.Contains('↑') ||
                value.Contains('→') || value.Contains('↓')))display=false;
            var face=Face(size,center?TextAnchor.MiddleCenter:TextAnchor.MiddleLeft,display);
            // GUI labels add an extra alpha blend over the carved ivory selection.
            face.normal.textColor=color==Teal?NightInk:color;
            GUI.Label(new Rect(x,y,w,h),value,face);
        }
        bool Button(string label,float x,float y,float w,float h,bool primary=false)
        {
            var rect=new Rect(x,y,w,h);
            bool hot=rect.Contains(Event.current.mousePosition);
            bool pressed=hot && GUIUtility.hotControl!=0;
            var fill=pressed?Gold:hot?Green:primary?Paper:Teal;
            Bar(x,y,w,h,fill,3);
            Bar(x+3,y+h-2,w-6,1,hot?Paper:primary?Gold:new Color(.56f,.71f,.73f,.36f));
            if(primary || hot)Bar(x+1,y+6,2,h-12,primary?Brick:Paper);
            Text(label,x,y+(pressed?1:0),w,h,18,hot||primary?Teal:Paper,true);
            if(!GUI.Button(rect,GUIContent.none,GUIStyle.none))return false;
            Sound("shell",1,.45f);
            return true;
        }
        readonly Rect[] badges=new Rect[32];
        int badgeCount;

        public void Label(Vector3 point,string text,Color color,float ratio=-1)
        {
            if(!HideNames)WorldTag(point,text,color,ratio,false,16);
        }
        float ToastY=>Building || Me.boat?191:Me.tide || Me.recorded?150:110;

        public void Draw()
        {
            if(CastingCard)return;
            scale=Min(Screen.width/1440f,Screen.height/860f);
            scale*=TideScale;
            if(scale<=0)return;
            width=Screen.width/scale;height=Screen.height/scale;
            GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));GUI.depth=-21;
            if(atSea && titleOnly){DrawTitleStage();return;}
            if(DirectorOverlay())return;
            if((leaving || openingLanded>0) && Event.current.type!=EventType.Repaint)return;
            var oldTint=GUI.color;
            PageMotion();
            if(about)About();
            else if(!Running && comfort)ComfortPanel();
            else if(atSea)OpeningPaper();
            else if(!Running)Lobby();
            else if(!ready)AwaitHost();
            else if(paused && comfort)ComfortPanel();
            else if(paused)PausePanel();
            else if(furnishing)RoomPaper();
            else if(surveying)ChartRoom();
            else if(inventory)
            {
                if(InStoryLog)StoryPaper();
                else Bag();
            }
            else if(Event.current.type==EventType.Repaint)Hud();
            if(Running && ready && !paused && !inventory && !about)Tides.DrawName();
            DrawAward();
            GUI.color=oldTint;
            DrawDeparture();
            if(!HideNotifications && !InStoryLog && !(inventory && PackCentered) && !furnishing && toastTime>0 && Event.current.type==EventType.Repaint)
            {
                bool world=Running && ready && !inventory && !paused && !surveying && !about;
                float natural=MeasureText(toast,18)+38;
                float w=Min(world?435:840,natural);
                float y=surveying?height*.5f+389:inventory?height*.5f-364:world?ToastY:height-62;
                float x=world?28:(width-w)*.5f;
                float h=natural>w?Max(64,Ceil(natural/w)*24+14):39;
                float alpha=Clamp01(toastTime*5);
                var previous=GUI.color;
                GUI.color=new Color(1,1,1,alpha);
                Bar(x,y,w,h,Paper,8);
                Text(toast,x+13,y,w-26,h,18,Teal,!world);
                GUI.color=previous;
            }
        }
        void Hud()
        {
            TideReadout();
        }
        void About()
        {
            float x=width*.5f-320,y=height*.5f-240;
            Bar(x-30,y-30,700,540,Dark,14);
            Text(T("about"),x,y,640,58,38,Gold,false,true);
            Text(T("about.text"),x,y+50,640,345,20,Paper);
            if(Button(T("back"),x,y+410,175,50,true))about=false;
        }
        void PausePanel()
        {
            float x=width*.5f-186,y=height*.5f-223;
            if(online && Host)RoomPanel(x,y);
            Bar(x-27,y-30,426,508,Dark,14);
            Text(T("pause"),x,y,372,58,39,Gold,true,true);
            if(online)Text(T("online"),x,y+56,372,35,16,Paper,true);
            if(Button(T("keepgoing"),x,y+106,372,51,true)){paused=false;guardClick=.2f;SetMouse();}
            if(Button(T("feedback"),x,y+169,372,50))comfort=true;
            if(Host && Button(T("save"),x,y+232,372,50))Save(true);
            if(Button(T("about"),x,y+295,372,50))about=true;
            if(Button(T(Host?"leave":"disconnect"),x,y+375,372,52))Leave();
        }
    }
}
