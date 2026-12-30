using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Each traveller owns three coloured pins and one survey. A chart never reserves land.
    [Serializable]
    public struct Survey
    {
        public int marks,revision;
        public Vector2 search,port,risk,corner,opposite;
        public bool Has(int id)=>(marks&(1<<id))!=0;
        public Vector2 At(int id)=>id switch
        {
            0=>search,1=>port,2=>risk,_=>(corner+opposite)*.5f
        };
        public static Vector2 Snap(Vector2 p)=>new(Clamp(Round(p.x),-40,40),Clamp(Round(p.y),-40,40));
        public static Vector2 Where(Vector2 p)
        {
            const float limit=Roadstead.Limit-1;
            return new(Clamp(Round(p.x),-limit,limit),Clamp(Round(p.y),-limit,limit));
        }
        static bool AtSea(Vector2 p)=>Roadstead.InBounds(p,1);
        public static bool OnSheet(Vector2 p)=>Abs(p.x)<=40 && Abs(p.y)<=40;
        public static bool HasArea(Vector2 a,Vector2 b)=>Abs(b.x-a.x)>=2 && Abs(b.y-a.y)>=2;
        public bool Valid=>revision>=0 && (uint)marks<16 && AtSea(search) && AtSea(port) && AtSea(risk) &&
            OnSheet(corner) && OnSheet(opposite) && (!Has(3) || HasArea(corner,opposite));
        public void Apply(in ChartStroke pen)
        {
            if(pen.erase)marks&=~(1<<pen.id);
            else
            {
                marks|=1<<pen.id;
                var p=pen.id==3?Snap(pen.p):Where(pen.p);
                switch(pen.id)
                {
                    case 0:search=p;break;
                    case 1:port=p;break;
                    case 2:risk=p;break;
                    case 3:corner=p;opposite=Snap(pen.q);break;
                }
            }
            revision=revision==int.MaxValue?1:revision+1;
        }
    }

    [Serializable]
    public struct ChartStroke
    {
        public Vector2 p,q;
        public int id,revision;
        public bool set,erase;
        public bool Safe=>(uint)id<4 && revision>=0 && (id==3?Survey.OnSheet(p) && Survey.OnSheet(q):
            Roadstead.InBounds(p,1) && Roadstead.InBounds(q,1));
    }

    public sealed partial class HuntTides
    {
        Vector3 SurveyPoint(Vector2 p)=>p.Up(Max(Terrain.Ground(p),Level(p))+.159f);
        internal int Ranges {get;private set;}
        void SurveyLines()
        {
            Ranges=0;
            for(int i=0;i<2;i++)
            {
                var plan=game.State.keep.Plan(i);
                if(!plan.Has(3))continue;
                Ranges++;
                var ink=i==0?new Color(1,.674f,.212f):new Color(.13f,.868f,.784f);
                Vector2 p=plan.corner,q=plan.opposite,r=new Vector2(p.x,q.y),s=new Vector2(q.x,p.y);
                void Edge(Vector2 a,Vector2 b)
                {
                    int n=CeilToInt((b-a).magnitude/.814f);
                    var post=SurveyPoint(a);
                    lines.Line(post,post+Vector3.up*.81f,.065f,ink);
                    lines.Glow(post+Vector3.up*.83f,.162f,ink,.72f);
                    for(int j=0;j<n;j++)
                    {
                        var start=SurveyPoint(Vector2.Lerp(a,b,(float)j/n));
                        var end=SurveyPoint(Vector2.Lerp(a,b,(j+.81f)/n));
                        lines.Line(start,end,.055f,ink,.86f);
                    }
                }
                Edge(p,r);Edge(r,q);Edge(q,s);Edge(s,p);
            }
        }
    }

    sealed partial class HuntKeep
    {
        internal bool AtChart(Hunter h)=>Near(h).action==Station.Chart;

        public void RegisterPlan(int i,in ChartStroke pen)
        {
            if(!g.Host || !pen.set || !pen.Safe)return;
            var s=g.State;
            var h=s.players[i];
            if(s.stage<3 || !h.active || h.hp<=0 || h.AtRest)return;
            if(pen.id==3 && !AtChart(h)){g.Notify(i,"chart.desk");return;}
            ref var plan=ref (i==0?ref s.keep.master:ref s.keep.partner);
            if(plan.revision!=pen.revision){g.Notify(i,"chart.stale");return;}
            if(pen.id==3 && !pen.erase && !Survey.HasArea(Survey.Snap(pen.p),Survey.Snap(pen.q)))
            {g.Notify(i,"chart.small");return;}
            if(pen.erase && !plan.Has(pen.id)){g.Notify(i,"chart.none");return;}
            if(pen.erase && s.markOwner==i && (plan.At(pen.id)-s.marker.Flat()).sqrMagnitude<.01f)s.markOwner=-1;
            plan.Apply(pen);
            if(!pen.erase)
            {
                var p=plan.At(pen.id);
                s.marker=p.Up(Max(g.World.field.Ground(p),g.Tides.Level(p)));
                s.markOwner=i;
            }
            if(AtChart(h)){h.Act(Chore.Letter);h.yaw=Atan2(-h.pos.x,-h.pos.z)*Rad2Deg;}
            g.Notify(i,pen.erase?"chart.gone":pen.id==3?"chart.accept":"chart.pinned");
            g.Sound("paper",.97f,.58f);
        }
    }
}
