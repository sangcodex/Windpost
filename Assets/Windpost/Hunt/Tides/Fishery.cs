using System;
using System.Collections.Generic;
using UnityEngine;

namespace Windpost
{
    public sealed partial class TideState
    {
        [Serializable]
        public struct NetRest
        {
            public Vector2 at;
            public float left;
        }

        // A hauled net follows its pier. If the gear is removed, the local
        // fishing spot still needs to recover. Adjacent legal piers are at
        // least 1.87 m apart and do not block each other.
        const float NetRadius=1.8f;
        public List<NetRest> rested;

        bool ValidNets()
        {
            if(rested==null)return true;
            if(rested.Count>Limit)return false;
            foreach(var r in rested)
                if(!(r.at.sqrMagnitude<4000) || !Field.Inside(r.at) || !(r.left>0 && r.left<=14))return false;
            return true;
        }

        internal void Vacate(Wharf pier)
        {
            if(!pier.Marina || pier.netDelay<=0)return;
            rested??=new List<NetRest>();
            var rest=new NetRest{at=pier.at,left=pier.netDelay};
            for(int i=0;i<rested.Count;i++)
            {
                if(rested[i].at!=pier.at)continue;
                if(rested[i].left<rest.left)rested[i]=rest;
                return;
            }
            if(rested.Count<Limit)rested.Add(rest);
            else fishing=Mathf.Max(fishing,rest.left);
        }

        internal bool Recovering(Wharf dock)
        {
            if(fishing>0 || dock.netDelay>0)return true;
            if(rested!=null)foreach(var rest in rested)
                if((rest.at-dock.at).sqrMagnitude<NetRadius*NetRadius)return true;
            return false;
        }

        internal void Replenish(float dt)
        {
            if(rested==null)return;
            for(int i=rested.Count-1;i>=0;i--)
            {
                var entry=rested[i];
                entry.left-=dt;
                if(entry.left>0)rested[i]=entry;
                else rested.RemoveAt(i);
            }
        }
    }

    public sealed partial class HuntTides
    {
        bool Nursery(Wharf pier)=>grid.Inside(pier.Net) && grid.Depth(pier.Net)>=.35f;

        void Stock(int i,Vector2 at)
        {
            var pier=Nearest(at,.8f,Works.Pier);
            if(pier!=null && UnsafeDeck(pier)){game.Notify(i,DockWarning(pier));return;}
            if(pier==null || !Nursery(pier)){game.Notify(i,"works.pier");return;}
            if(pier.stocked){game.Notify(i,"works.stocked");return;}
            var player=game.State.players[i];
            if(player.fish<1){game.Notify(i,"works.needfish");return;}
            player.EatFish();
            pier.stocked=true;
            pier.growth=0;
            undo=null;
            game.Sound("splash",1.12f);
            game.Notify(i,"works.seed");
        }

        void GrowSchools(float dt)
        {
            State.Replenish(dt);
            foreach(var w in State.works)
            {
                if(w.netDelay>0)w.netDelay=Mathf.Max(0,w.netDelay-dt);
                if(w.stocked && !UnsafeDeck(w))w.Grow(dt,grid.Inside(w.Net),grid.Depth(w.Net));
            }
        }

        bool OnQuay(Hunter h,Wharf w)=>w!=null && !h.boat && !h.swimming && !h.scrambling && h.ground &&
            Mathf.Abs(h.pos.y-WharfArt.Top(Terrain,w))<.69f && w.Distance(h.pos.Flat())<1.4f &&
            !Physics.Linecast(h.pos+Vector3.up*.97f,w.at.Up(WharfArt.Top(Terrain,w)+.85f),
                ShoreMask,QueryTriggerInteraction.Ignore);

        internal void Haul(int i)
        {
            if(!game.Host)return;
            var h=Rider(i);
            var dock=Nearest(h.pos.Flat(),1.4f,Works.Pier);
            if(!OnQuay(h,dock) || game.State.fight.duel[i].cut!=Cut.Idle)
            {game.Notify(i,"rod.quay");return;}
            if(!Collect(i,dock))Gather(i,dock);
        }

        bool Gather(int i,Wharf dock)
        {
            if(!OnQuay(Rider(i),dock))return false;
            if(UnsafeDeck(dock)){game.Notify(i,DockWarning(dock));return true;}
            if(dock.stocked){game.Notify(i,Nursery(dock)?"works.waitgrow":"works.dormant");return true;}
            if(grid.Depth(dock.Net)<.35f){game.Notify(i,"works.shallow");return true;}
            if(State.Recovering(dock)){game.Notify(i,"works.wait");return true;}
            bool local=grid.Inside(dock.Net);
            var h=Rider(i);
            if(h.fish>HuntState.MaxStock-(local?2:1)){game.Notify(i,"gear.full");return true;}
            h.fish+=local?2:1;
            if(State.catches<int.MaxValue)State.catches++;
            dock.netDelay=local?7:14;
            undo=null;
            h.Act(Chore.Gather);
            game.Sound("splash");
            game.Notify(i,local?"works.harvest":"works.catch");
            return true;
        }

        string FisheryLabel(Wharf w)
        {
            if(UnsafeDeck(w))return game.T("storm.rolled");
            if(!Nursery(w))return game.T("works.dormant");
            return w.growth>=1?game.T("works.ready"):game.T("works.growing",Mathf.FloorToInt(100*w.growth));
        }

        bool Collect(int seat,Wharf dock)
        {
            if(dock==null || !dock.stocked || !Nursery(dock) || dock.growth<1 ||
                UnsafeDeck(dock) || !OnQuay(Rider(seat),dock))return false;
            if(game.State.players[seat].fish>HuntState.MaxStock-3){game.Notify(seat,"gear.full");return true;}
            if(!dock.Harvest())return false;
            game.State.players[seat].fish+=3;
            Rider(seat).Act(Chore.Gather);
            if(State.catches<int.MaxValue)State.catches++;
            game.Sound("splash");
            game.Notify(seat,"works.brood");
            undo=null;
            return true;
        }

        void DrawSchools()
        {
            var h=game.State.players[game.Local];
            if(h.boat || Naming)return;
            foreach(var w in State.works)
            {
                if(!w.Marina || !Building && (w.at-h.pos.Flat()).sqrMagnitude>36)continue;
                if(w.stocked)
                    game.Label(w.Net.Up(WharfArt.Top(Terrain,w)+.87f),FisheryLabel(w),w.growth>=1?Chalk:SeaInk,w.growth);
                else if(Building && Nursery(w) && w.Distance(pointer)<1)
                    game.Label(w.Net.Up(WharfArt.Top(Terrain,w)+1.23f),game.T("works.stocktip"),Chalk);
            }
        }
    }
}
