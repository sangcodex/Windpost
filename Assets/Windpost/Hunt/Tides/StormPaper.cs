using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        string stormHeadline,stormNote;
        int stormFrame=-1,stormGrade,stormCrest;

        internal void StormPanel()
        {
            ref var watch=ref State.tide.storm;
            if(!watch.Active && !watch.ShowResult)return;
            // Format once per water sample, never once per IMGUI pass.
            int frame=watch.tick*4+(watch.bell?2:0)+(Me.boat?1:0);
            int crest=0;
            if(Building && watch.Active && Tides.LivePreview && !Tides.Selecting && !Tides.Printing)
            {
                var part=Tides.Selected??Tides.Guide;
                if(part.Barrier)crest=part.Sluice && part.open?-1:1000+RoundToInt(part.Crest*100);
            }
            if(frame!=stormFrame || crest!=stormCrest)
            {
                stormFrame=frame;
                stormCrest=crest;
                stormGrade=Tides.HarborGrade();
                StormForecast(watch);
                if(crest<0)stormNote=T("storm.shut");
                if(crest>0)
                {
                    float top=(crest-1000)*.01f;
                    stormNote=T(top>=watch.Peak?"storm.ready":"storm.short",top);
                }
            }
            float span=Building?339:435,x=width-28-span,y=Building?247:110;
            Color tone=watch.WarningOnly || watch.Active && stormGrade<2?Gold:Green;
            if(badgeCount<badges.Length)badges[badgeCount++]=new Rect(x,y,span,70);
            Bar(x,y,span,70,Dark,9);
            Text(stormHeadline,x+15,y+5,span-23,26,17,tone);
            Text(stormNote,x+15,y+31,span-23,26,16,Paper);
            if(!watch.Active)return;
            float fill=watch.WarningOnly?watch.tick/(float)StormWatch.Warning:
                watch.AtCrest?(watch.tick-StormWatch.Crest)/(float)(StormWatch.Fall-StormWatch.Crest):
                watch.Envelope;
            Bar(x+15,y+59,span-30,4,Teal,2);
            Bar(x+15,y+59,(span-30)*fill,4,tone,2);
        }

        void StormForecast(StormWatch watch)
        {
            if(!watch.Active)
            {
                stormHeadline=T("storm.score",T("storm.grade"+watch.grade),watch.timber,watch.fish);
                stormNote=watch.strike+watch.wear>0?T("storm.cost",watch.wear,watch.strike):
                    watch.nets>0?T("storm.recover",watch.nets):T("storm.calm");
                return;
            }
            if(watch.WarningOnly)
            {
                stormHeadline=T("storm.forecast",watch.severity,CeilToInt(watch.ETA),watch.Peak);
                int cue=watch.tick/(4*StormWatch.Hz)%4;
                stormNote=T(cue==0?watch.severity==3?"storm.raise":"storm.close":
                    cue==1?watch.bell?"storm.sent":"storm.call":
                    cue==2?"storm.supply":"storm.anchor");
                if(Me.boat && Tides.LowBeam())stormNote=T("storm.beam");
                return;
            }
            bool ebb=watch.tick>=StormWatch.Fall;
            int end=ebb?StormWatch.End:watch.AtCrest?StormWatch.Fall:StormWatch.Crest;
            string phase=watch.Diverted?"storm.clear":ebb?"storm.ebb":watch.AtCrest?"storm.crest":"storm.swell";
            stormHeadline=T(phase,CeilToInt((end-watch.tick)*TideGrid.Step),Tides.Ocean);
            bool adrift=Me.boat && !State.tide.belayed && Tides.Leeway(Tides.Boat).sqrMagnitude>.001f;
            stormNote=adrift?T("storm.anchor"):ebb?T("storm.drain"):T("storm.safety"+stormGrade);
            if(watch.Diverted)stormNote=T("storm.cancel");
            if(watch.AtCrest && !adrift && stormGrade>=2)
                stormNote=T(stormGrade==3?"storm.defend3":"storm.defend2",
                    Min(StormWatch.Goal,stormGrade==3?watch.pens:watch.berths),StormWatch.Goal);
        }
    }
}
