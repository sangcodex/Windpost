using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        int displayMode,layerMask,hiddenPanel;
        bool pointerTaken,priorVisible;
        bool LayerOff(int index)=>(layerMask&(1<<index))!=0;
        internal bool CompactHud=>displayMode==1;
        internal bool CleanFrame=>displayMode==2 || LayerOff(7);
        internal bool HideNames=>CleanFrame || LayerOff(0);
        internal bool HideDamage=>CleanFrame || LayerOff(1);
        internal bool HideObjectives=>CleanFrame || LayerOff(2);
        internal bool HidePrompts=>CleanFrame || LayerOff(3);
        internal bool HideIdentity=>CleanFrame || LayerOff(4);
        internal bool HideNotifications=>CleanFrame || LayerOff(5);

        int ActivePanel=>!Running?0:inventory?1:surveying?2:furnishing?3:Tides.Naming?4:0;

        internal void SetDirectorDisplay(int mode)
        {
            if(!DirectorEnabled || online)return;
            displayMode=Clamp(mode,0,2);
            layerMask&=~(1<<7);
            DisplayChanged();
        }

        void DisplayChanged()
        {
            hiddenPanel=CleanFrame?ActivePanel:0;
            rotating=packDrag=false;
            if(!CleanFrame && !LayerOff(6))ReleasePointer();
        }

        void ReleasePointer()
        {
            if(!pointerTaken)return;
            pointerTaken=false;
            Cursor.visible=priorVisible;
            SetMouse();
        }

        bool DirectorOverlay()
        {
            if(!DirectorEnabled || online)return false;
            // Only conceal an open panel by explicit request. A new one must show its controls.
            if(OperatorInput && CleanFrame && ActivePanel!=0 && ActivePanel!=hiddenPanel)DirectorReturn();
            if(focused && !paused && (CleanFrame || LayerOff(6)))
            {
                if(!pointerTaken)priorVisible=Cursor.visible;
                pointerTaken=true;
                if(Cursor.visible)Cursor.visible=false;
            }
            else ReleasePointer();
            if(slate || CleanFrame)
            {
                if(GUIUtility.hotControl!=0)GUIUtility.hotControl=0;
                if(GUIUtility.keyboardControl!=0)GUIUtility.keyboardControl=0;
            }
            if(Event.current.type==EventType.Repaint)
            {
                if(LayerOff(8) && !CleanFrame && !slate)PortraitGuide();
                if(slate)DirectorSlate();
            }
            // Skip the IMGUI tree for every event, including mouse-up and keyboard events.
            return slate || CleanFrame;
        }

        void PortraitGuide()
        {
            float w=Min(width,height*9/16),h=w*16/9;
            float left=(width-w)/2,top=(height-h)/2;
            Color outside=new Color(0,0,0,.43f);
            var line=Paper;line.a=.64f;
            if(left>0)
            {
                Bar(0,0,left,height,outside);
                Bar(left+w,0,left,height,outside);
            }
            if(top>0)
            {
                Bar(0,0,width,top,outside);
                Bar(0,top+h,width,top,outside);
            }
            Bar(left,top,w,1,line);
            Bar(left,top+h-1,w,1,line);
            Bar(left,top,1,h,line);
            Bar(left+w-1,top,1,h,line);
            line.a=.22f;
            for(int i=1;i<=2;i++)
            {
                Bar(left+w*i/3,top,1,h,line);
                Bar(left,top+h*i/3,w,1,line);
            }
            Text("9 : 16",left+14,top+9,86,28,16,Paper);
        }

        void DirectorSlate()
        {
            float x=width*.5f-352,y=height*.5f-336;
            Bar(x-29,y-22,762,714,Dark,9);
            Bar(x-29,y-22,762,3,Gold);
            Text(T("director.title"),x,y,343,49,36,Gold,false,true);
            Text(T("director.isolated")+"   /   "+T("director.mode."+displayMode),x+392,y,310,49,19,Paper,true);
            Text(T("director.keys",film.displayKey,film.cameraKey,film.storeKey,film.recallKey,film.controlsKey),
                x,y+54,707,38,17,Green);
            Bar(x,y+99,704,1,Green);
            Text(T("director.layers"),x,y+110,312,38,23,Paper);
            for(int i=0;i<9;i++)
            {
                float tx=x+i%3*242,ty=y+157+(i/3)*42;
                bool hidden=i==8?!LayerOff(i):i==7?CleanFrame:LayerOff(i);
                Bar(tx,ty,222,35,Teal,3);
                Text((i+1).ToString(),tx+9,ty,27,35,17,Gold);
                Text(T("director."+i),tx+43,ty,96,35,17,Paper);
                Text(T(hidden?"director.hide":"director.show"),tx+144,ty,67,35,16,hidden?Gold:Green,true);
            }
            Text(T("director.foot"),x,y+282,707,34,16,Green);
            Text(T("director.slots"),x,y+334,124,42,23,Paper);
            for(int i=0;i<film.shots.Length;i++)
            {
                float tx=x+134+i*63;
                Bar(tx,y+334,53,42,i==shot?Paper:Teal,3);
                Text((i+1).ToString(),tx,y+334,53,42,18,i==shot?Teal:Paper,true);
                if(SameStage(film.shots[i]))Bar(tx+7,y+370,39,3,i==shot?Teal:Gold);
            }
            string mode=!freeLens?"actor":hold?"hold":run==CameraRun.Track?"route":
                run==CameraRun.Orbit?"orbit":"fly";
            var look=CurrentCue();
            string dof=look.focus>0?look.focus.ToString("0.0")+" m":T("director.none");
            string time=Mathf.FloorToInt(look.hour).ToString("D2")+":"+FloorToInt(look.hour*60%60).ToString("D2");
            Text(T("director."+mode)+"     "+T("director.spd")+" "+flightSpeed.ToString("0.0")+
                "     "+T("director.view")+" "+look.fov.ToString("0")+"     "+T("director.dof")+" "+dof+
                "     "+T("director.light")+" "+time+"     "+T("director.rain")+" "+look.rain.ToString("P0"),
                x,y+385,705,48,17,Green);
            Bar(x,y+444,704,1,Green);
            Text(T("director.move"),x,y+461,704,39,17,Paper);
            Text(T("director.action"),x,y+502,704,39,17,Paper);
            Text(T("director.sky"),x,y+543,704,39,17,Paper);
            string foot=film.readOnly?"invalid":!CanFly?"return":freeLens && frame.focus>0 &&
                (!filmFocus || bay.lighting.Quality==0)?"dofLow":"note";
            Text(T("director."+foot),x,y+597,704,58,18,Gold);
        }
    }
}
