using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        public bool IsStorm=>State.storm.Active;
        public float StormPower=>State.storm.Power;
        public float StormPeak=>State.storm.Peak;
        public float StormETA=>State.storm.ETA;
        public bool StormSignaled=>State.storm.bell;
        public int StormRating=>State.storm.grade;
        bool Rough=>StormPower>StormWatch.Chop;
        bool Exposed(Vector2 p)=>Rough && (!Roadstead.Mainland(p) || !grid.Inside(p));
        int ConnectedSea(Vector2 p)=>Roadstead.Mainland(p)?grid.Basin(p):WaterDepth(p)>.005f?1:0;

        // Short projections for the chart. A forecast cannot start a new storm
        // or predict a player intervention. Leave the authoritative clock alone.
        public float ForecastOcean(float seconds)
        {
            if(!(seconds>0) || float.IsInfinity(seconds))return Ocean;
            var watch=State.storm;
            if(watch.Active)watch.tick=Min(StormWatch.End,watch.tick+
                RoundToInt(Min(seconds,StormWatch.End*TideGrid.Step)*StormWatch.Hz));
            return watch.Surface(State.clock+Repeat(seconds,TideGrid.Period));
        }

        public bool ConfigureStormRain(int severity,float seconds=32)
        {
            if(!game.Host || (uint)severity>3 || severity>0 && !(seconds>=8 && seconds<=300))return false;
            ref var watch=ref State.storm;
            int ticks=severity==0?0:CeilToInt(seconds*StormWatch.Hz);
            if(watch.natural==severity && watch.needed==ticks)return true;
            watch.natural=severity;
            watch.needed=ticks;
            watch.rain=0;
            return true;
        }

        public bool SummonStorm(int severity)
        {
            if(!game.Host || !State.storm.Begin(severity))return false;
            if(State.storm.serial==1)grid.Rebuild(State);
            WarnHarbor("storm.warning");
            return true;
        }

        public bool BreakStorm()
        {
            if(!game.Host || !State.storm.Break())return false;
            WarnHarbor(State.storm.Diverted?"storm.cancel":"storm.break");
            return true;
        }

        void WarnHarbor(string key)
        {
            for(int i=0;i<game.State.players.Length;i++)if(Rider(i).active)game.Notify(i,key);
            if(key!="storm.warning")game.Sound("bell",.79f);
        }

        int alarmSerial,alarmStroke;
        void SoundAlarm()
        {
            ref var watch=ref State.storm;
            if(!watch.WarningOnly || watch.tick>=15)return;
            if(alarmSerial!=watch.serial){alarmSerial=watch.serial;alarmStroke=0;}
            int stroke=1+watch.tick/5;
            if(stroke<=alarmStroke)return;
            alarmStroke=stroke;
            game.Sound("bell",stroke==2?1.04f:.77f,.53f);
        }

        void AfterStormStep(HuntInput[] crew)
        {
            ref var watch=ref State.storm;
            if(!watch.Active)
            {
                if(watch.natural==0)return;
                if(watch.rest>0 || game.State.stage<10 || game.World.town.weather!=1)watch.rain=0;
                else if(watch.rain<watch.needed && ++watch.rain==watch.needed)SummonStorm(watch.natural);
                return;
            }
            if(watch.tick==StormWatch.Warning)WarnHarbor("storm.rise");
            if(watch.AtCrest && watch.tick%StormWatch.Hz==0)
            {
                if(Sealed)watch.basins++;
                int grade=HarborGrade();
                if(grade>=2)watch.berths++;
                if(grade>=3)watch.pens++;
                if(watch.tick==StormWatch.Blow)StormDamage(crew);
            }
            if(watch.Settle(game.State))
            {
                bool awarded=watch.timber>0 || watch.fish>0;
                if(awarded)undo=null;
                WarnHarbor(awarded?"storm.reward":watch.grade>1?"storm.full":"storm.end");
            }
        }

        public bool SignalStorm(int seat)=>RingAlarm(seat,false);

        // Wilds.Play consumes a recording before routing the pulse here.
        // The public entry must still have a recording or a reachable bell.
        bool RingAlarm(int i,bool playback)
        {
            if(!game.Host || !State.storm.WarningOnly || StormSignaled ||
                (uint)i>=game.State.players.Length)return false;
            var h=Rider(i);
            if(!h.active || h.hp<=0 || h.pos.y>=20 || h.swimming || h.scrambling || h.AtRest)return false;
            if(!playback && h.cooldown>0)return false;
            var bell=Home(h);
            if(bell?.type!=Works.HarborBell || Nearest(bell.at,9,Works.Pier)==null)
            {
                if(h.voice!=Voice.Bell || h.boat && !State.belayed)return false;
                var near=Nearest(h.pos.Flat(),3,Works.Pier);
                if(!CloseTo(near,h,3))return false;
                if(playback)
                {
                    if(h.effect!=1 || h.cooldown<.64f || (h.runePoint-h.pos).sqrMagnitude>.01f)return false;
                }
                else
                {
                    if(!h.recorded)return false;
                    game.Wilds.Play(i);
                }
            }
            State.storm.bell=true;
            WarnHarbor("storm.signal");
            return true;
        }

        bool Flooded(Wharf w)
        {
            float dry=WharfArt.Top(Terrain,w)-.06f;
            return Level(w.Net)>=dry || grid.Depth(w.at)>.06f && Level(w.at)>=dry;
        }
        bool ProtectedDock(Wharf w)=>Nursery(w) && !Flooded(w);
        bool Swamped(Wharf w)=>State.storm.serial>0 && Flooded(w) &&
            (Rough || Level(w.Net)>TideGrid.High+.01f);
        bool UnsafeDeck(Wharf w)=>Exposed(w.Net) || Swamped(w);
        string DockWarning(Wharf w)=>Swamped(w)?"storm.pooled":"storm.fish";

        internal bool LowBeam()
        {
            if(!Docked)return false;
            var w=Nearest(Boat,2.15f,Works.Gate);
            if(w==null || !w.open)return false;
            return (w.type==Works.Gate?w.Crest+2.07f:w.Lip)<StormPeak+1.84f;
        }

        internal int HarborGrade()
        {
            if(!Sealed)return 0;
            int grade=1;
            foreach(var w in State.works)if(w.Marina && ProtectedDock(w))
            {
                if(w.stocked)return 3;
                grade=2;
            }
            return grade;
        }
    }
}
