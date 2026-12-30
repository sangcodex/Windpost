using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        void TieUp()
        {
            Trade.speed=0;
            Trade.stay=Trade.lit?108:79;
            Trade.phase=Visit.Market;
            Trade.visits=Min(HuntState.MaxStock,Trade.visits+1);
            Trade.Stamp();
            game.Sound("bell",.71f);
            for(int i=0;i<2;i++)if(Rider(i).active)game.Notify(i,"trade.unload");
        }

        void GoToSea()
        {
            Trade.speed=0;
            Trade.dock=Trade.remaining=Trade.waypoint=0;
            Trade.phase=Visit.Away;
            Trade.track=Array.Empty<Vector2>();
            Trade.cooldown=Trade.lit?26:46;
            Trade.Stamp();
        }

        void VisitPort(float dt,HuntInput[] crew)
        {
            Trade.cooldown=Max(0,Trade.cooldown-dt);
            for(int i=0;i<2;i++)Market(i,crew[i]);
            if(!Trade.Present)return;
            if(Rough){Trade.speed=0;return;}
            if(Trade.phase==Visit.Market)
            {
                Trade.stay=Max(0,Trade.stay-dt);
                if(Trade.stay<=0)
                {
                    Trade.phase=Visit.Leaving;
                    Trade.waypoint=1;
                    Trade.Stamp();
                }
                return;
            }
            bool inbound=Trade.phase==Visit.Coming;
            bool back=!inbound && Trade.waypoint==1;
            Vector2 target=Trade.track[Trade.waypoint];
            Vector2 delta=target-Trade.at;
            float gap=delta.magnitude;
            float bearing=Course(back?-delta:delta);
            float heading=Repeat(MoveTowardsAngle(Trade.heading,bearing,dt*68),360);
            float power=back?1.87f:Trade.waypoint==0?2.25f:3.68f;
            power=Min(power,Sqrt(Max(.081f,gap*3.8f)));
            if(Abs(DeltaAngle(bearing,heading))>1)power=0;
            float knots=MoveTowards(Trade.speed,power,2.34f*dt);
            if(power==0)knots=0;
            var next=Vector2.MoveTowards(Trade.at,target,dt*knots);
            if(!FreightClear(next,heading) || SwimmerAhead(next,heading))
            {
                Trade.stall=Min(90,Trade.stall+dt);
                Trade.speed=0;
                return;
            }
            Trade.stall=0;
            Trade.speed=knots;
            Trade.heading=heading;
            Trade.at=next;
            if((next-target).sqrMagnitude>.000016f)return;
            Trade.at=target;
            Trade.speed=0;
            if(inbound)
            {
                if(Trade.waypoint==0)TieUp();
                else Trade.waypoint--;
            }
            else if(Trade.waypoint>=Trade.track.Length-1)GoToSea();
            else Trade.waypoint++;
        }

        bool SwimmerAhead(Vector2 next,float heading)
        {
            for(int i=0;i<2;i++)
            {
                var h=Rider(i);
                if(!h.active || h.boat || h.pos.y>2.11f)continue;
                var p=(h.pos.Flat()-next).Turn(-heading);
                if(Abs(p.x)<1.385f && Abs(p.y)<3.33f)return true;
            }
            return false;
        }
    }
}
