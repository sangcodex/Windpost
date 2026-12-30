using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        Texture2D seal,legend,silhouette,west,star,soundings;
        int lastSurface=-1;
        float surfaceAt;
        static readonly Color NightInk=new Color32(7,19,35,255);
        void LoadEngraving()
        {
            seal=Resources.Load<Texture2D>("Tidebound/Seal");
            legend=Resources.Load<Texture2D>("Tidebound/Legend");
            silhouette=Resources.Load<Texture2D>("Tidebound/Ink");
            west=Resources.Load<Texture2D>("Tidebound/West");
            star=Resources.Load<Texture2D>("Tidebound/Star");
            soundings=Resources.Load<Texture2D>("Tidebound/Soundings");
        }
        static void Impression(Texture2D image,Rect r,Color tint)
        {
            if(Event.current.type==EventType.Repaint)
                GUI.DrawTexture(r,image,ScaleMode.StretchToFill,true,0,tint.linear,0,0);
        }
        void Sigil(float cx,float cy,float diameter,Color tint,float degrees=0)
        {
            if(Event.current.type!=EventType.Repaint)return;
            var old=GUI.matrix;
            if(degrees!=0)GUI.matrix=old*Matrix4x4.TRS(new Vector3(cx,cy,0),Quaternion.Euler(0,0,degrees),Vector3.one)*Matrix4x4.Translate(new Vector3(-cx,-cy,0));
            Impression(seal,new Rect(cx-diameter*.5f,cy-diameter*.5f,diameter,diameter),tint);
            GUI.matrix=old;
        }
        void PageMotion()
        {
            int surface=about?8:comfort?7:atSea?0:!Running?1:paused?2:surveying?3:inventory?4:furnishing?5:Building?6:9;
            if(surface!=lastSurface)
            {
                if(lastSurface>=0 && surface is 3 or 4)Sound("vellum",surface==3?.87f:1,.55f);
                surfaceAt=Time.captureDeltaTime>0?Time.time:Time.unscaledTime;
                lastSurface=surface;
            }
            if(ReducedMotion || surface is 0 or 9)return;
            float a=Field.Smooth(0,.22f,(Time.captureDeltaTime>0?Time.time:Time.unscaledTime)-surfaceAt);
            if(Event.current.type==EventType.Repaint)GUI.color=new Color(1,1,1,.42f+.58f*a);
            if(surface==3)GUIUtility.ScaleAroundPivot(Vector2.one*(.96f+.04f*a),new Vector2(width*.5f,height*.5f));
            else GUI.matrix*=Matrix4x4.Translate(new Vector3(surface is 4 or 1?-18*(1-a):0,surface==4?0:8*(1-a),0));
        }
        void EngravedTitle(float cx,float top,float span,float age,bool inked)
        {
            float reveal=Field.Smooth(4.36f,5.69f,age);
            if(reveal<=0)return;
            var old=GUI.color;
            GUI.color=new Color(1,1,1,reveal);
            Color mark=inked?Teal:Gold;
            float size=span*(.31f+.053f*reveal);
            float cy=top+span*.16f;
            float spin=ReducedMotion?0:(reveal-1)*72+needle+2.8f*Sin(age*.48f);
            Sigil(cx,cy,size,mark,spin);
            var r=new Rect(cx-span*.5f,top+span*.38f,span,span*4/9);
            if(!inked)
            {
                Impression(silhouette,new Rect(r.x+1,r.y+3,r.width,r.height),NightInk);
                Impression(legend,r,Color.white);
            }
            else Impression(silhouette,r,Teal);
            float glint=InverseLerp(4.77f,5.96f,age);
            if(!ReducedMotion && glint>0 && glint<1)
            {
                float d=span*.185f*Sin(glint*PI);
                Impression(star,new Rect(r.x+glint*span-d*.5f,r.y+span*.277f-d*.5f,d,d),Paper);
            }
            Text(T("sig.chapter"),cx-span*.6f,r.yMax+5,span*1.2f,span*.101f,RoundToInt(span*.052f),inked?Teal:Paper,true,true);
            GUI.color=old;
        }
        void DrawTitleStage()
        {
            Bar(0,0,width,height,titleMatte?NightInk:new Color(.02f,.06f,.12f,.52f));
            float span=Min(width*.65f,height*.78f);
            EngravedTitle(width*.5f,(height-span*.92f)*.5f,span,seaTime+4.21f,false);
        }
        void OpeningPaper()
        {
            if(showSamples){ComponentsSheet();return;}
            PrepareLettering();
            float cx=folio?304:Max(318,width*.222f);
            float y=(height-850)*.5f;
            float reveal=Field.Smooth(3.8f,5.4f,seaTime);
            float readyAlpha=Field.Smooth(5.21f,5.99f,seaTime);
            Color accent=folio?Teal:Gold,normal=folio?Teal:Paper;
            if(folio)
            {
                Bar(52,0,505,height,new Color(.96f,.895f,.74f,reveal*.965f));
                Bar(67,0,2,height,new Color(.44f,.31f,.17f,reveal));
                Bar(540,0,2,height,new Color(.44f,.31f,.17f,reveal));
                Impression(soundings,new Rect(62,y+555,486,278),new Color(.14f,.33f,.39f,.16f*reveal));
            }
            else
            {
                Impression(west,new Rect(0,0,Min(width,2.92f*cx),height),new Color(.012f,.061f,.137f,reveal*.998f));
                Impression(soundings,new Rect(-52,height-164,cx*1.35f,228),new Color(.52f,.83f,.81f,.075f*reveal));
            }
            EngravedTitle(cx,y+42,393,seaTime,folio);
            if(seaTime<.81f)Bar(0,0,width,height,new Color(.018f,.076f,.132f,1-Field.Smooth(0,.8f,seaTime)));
            if(seaTime<OpeningSeconds && !CleanFrame && !bay.Has("--tide-reel"))
                Text(T("sig.skip"),width-199,height-62,157,37,16,Paper,true);
            if(readyAlpha<=0)return;
            float row=y+433;
            var old=GUI.color;
            GUI.color=new Color(1,1,1,readyAlpha);
            bool enabled=seaTime>=OpeningSeconds && Time.frameCount!=skipFrame && !exitQuestion && !leaving;
            float focusY=row+focusRow*49;
            Bar(cx-156,focusY,312,45,folio?Teal:Paper,2);
            Impression(star,new Rect(cx-148,focusY+10,25,25),folio?Gold:Teal);
            Impression(star,new Rect(cx+123,focusY+10,25,25),folio?Gold:Teal);
            var e=Event.current;
            for(int i=0;i<=LastChoice;i++)
            {
                float at=row+49*i;
                var area=new Rect(cx-156,at,312,45);
                bool available=EntryAvailable(i);
                bool hot=area.Contains(e.mousePosition);
                if(enabled && hot && (e.type==EventType.MouseMove || e.type==EventType.MouseDown ||
                   e.type==EventType.Repaint && !UsingPad && UnityEngine.InputSystem.Mouse.current?.delta.ReadValue().sqrMagnitude>1))FocusEntry(i);
                bool selected=Abs(focusRow-i)<.49f;
                var tint=selected?folio?Paper:Teal:available?normal:Color.Lerp(normal,folio?Paper:NightInk,.29f);
                string value=i==0 && !available?T("sig.none"):T("sig.menu."+i);
                Text(value,area.x,at+(hot && GUIUtility.hotControl!=0?1:0),312,45,i==0 && !available?17:selected?24:22,tint,true,true);
                if(enabled && available && GUI.Button(area,GUIContent.none,GUIStyle.none))ChooseEntry(i);
            }
            Text(T(UsingPad?"sig.pad":"sig.key"),cx-249,y+791,498,38,16,accent,true);
            float right=width-203;
            Bar(right,38,160,43,Dark,3);
            Sigil(right+24,59,29,Gold,seaLight*69);
            Text(T("sig.light."+seaLight)+"   /   0"+(seaLight+1),right+47,38,105,43,17,Paper);
            if(enabled && GUI.Button(new Rect(right,38,160,43),GUIContent.none,GUIStyle.none))CycleLight();
            GUI.color=old;
            if(!exitQuestion)return;
            Bar(0,0,width,height,new Color(.017f,.047f,.09f,.64f));
            float mid=width*.5f,top=height*.5f;
            Bar(mid-266,top-119,532,238,Dark,5);
            Sigil(mid,top-80,50,Gold);
            Text(T("sig.quit"),mid-228,top-45,456,56,29,Paper,true,true);
            if(Button(T("back"),mid-216,top+37,206,49,true))exitQuestion=false;
            if(Button(T("sig.menu.6"),mid+10,top+37,206,49) && !bay.Trial)Application.Quit();
        }

        void DrawDeparture()
        {
            if(!leaving && openingLanded<=0)return;
            float a=leaving?Field.Smooth(0,SailTime,departure):Field.Smooth(0,.39f,openingLanded);
            float left=leaving?0:width*(1-a);
            Bar(left,0,width*a,height,NightInk);
            Bar(leaving?left+width*a:left,0,3,height,Gold);
            if(a>.78f)
            {
                Sigil(width*.5f,height*.47f,101,Gold,a*50);
                Text(T("sig.open"),0,height*.47f+65,width,38,22,Paper,true,true);
            }
        }
        void ComponentsSheet()
        {
            Bar(0,0,width,height,NightInk);
            float x=width*.5f-496,y=height*.5f-317;
            Sigil(x+68,y+58,115,Gold);
            Text(T("sig.showcase"),x+164,y+18,740,62,38,Paper,false,true);
            Text("T I D E B O U N D    /    0 7",x+166,y+80,500,36,18,Green);
            var colors=new[]{Paper,Gold,Green,Brick,Dark,Teal};
            for(int i=0;i<6;i++)Bar(x+i*166,y+160,158,76,colors[i],3);
            for(int i=0;i<3;i++)
            {
                float col=x+i*334;
                if(Button(T("sig.light."+i),col,y+270,323,51,i==seaLight))seaLight=i;
                Text(T("role."+i),col,y+350,320,63,31,Gold,false,true);
                Text(T("role."+i+".info"),col,y+418,309,86,19,Paper);
            }
            Text(T("sig.disabled"),x,y+539,320,55,20,new Color(.6f,.68f,.73f));
            if(Button(T("back"),x+666,y+539,325,55,true))showSamples=false;
        }
    }
}
