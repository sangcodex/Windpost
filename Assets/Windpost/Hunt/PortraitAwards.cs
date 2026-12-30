using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Compare host receipts, never replay the award transaction itself.
    public sealed partial class HuntGame
    {
        const float AwardSeconds=3.1f;
        int previousLooks=-1,awardQueue,awardLook=-1;
        float awardAge;
        bool CanShowAward=>Running && ready && !paused && !inventory && !about && !furnishing &&
            !surveying && !Building && !Me.AtRest && !UnderThreat() && !HideNotifications && !CompactHud;

        void ObserveAward()
        {
            if(!ready){previousLooks=-1;awardQueue=0;awardLook=-1;return;}
            int owned=State.wardrobe.skins;
            if(previousLooks>=0)awardQueue|=owned & ~previousLooks;
            previousLooks=owned;
            awardQueue&=owned;
            if(awardLook<0 && awardQueue==0)return;
            if(!CanShowAward)return;
            if(awardLook>=0)
            {
                awardAge+=PortraitStep;
                if(awardAge<AwardSeconds && State.wardrobe.Owns(awardLook))return;
                awardLook=-1;
            }
            for(int i=StarfallWardrobe.LegacyCount;i<StarfallWardrobe.Count;i++)
            {
                int bit=1<<i;
                if((awardQueue & bit)==0)continue;
                awardQueue&=~bit;
                if(!State.wardrobe.Owns(i))continue;
                awardLook=i;
                awardAge=0;
                break;
            }
        }

        void DrawAward()
        {
            if(awardLook<0 || !CanShowAward || Event.current.type!=EventType.Repaint)return;
            float t=awardAge/AwardSeconds;
            float a=SmoothStep(0,1,Min(t*8,(1-t)*6));
            float x=width*.5f-196,y=112-(ReducedMotion?0:23*(1-a));
            bool recruited=awardLook==StarfallWardrobe.Lyssia;
            var before=GUI.color;
            GUI.color=before*new Color(1,1,1,a);
            Bar(x,y,392,88,Dark,4);
            Bar(x+43,y,344,1,Gold);
            Bar(x+43,y+87,344,1,Gold);
            Bar(x+4,y+5,78,78,Teal,39);
            Sigil(x+43,y+44,95,Gold,ReducedMotion?0:48*t);
            var image=Headshot(awardLook);
            if(image)GUI.DrawTexture(new Rect(x+12,y+13,62,62),image,ScaleMode.ScaleAndCrop,
                true,0,Color.white,0,31);
            Text(T(recruited?"portrait.newHunter":"portrait.newLook"),x+100,y+9,171,28,17,Green);
            Text(T(recruited?"starfall.name."+awardLook:"outfit."+awardLook),x+98,y+34,180,43,29,Paper,false,true);
            Text(T("portrait.awardHint"),x+250,y+28,135,36,17,Gold,true);
            GUI.color=before;
        }
    }
}
