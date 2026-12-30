using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        bool rotating,previewing;
        int previewMove;
        float portraitDistance,portraitOffset,portraitZoom,closeup;
        Light inspection;
        readonly Texture2D[] headshots=new Texture2D[StarfallWardrobe.Count];
        readonly bool[] loadedHeadshots=new bool[StarfallWardrobe.Count];

        Texture2D Headshot(int index)
        {
            if(loadedHeadshots[index])return headshots[index];
            loadedHeadshots[index]=true;
            var look=StarfallWardrobe.Look(index);
            var photo=Resources.Load<Texture2D>(look.Card);
            if(!photo && look.DefaultSkin!=index)photo=Headshot(look.DefaultSkin);
            return headshots[index]=photo;
        }

        string StoryNotice(int stage)
        {
            string line=T("story."+stage);
            if(awardQueue==0 && awardLook<0)return line;
            if(stage==1)return State.wardrobe.inheritedAdventure?line:line+"   "+T("starfall.ferry");
            for(int i=StarfallWardrobe.LegacyCount;i<StarfallWardrobe.Count;i++)
            {
                if(StarfallWardrobe.Look(i).Stage!=stage || !State.wardrobe.Owns(i))continue;
                string item=T(i==StarfallWardrobe.Lyssia?"starfall.name."+i:"outfit."+i);
                return line+"   "+T("starfall.earned",item);
            }
            return line;
        }

        // Only the local fitting room sees a provisional garment. The host still owns the order.
        internal int VisibleAppearance(int seat)=>seat==Local && inventory && packTab==3?
            packStyle:State.players[seat].appearance;

        void ChooseHunter(int style)
        {
            var look=StarfallWardrobe.Look(style);
            Select(look.Role,style,look.Weapon);
        }

        void EndPreview()
        {
            if(previewing)State.fight.duel[0].Interrupt();
            previewing=false;
            previewMove=remainingCuts=0;
        }

        void Demonstrate()
        {
            PreviewLens(0);
            remainingCuts=0;
            NextGesture();
        }

        // Orbit the actual actor. At the anvil keep both the smith and the player in frame.
        void OutfitCamera()
        {
            var position=motors[Local].transform.position;
            bool centered=PackCentered;
            float replay=SmoothStep(0,1,(PortraitClock-replayAt)/ReplayDuration);
            float reveal=ReplayingLook && !ReducedMotion?Sin(PI*replay):0;
            packFocus=Lerp(packFocus,packTarget,ReducedMotion?1:1-Exp(-10*PortraitStep));
            float zoom=Max(packFocus,.48f*reveal);
            var target=position+Vector3.up*Lerp(.87f,1.22f,zoom);
            if(!centered && keep.PlaceFor(Me)==GearPlace.Smith && packTab<2){WorkLens(position+Vector3.up*.87f);return;}
            if(packTab==3)TideHem(position,packStyle);
            bool wide=Me.weapon==Twins;
            float yawBase=Me.yaw+(centered?180:wide?214:202)+packOrbit+17*reveal;
            var aim=Quaternion.Euler(7,yawBase,0);
            float wish=Lerp(wide && !centered?4.65f:3.23f,1.1f,zoom),best=0;
            for(int k=0;k<7;k++)
            {
                float degrees=(k+1)/2*53*(k%2==0?1:-1);
                var q=Quaternion.Euler(7,yawBase+degrees,0);
                float distance=wish;
                if(Physics.SphereCast(target,.15f,q*Vector3.back,out var hit,wish+.17f,
                    ~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore))distance=Max(.19f,hit.distance-.16f);
                if(distance<=best)continue;
                best=distance;aim=q;
                if(best>=wish*.92f)break;
            }
            float fov=Clamp(Atan(Lerp(wide && !centered?1.65f:1.38f,.39f,zoom)/best)*2*Rad2Deg,39,79);
            float uiWidth=width>0?width:Max(1440,860*Eye.aspect);
            float yawOffset=centered?0:Atan((954/uiWidth)*Eye.aspect*Tan(fov*.5f*Deg2Rad))*Rad2Deg;
            if(!centered && zoom<1 && !Me.AtRest && !Me.pole.Active)
            {
                // Carried swords project in the opposite direction from a drawn blade.
                var inverse=Quaternion.Inverse(aim);
                float low=-Atan2(.38f,best),high=-low;
                void Include(Vector3 p,float margin)
                {
                    var tip=inverse*(p-target);
                    if(best+tip.z<.15f)return;
                    low=Min(low,Atan2(tip.x-margin,best+tip.z));
                    high=Max(high,Atan2(tip.x+margin,best+tip.z));
                }
                int w=Me.weapon;
                var rig=Bodies[Local].expedition;
                var stance=Combat.Stance(Local);
                bool custom=rig.Kit && StarfallWardrobe.Look(VisibleAppearance(Local)).Weapon==w;
                for(int side=0;side<(wide?2:1);side++)
                {
                    var blade=custom?rig.Blade(side):stance.Held(w,side==1);
                    Include(blade.position,.112f);
                    Include(blade.position+blade.up*Length[w],w==Staff?.158f:.099f);
                    if(w==Bow || w==Staff)Include(blade.position-blade.up*.62f,.098f);
                }
                if(w==0)Include(stance.Shield,.272f);
                float u=Eye.aspect*Tan(fov*.5f*Deg2Rad);
                float left=Atan((1930/uiWidth-1)*u)-low,right=Atan(.972f*u)-high;
                float fit=(left<=right?Clamp(yawOffset*Deg2Rad,left,right):(left+right)*.5f)*Rad2Deg;
                yawOffset=Lerp(fit,yawOffset,SmoothStep(0,1,zoom*3));
            }
            Eye.fieldOfView=fov;
            Eye.transform.SetPositionAndRotation(target+aim*Vector3.back*best,aim*Quaternion.Euler(0,-yawOffset,0));
            LightGarment(target,Eye.transform.position+aim*Vector3.right*1.31f);
        }

        void DressKeys(float dt)
        {
            var pad=Gamepad.current;
            if(Press(Key.Digit6))ChooseHunter(StarfallWardrobe.Drift);
            if(Press(Key.Digit7))ChooseHunter(StarfallWardrobe.Strand);
            if(Press(Key.Digit8))ChooseHunter(StarfallWardrobe.Lyssia);
            if(Press(Key.G) || pad?.buttonWest.wasPressedThisFrame==true)Demonstrate();
            if(Press(Key.C) || pad?.buttonNorth.wasPressedThisFrame==true)PreviewAction(Cut.Slash,true);
            if(Press(Key.X))EndPreview();
            if(Press(Key.Q) || pad?.selectButton.wasPressedThisFrame==true)PreviewAction(Cut.Cast);
            if(Press(Key.Space) || pad?.leftStickButton.wasPressedThisFrame==true)PreviewAction(Cut.Roll);
            if(Press(Key.V) || pad?.dpad.right.wasPressedThisFrame==true)SwapStyle(true,1);
            if(Press(Key.F) || pad?.dpad.down.wasPressedThisFrame==true)SwapStyle(false,1);
            if(pad?.dpad.left.wasPressedThisFrame==true)SwapStyle(true,-1);
            if(pad?.dpad.up.wasPressedThisFrame==true)SwapStyle(false,-1);
            if(pad!=null)
            {
                int next=(pad.rightShoulder.wasPressedThisFrame?1:0)-(pad.leftShoulder.wasPressedThisFrame?1:0);
                int owner=StarfallWardrobe.Look(Me.appearance).DefaultSkin;
                if(next!=0)ChooseHunter(StarfallWardrobe.Starter(StarfallWardrobe.Evelyn+
                    (Max(0,owner-StarfallWardrobe.Evelyn)+next+3)%3));
                Me.yaw=Repeat(Me.yaw+dt*116*pad.rightStick.ReadValue().x,360);
                portraitZoom=Clamp01(portraitZoom+(pad.rightTrigger.ReadValue()-pad.leftTrigger.ReadValue())*dt*1.2f);
            }
            var mouse=Mouse.current;
            if(mouse!=null)
                portraitZoom=Clamp01(portraitZoom+Clamp(mouse.scroll.ReadValue().y,-1,1)*.135f);
            Me.yaw=Repeat(Me.yaw+dt*116*((Down(Key.D)?1:0)-(Down(Key.A)?1:0)),360);
        }

        void SwapStyle(bool clothes,int dir)
        {
            EndPreview();
            if(clothes)Me.appearance=(Me.appearance+StarfallWardrobe.Count+dir)%StarfallWardrobe.Count;
            else Me.weapon=(Me.weapon+Length.Length+dir)%Length.Length;
            Sound("paper",clothes?.93f:1.11f,.44f);
        }

        void Wardrobe(bool saved)
        {
            float first=width*.065f+559;
            float center=(first+width)*.5f;
            PortraitDeck(saved,center);
            var e=Event.current;
            if(e.type==EventType.MouseDown && e.button==0 && e.mousePosition.x>first && e.mousePosition.y>PortraitTop && e.mousePosition.y<height-PortraitBottom)
            {
                rotating=true;
                GUI.FocusControl(null);
                e.Use();
            }
            if(e.rawType==EventType.MouseUp)rotating=false;
            if(e.type!=EventType.MouseDrag || !rotating)return;
            Me.yaw=Repeat(Me.yaw-e.delta.x*.56f,360);
            e.Use();
        }

        // Fit the full silhouette and the currently held weapon into the space above the tags.
        void Portrait(float dt)
        {
            AdvanceGesture(dt);
            TideHem(Me.pos,Me.appearance);
            float uiWidth=width>0?width:Max(1440,860*Eye.aspect);
            float uiHeight=height>0?height:Max(860,1440/Eye.aspect);
            float left=CleanFrame?0:.065f+559/uiWidth;
            float bottom=CleanFrame?0:PortraitBottom/uiHeight;
            float top=CleanFrame?0:PortraitTop/uiHeight;
            float v=Tan(Eye.fieldOfView*.5f*Deg2Rad),u=v*Eye.aspect;
            float x=left*u,y=(bottom-top)*v;
            float a=u*(left*2-1),b=v*(bottom*2-1),upper=v*(1-top*2);
            var aim=Quaternion.Euler(4,1.1f,0);
            var inverse=Quaternion.Inverse(aim);
            var center=Me.pos+new Vector3(0,.875f,0);
            float distance=3.46f,minX=float.PositiveInfinity,maxX=float.NegativeInfinity;
            void Include(Vector3 p,float r)
            {
                var q=inverse*(p-center);
                float margin=r*1.23f;
                maxX=Max(maxX,q.x+margin-u*q.z);
                minX=Min(minX,q.x-margin-a*q.z);
                distance=Max(distance,(q.y+margin-q.z*upper)/(upper-y));
                distance=Max(distance,(b*q.z-q.y+margin)/(y-b));
            }
            Include(Me.pos+Vector3.up*1.505f,.235f);
            Include(Me.pos+Vector3.up*.055f,.104f);
            int w=Me.weapon;
            var fighter=Combat.Stance(0);
            var skin=Bodies[0].expedition;
            bool custom=skin.Kit && StarfallWardrobe.Look(Me.appearance).Weapon==w;
            var weapon=custom?skin.Blade(0):fighter.Held(w,false);
            if(w==0)Include(fighter.Shield,.261f);
            if(w==Bow)Include(weapon.position+weapon.up*.617f-weapon.forward*.14f,.064f);
            Include(weapon.position+weapon.up*Length[w],w==Staff?.131f:.095f);
            if(w==Bow || w==Staff)Include(weapon.position-weapon.up*.618f,.094f);
            if(w==Twins)
            {
                var off=custom?skin.Blade(1):fighter.Held(w,true);
                Include(off.position+off.up*Length[w],.094f);
            }
            distance=Max(distance,(maxX-minX)/(u-a));
            float shift=.146f*u;
            distance=Max(distance,maxX/(u-x+shift));
            distance=Max(distance,-minX/(x-a+shift));
            float easing=ReducedMotion?1:1-Exp(-dt*9);
            if(portraitDistance==0)portraitOffset=x*distance;
            portraitDistance=Max(distance,Lerp(portraitDistance,distance,easing));
            portraitOffset=Clamp(Lerp(portraitOffset,x*portraitDistance,easing),
                a*portraitDistance-minX,u*portraitDistance-maxX);
            closeup=Lerp(closeup,portraitZoom,easing);
            bladeBlend=Lerp(bladeBlend,bladeView?1:0,easing);
            const float focusHeight=1.257f;
            var detail=Vector3.Lerp(Me.pos+Vector3.up*focusHeight,weapon.position+weapon.up*.108f,bladeBlend);
            center=Vector3.Lerp(center,detail,closeup);
            // Leave the crown and chin inside the visible space between the two panels.
            float frameHeight=Max(.42f,1-top-bottom);
            float faceRange=.31f+.352f/(v*frameHeight);
            float reach=Lerp(faceRange,1.17f,bladeBlend);
            float distanceToSubject=Lerp(portraitDistance,reach,closeup);
            float lateral=Lerp(portraitOffset,x*reach,closeup);
            Eye.transform.SetPositionAndRotation(center-aim*new Vector3(lateral,y*distanceToSubject,distanceToSubject),aim);
            LightGarment(center,Eye.transform.position+aim*Vector3.right*1.12f);
        }
    }
}
