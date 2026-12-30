using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        bool CloseTo(Wharf part,Hunter h,float distance)
        {
            if(part==null || part.Distance(h.pos.Flat())>distance ||
                Abs(WharfArt.Top(Terrain,part)-h.pos.y)>(h.boat?2.21f:1.15f))return false;
            return !Physics.Linecast(h.pos+Vector3.up*1.06f,part.at.Up(WharfArt.Top(Terrain,part)+1.31f),
                out var hit,ShoreMask,QueryTriggerInteraction.Ignore) ||
                hit.collider.GetComponentInParent<PlotAnchor>()?.Art.source.id==part.id;
        }

        Wharf TradingPier(Hunter h)
        {
            if(!h.active || h.pos.y>=20 || h.hp<=0 || h.AtRest || h.swimming || h.scrambling || h.pole.Active ||
                h.boat && !State.belayed)return null;
            var near=Nearest(h.pos.Flat(),h.boat?3.3f:1.54f,Works.Pier);
            if(CloseTo(near,h,h.boat?3.3f:1.54f))return near;
            if(h.boat)return null;
            var part=Home(h);
            if(part==null || part.type!=Works.HarborBell && part.type!=Works.Beacon && part.type!=Works.FishBooth)return null;
            if(Trade.Present && part.type!=Works.FishBooth)return null;
            if(Trade.Present && ById(Trade.dock) is Wharf dock && dock.Distance(h.pos.Flat())<16)return dock;
            return Nearest(part.at,16,Works.Pier);
        }

        internal void Offer(ref HuntInput input)
        {
            input.trade=true;
            input.bill=Trade.manifest;
            input.kind=(int)Rider(game.Local).basket.Best;
        }

        int Price(Hunter h)=>h.basket.Price+1+(Trade.lit?2:0);
        bool OrderAllowed(int i,HuntInput input,Wharf dock)
        {
            var h=Rider(i);
            string why=input.bill!=Trade.manifest || input.kind!=(int)h.basket.Best?"trade.expired":
                Trade.dock!=dock.id || Trade.phase!=Visit.Market || Trade.remaining<=0?"trade.wait":
                h.fish<=0?"trade.empty":
                game.State.wood>HuntState.MaxStock-Price(h) ||
                Trade.remaining==1 && h.ore>=HuntState.MaxStock || Trade.receipts>=HuntState.MaxStock?"gear.full":null;
            if(why==null)return true;
            game.Notify(i,why);
            return false;
        }

        void Sell(int i,HuntInput input,Wharf dock)
        {
            if(!OrderAllowed(i,input,dock))return;
            var h=Rider(i);
            int value=Price(h);
            var lot=h.basket.Take(ref h.fish,true);
            game.State.wood+=value;
            Trade.remaining--;
            Trade.receipts++;
            Trade.Stamp();
            if(Trade.remaining==0)h.ore++;
            bool reward=lot==CatchKind.Seventh && !h.gear.Own(Brooch.Fin);
            if(reward)
            {
                h.gear.hardware|=1<<(int)Brooch.Fin;
                h.gear.revision=h.gear.revision<int.MaxValue-2?h.gear.revision+1:0;
            }
            if(!h.boat)h.Act(Chore.Gather);
            game.Notify(i,reward?Trade.remaining==0?"trade.fullBonus":"trade.reward":
                Trade.remaining==0?"trade.finished":"trade.sold");
            game.Sound("chime",.92f);
            if(Trade.remaining==0)Trade.stay=Min(Trade.stay,4.6f);
        }

        internal bool CallFreight(int i,Wharf dock)
        {
            if(!game.Host || Trade.Present || Trade.cooldown>0 || dock==null)return false;
            if(IsStorm || Swamped(dock)){game.Notify(i,IsStorm?"storm.trade":"storm.pooled");return false;}
            Trade.cooldown=1.32f;
            if(!PlotFreight(dock,out var course))
            {
                game.Notify(i,"trade.blocked");return false;
            }
            Trade.track=course;
            Trade.Stamp();
            Trade.cooldown=Trade.stall=0;
            Trade.waypoint=course.Length-2;
            Trade.at=course[^1];
            Trade.heading=Course(course[^2]-Trade.at);
            Trade.speed=3.68f;
            Trade.dock=dock.id;
            Trade.phase=Visit.Coming;
            Trade.stay=0;
            Trade.remaining=3;
            Trade.lit=NearBeacon(dock.at);
            undo=null;
            game.Sound("bell",.86f);
            game.Notify(i,Trade.lit?"trade.comingLit":"trade.coming");
            return true;
        }

        internal bool SoundBell(int i,Vector3 source)
        {
            if(IsStorm)
            {
                if(!RingAlarm(i,true))game.Notify(i,StormSignaled?"storm.sent":
                    State.storm.WarningOnly?"storm.far":"storm.late");
                return true;
            }
            if(Trade.Present || Trade.cooldown>0 || source.y>32)return false;
            var berth=Nearest(source.Flat(),9,Works.Pier);
            if(berth==null)return false;
            CallFreight(i,berth);
            return true;
        }

        void Market(int i,HuntInput input)
        {
            if(!input.trade || !game.Host)return;
            if(Rough || IsStorm && !Trade.Present){game.Notify(i,"storm.trade");return;}
            var h=Rider(i);
            var dock=TradingPier(h);
            if(dock==null || game.State.fight.duel[i].cut!=Cut.Idle)
            {game.Notify(i,"trade.berth");return;}
            if(Swamped(dock)){game.Notify(i,"storm.pooled");return;}
            if(input.bill!=Trade.manifest){game.Notify(i,"trade.expired");return;}
            if(!Trade.Present)
            {
                if(Trade.cooldown>0){game.Notify(i,"trade.wait");return;}
                CallFreight(i,dock);
            }
            else Sell(i,input,dock);
        }

        internal string MarketHint()
        {
            var h=Rider(game.Local);
            Wharf dock=TradingPier(h);
            if(dock==null)return null;
            if(Rough || IsStorm && !Trade.Present)return game.T(State.storm.WarningOnly && !StormSignaled?
                "storm.call":"storm.trade");
            if(Swamped(dock))return game.T("storm.pooled");
            if(!Trade.Present)return Trade.cooldown>0?game.T("trade.resupply",CeilToInt(Trade.cooldown)):game.T("trade.call");
            if(Trade.stall>.37f)return game.T("trade.obstacle");
            if(Trade.phase==Visit.Coming)return game.T("trade.approach",RoundToInt((Trade.at-Trade.track[0]).magnitude));
            if(Trade.phase==Visit.Leaving || Trade.remaining==0)return game.T("trade.sailing");
            if(Trade.dock!=dock.id)return game.T("trade.another");
            if(h.fish<1)return game.T("trade.arrived",CeilToInt(Trade.stay));
            return game.T(Trade.remaining==1?"trade.last":"trade.offer",
                game.T(FishNames[(int)h.basket.Best]),Price(h),Trade.remaining,CeilToInt(Trade.stay));
        }
    }
}
