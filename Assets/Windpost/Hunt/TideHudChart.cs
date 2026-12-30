using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntPort
    {
        internal Vector2 FerryMarker=>berth.Flat();
        internal Vector2 ReceiptMarker=>post.Flat();
    }

    public sealed partial class HuntGame
    {
        // The inset reuses both print plates of the full chart. Only the player transform,
        // pins and heading need frame-rate updates. The chart owns and disposes both textures.
        Texture2D insetCoast,insetChannels;
        int insetRevision=-1;
        float insetAt=-10;
        const float InsetPeriod=2.5f;
        const float InsetSize=114;
        bool InsetVisible=>!Inside && !Building && !State.tide.storm.Active && !State.tide.storm.ShowResult;

        void TideObjective(Hunter mate)
        {
            bool map=InsetVisible;
            float right=width-HudInset-(map?InsetSize+14:0);
            string step=roadStep??(State.stage==0?T("port.title"):chapterStep);
            string goal=roadGoal??goalText;
            float span=Clamp(Max(MeasureText(step,16),MeasureText(goal,18))+54,292,416);
            float x=right-span;
            Bar(x,30,span,68,Midnight,3);
            Impression(soundings,new Rect(right-153,30,153,68),Etching);
            Bar(x,35,2,58,BrassLine);
            Impression(star,new Rect(x+8,37,22,22),Gold);
            Text(step,x+33,36,span-42,25,16,Gold);
            Text(goal,x+14,60,span-23,34,MeasureText(goal,18)>span-23?16:18,Paper);
            if(map)TideInset(mate);
        }

        void TideInset(Hunter mate)
        {
            chart??=new HarbourSheet(this);
            Vector2 origin=ChartActor(Local);
            bool offshore=!Roadstead.Mainland(origin);
            if(!insetCoast || insetRevision!=State.tide.revision || State.time<insetAt ||
                State.time>=insetAt+InsetPeriod || offshore && !insetChannels)
            {
                insetAt=State.time;
                insetRevision=State.tide.revision;
                insetCoast=chart.Refresh();
                if(offshore)insetChannels=chart.Channels();
            }
            const float half=InsetSize*.5f;
            var center=new Vector2(width-HudInset-half,28+half);
            float x=center.x-half,y=center.y-half;
            float extent=offshore?Roadstead.Limit*2:TideGrid.N;
            float units=InsetSize/extent;
            Vector2 At(Vector2 p)=>center+new Vector2(p.x,-p.y)*units;
            Bar(x-5,y-5,InsetSize+10,InsetSize+10,Midnight,4);
            if(offshore)GUI.DrawTexture(new Rect(x,y,InsetSize,InsetSize),insetChannels);
            float coastWidth=TideGrid.N*units;
            GUI.DrawTexture(new Rect(center.x-coastWidth*.5f,center.y-coastWidth*.5f,coastWidth,coastWidth),insetCoast);
            Outline(x-1,y-1,InsetSize+2,InsetSize+2,1.25f,BrassLine);
            for(int i=1;i<8;i++)
            {
                float offset=i*(InsetSize/8);
                float length=i==4?7:3;
                Bar(x+offset,y+InsetSize-length,1,length,Paper);
                Bar(x,y+offset,length,1,Paper);
                Bar(x+InsetSize-length,y+offset,length,1,Paper);
            }
            Bar(center.x-12,y-12,24,19,Midnight,3);
            Text("N",center.x-12,y-13,24,20,14,Gold,true);
            void Pin(Vector2 p,Color color,float radius)
            {
                Vector2 point=At(p);
                if(Abs(point.x-center.x)>half || Abs(point.y-center.y)>half)return;
                Bar(point.x-radius-1,point.y-radius-1,2*radius+2,2*radius+2,Midnight,radius+1);
                Bar(point.x-radius,point.y-radius,2*radius,2*radius,color,radius);
            }
            if(!offshore)Pin(StoryPin(),State.stage==1?Saltspray:Gold,4);
            if(Tides.Docked && !Me.boat)Pin(State.tide.boat,Paper,3);
            if(State.markOwner>=0 && State.marker.y<100)Pin(State.marker.Flat(),Gold,4);
            for(int i=0;i<2;i++)
            {
                var plan=State.keep.Plan(i);
                for(int j=0;j<3;j++)if(plan.Has(j))Pin(plan.At(j),ChartInk(i),2.5f);
            }
            if(mate.active && !HideIdentity)Pin(ChartActor(1-Local),Green,4);
            Vector2 pivot=At(origin);
            Matrix4x4 old=GUI.matrix;
            GUI.matrix=old*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,Eye.transform.eulerAngles.y),Vector3.one);
            TideIcon(14,0,0,24,Midnight);
            TideIcon(14,0,0,16,Paper);
            GUI.matrix=old;
        }
    }
}
