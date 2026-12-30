using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    // The lobby has a scratch duel. Never run its sequence on a live voyage.
    public sealed partial class HuntGame
    {
        const float PortraitTop=103,PortraitBottom=215,PortraitSpan=712;
        const float RiseSeconds=.56f,PreviewRate=.82f;
        // Capture steps are deterministic even when a frame takes longer to encode.
        static float PortraitClock=>Time.captureDeltaTime>0?Time.time:Time.unscaledTime;
        static float PortraitStep=>Time.captureDeltaTime>0?Time.captureDeltaTime:Time.unscaledDeltaTime;
        int remainingCuts;
        bool bladeView;
        float bladeBlend;
        int lastGarment=-1;
        float showSince=-100;
        float packOrbit,packFocus,packTarget;
        bool admiring,packDrag;
        float replayAt=-100;
        const float ReplayDuration=2.35f;
        bool CanInspect=>!Me.boat && Me.hp>0;
        bool PackCentered=>CleanFrame || admiring || ReplayingLook;
        bool ReplayingLook=>inventory && packTab==3 && CanInspect && PortraitClock-replayAt<ReplayDuration;

        internal void PreviewLens(float zoom,bool weapon=false)
        {
            if(Running)return;
            portraitZoom=Clamp01(zoom);
            bladeView=weapon;
        }

        internal void PreviewAction(Cut action,bool combo=false)
        {
            if(Running)return;
            EndPreview();
            if(action==Cut.Idle)return;
            PreviewLens(0);
            if(combo && action==Cut.Slash)
            {
                remainingCuts=Me.weapon==Twins?3:Me.weapon==Staff?1:2;
                previewMove=1;
            }
            StartGesture(action);
        }

        void StartGesture(Cut action)
        {
            var duel=State.fight.duel[0];
            duel.Interrupt();
            previewing=true;
            duel.strike=Me.weapon;
            duel.series++;
            duel.combo=previewMove;
            duel.cut=action;
            if(action is Cut.Roll or Cut.Step)duel.dodges++;
        }

        void AdvanceGesture(float dt)
        {
            if(!previewing)return;
            var duel=State.fight.duel[0];
            duel.age+=dt*PreviewRate;
            var stroke=Timing(duel.cut,duel.strike);
            if(!duel.sent && Swing(duel.cut) && duel.age>=stroke.start)
            {
                duel.launchedAt=Me.pos;
                duel.sent=true;
            }
            if(duel.age<stroke.total)return;
            if(remainingCuts>0)
            {
                remainingCuts--;
                NextGesture();
            }
            else
            {
                duel.Interrupt();
                previewing=false;
            }
        }

        void NextGesture()
        {
            int count=Me.weapon==Twins?4:Me.weapon==Staff?2:3;
            previewMove=previewMove%count+1;
            StartGesture(Me.weapon==Staff && previewMove==2?Cut.Cast:previewMove==4?Cut.Turn:(Cut)previewMove);
        }

        // Use the existing depth-tested combat mesh. These marks cannot emit hits.
        void TideHem(Vector3 feet,int style)
        {
            if(lastGarment!=style)
            {
                lastGarment=style;
                showSince=PortraitClock;
            }
            float phase=(PortraitClock-showSince)/RiseSeconds;
            bool permanent=!Running && bay.prefs.quality>0;
            if(ReducedMotion || Feedback<=0 || !permanent && phase>=1)return;
            var glint=Combat.Glint;
            var point=feet+Vector3.up*.032f;
            var bronze=Gold.linear;
            var blue=Green.linear;
            float sweep=Sin(PI*Clamp01(phase))*Feedback;
            float angle=permanent?Repeat(PortraitClock*4,360):0;
            if(permanent)
            {
                glint.Ring(point,angle,360,.639f,.012f,bronze,.56f,60);
                glint.Ring(point,angle,360,.62f,.004f,blue,.55f,60);
            }
            for(int i=0;i<7;i++)
            {
                float heading=angle+i*360f/7;
                var axis=Direction(heading);
                float size=i==0?.096f:.05f;
                var p=point+axis*.64f;
                float strength=(permanent?.47f:0)+sweep*.38f;
                glint.Line(p-axis*size,p+axis*size,.015f,bronze,strength);
                glint.Glow(p,.036f,blue,strength);
                if(sweep<=0)continue;
                var rising=point+Direction(heading+phase*60)*(.53f+phase*.17f)+Vector3.up*(phase*(1.13f+.18f*(i%4)));
                glint.Line(rising,rising+Vector3.up*.057f,.012f,bronze,sweep);
                glint.Glow(rising,.038f,blue,sweep*.74f);
            }
            if(sweep<=0)return;
            glint.Ring(point,angle,360,.5f+.53f*phase,.045f,blue,.78f*sweep,48);
            glint.Ring(point+Vector3.up*(phase*1.62f),phase*155,228,.524f,.019f,bronze,.73f*sweep);
        }

        void HunterCard(float x,float y,int owner)
        {
            bool chosen=StarfallWardrobe.Look(Me.appearance).DefaultSkin==owner;
            int starter=StarfallWardrobe.Starter(owner);
            var look=StarfallWardrobe.Look(starter);
            var rect=new Rect(x,y,222,66);
            bool hover=rect.Contains(Event.current.mousePosition);
            Bar(x,y,222,66,chosen?Paper:hover?Teal:Dark,3);
            Bar(x,y+64,222,2,chosen||hover?Gold:Teal);
            var face=Headshot(chosen?Me.appearance:starter);
            if(face)GUI.DrawTexture(new Rect(x+3,y+3,60,60),face,ScaleMode.ScaleAndCrop);
            TideIcon(look.Weapon,x+196,y+33,32,chosen?Teal:Gold);
            Text((owner+1)+"   "+T("starfall.name."+owner),x+77,y+4,111,32,21,chosen?Teal:Paper);
            Text(T(Labels[look.Weapon]),x+77,y+33,106,28,16,chosen?Teal:Gold);
            if(!GUI.Button(rect,GUIContent.none,GUIStyle.none))return;
            GUI.FocusControl(null);
            ChooseHunter(starter);
        }

        void PortraitDeck(bool saved,float center)
        {
            int style=Me.appearance;
            var current=StarfallWardrobe.Look(style);
            bool named=style>=StarfallWardrobe.LegacyCount;
            float x=center-PortraitSpan*.5f,y=20;
            Bar(x,y,PortraitSpan,70,Dark,4);
            Sigil(x+39,y+35,51,Gold);
            string name=T(named?"starfall.name."+current.DefaultSkin:"role."+Me.role);
            Text(name,x+78,y+2,137,38,27,Paper,false,true);
            Text(T("outfit."+style),x+78,y+37,143,25,16,Gold);
            int first=State.wardrobe.Initial(style);
            string note=saved?T("outfit.loaded"):first!=style?T("portrait.origin",T("outfit."+first)):
                named?T("starfall.hint."+style):T("outfit.free");
            Text(note,x+218,y+5,260,60,16,Paper);
            for(int i=0;i<3;i++)
            {
                string key=i==0?"portrait.body":i==1?"portrait.face":"portrait.hand";
                bool chosen=portraitZoom<.1f?i==0:bladeView?i==2:i==1;
                if(Button(T(key),x+491+i*70,y+13,64,44,chosen))PreviewLens(i==0?0:1,i==2);
            }
            y=height-202;
            Bar(x,y,PortraitSpan,184,Dark,4);
            Bar(x+18,y,PortraitSpan-36,1,Gold);
            for(int j=0;j<3;j++)HunterCard(x+15+j*230,y+10,StarfallWardrobe.Evelyn+j);
            for(int j=0;j<2;j++)
            {
                float at=x+15+348*j;
                bool clothes=j==0;
                string hint=UsingPad?clothes?"portrait.padSkin":"portrait.padWeapon":clothes?"portrait.wear":"portrait.blade";
                Text(T(hint),at,y+82,84,44,16,Gold);
                if(Button("<",at+86,y+82,44,44))SwapStyle(clothes,-1);
                string title=T(clothes?"outfit."+style:Labels[Me.weapon]);
                if(Button(title,at+135,y+82,148,44) || Button(">",at+288,y+82,44,44))SwapStyle(clothes,1);
            }
            y+=132;
            if(Button(T(UsingPad?"portrait.padTrial":"starfall.play"),x+15,y,104,44))Demonstrate();
            if(Button(T(UsingPad?"portrait.padSeries":"portrait.series"),x+125,y,102,44))PreviewAction(Cut.Slash,true);
            if(Button(T(UsingPad?"portrait.padDodgeStick":"portrait.dodge"),x+233,y,119,44))PreviewAction(Cut.Roll);
            if(Button(T(UsingPad?"portrait.padCastStick":"portrait.skill",T(Spells[Me.role])),x+358,y,140,44))PreviewAction(Cut.Cast);
            if(Button(T(UsingPad?"portrait.padIdle":"portrait.idle"),x+504,y,93,44))EndPreview();
            Text(T(UsingPad?"portrait.controller":"portrait.spin"),x+600,y,105,44,15,Green,true);
        }
    }
}
