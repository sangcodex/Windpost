using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides : IDisposable
    {
        readonly HuntGame game;
        TideState State=>game.State.tide;
        Field Terrain=>game.World.field;
        readonly TideGrid grid;
        readonly TideSurface sea;
        readonly Transform root;
        readonly Dictionary<int,WharfArt> pieces=new Dictionary<int,WharfArt>();
        readonly List<int> obsolete=new List<int>();
        string uploaded;
        int built=-1;
        float elapsed;
        const float Reach=29;
        public bool Building {get; private set;}
        public float Ocean=>grid.Sea;
        public bool Sealed=>grid.Area>0;
        public bool Managed=>grid.LockArea>0;
        public float PoolLevel=>Sealed?grid.level[grid.Largest]:Ocean;
        public int PoolArea=>grid.Area;
        public Vector2 PoolMarker=>Sealed?TideGrid.At(grid.Largest):default;
        public Vector2 Current(Vector2 p)=>Roadstead.Mainland(p)?grid.Current(p):default;
        public bool Docked=>State.dock>0;
        public Vector2 Boat=>State.boat;
        public bool GateOpen
        {
            get
            {
                var linked=State.winch>0?ById(State.winch):null;
                if(linked!=null && linked.Sluice)return linked.open;
                foreach(var w in State.works)if(w.Sluice && w.open)return true;
                return false;
            }
        }
        public float Level(Vector2 p)=>Roadstead.Mainland(p)?grid.Level(p):Ocean;
        internal float WaterDepth(Vector2 p)=>Roadstead.Mainland(p)?grid.Depth(p):Ocean-Terrain.Ground(p);
        bool Mooring(float distance)=>Nearest(Boat,distance,Works.Pier)!=null || Roadstead.Dockside(Boat,out _,out _);

        public HuntTides(HuntGame game)
        {
            this.game=game;
            root=Art.Node("Tidal works",game.Root);
            grid=new TideGrid(Terrain.Ground,State);
            if(game.Host)State.levels=grid.Pack();
            sea=new TideSurface(root,game.World);
            lines=new TideGlint(root,game.Eye.transform);
            CreateSkiff();
            PrepareFerry();
            if(game.Host)ReconcileBoat();
            Refresh();
        }

        public void Step(float dt,HuntInput[] inputs)
        {
            if(!game.Host)return;
            var players=game.State.players;
            for(int i=0;i<players.Length;i++)
            {
                if(!players[i].active || players[i].hp<=0)continue;
                var c=inputs[i].works;
                if(c.command!=0)Execute(i,c);
            }
            bool crossed=AdvanceHardware(dt) && grid.SetOpenings(State);
            elapsed+=dt;
            if(elapsed>=TideGrid.Step)
            {
                while(elapsed>=TideGrid.Step)
                {
                    elapsed-=TideGrid.Step;
                    grid.Advance(State);
                    AfterStormStep(inputs);
                }
                State.levels=grid.Pack();
            }
            else if(crossed)grid.Detect();
            Sail(dt,inputs);
            VisitPort(dt,inputs);
            Angling(dt,inputs);
            GrowSchools(dt);
            Refresh(crossed);
        }

        void Refresh(bool crossed=false)
        {
            bool structure=built!=State.revision,gateMoved=false;
            if(structure)
            {
                obsolete.Clear();
                foreach(var p in pieces)
                {
                    var w=ById(p.Key);
                    if(!p.Value.source.SameModel(w))obsolete.Add(p.Key);
                }
                foreach(int id in obsolete){pieces[id].Dispose();pieces.Remove(id);}
                foreach(var w in State.works)
                    if(!pieces.ContainsKey(w.id))pieces.Add(w.id,new WharfArt(root,Terrain,w));
                built=State.revision;
                Physics.SyncTransforms();
            }
            foreach(var w in State.works)
            {
                if(w.Hinged)
                {
                    var art=pieces[w.id];
                    gateMoved|=w.Sluice && art.opening!=w.aperture;
                    art.Animate(w.aperture,w.reverse);
                }
                else if(w.Lively && (game.Eye.transform.position-w.at.Up(w.Elevation)).sqrMagnitude<1024)
                    pieces[w.id].Live(w,game.State.time,game.World.town.hour);
            }
            CarryArrows();
            bool shelf=(grid.Ceiling>TideGrid.High)!=(State.storm.serial>0);
            bool decoded=uploaded!=State.levels || structure || shelf;
            if(!game.Host && !string.IsNullOrEmpty(State.levels) && (gateMoved || decoded))
            {
                if(decoded)grid.Read(State);
                if(structure || shelf)grid.Rebuild(State);
                else
                {
                    if(gateMoved)crossed=grid.SetOpenings(State);
                    if(decoded || crossed)grid.Detect();
                }
            }
            if(decoded || crossed)
            {
                uploaded=State.levels;
                grid.WindFoam=Rough?Fetch*((StormPower-StormWatch.Chop)*.54f):default;
                sea.Upload(grid);
            }
        }

        internal void ApplyRemote()
        {
            if(!game.Host)Refresh();
        }

        public void Render(float dt)
        {
            SoundAlarm();
            ShowBoat(dt);
            ShowFerry();
            ShowFreight(dt);
            LayerVisibility();
            if(!Building || Naming || !sampled)ClearPreview(Building);
            if(Naming)game.Prompt="";
            else if(Building){if(sampled)Preview();}
            else if(string.IsNullOrEmpty(game.Prompt))game.Prompt=ActionTip(game.Local);
            Poles();
            JetEffects(dt);
            Whitewater();
            if(Building && !Naming)SurveyLines();
            lines.Render(dt);
        }

        internal Wharf ById(int id)
        {
            foreach(var w in State.works)if(w.id==id)return w;
            return null;
        }

        Wharf Nearest(Vector2 at,float range,Works? type=null)
        {
            Wharf best=null;
            foreach(var w in State.works)
            {
                if(type.HasValue && type!=w.type && !(type==Works.Pier && w.Marina || type==Works.Gate && w.Sluice))continue;
                float d=w.Distance(at);
                if(d>=range)continue;
                best=w;range=d;
            }
            return best;
        }

        public bool OpenGate(int seat)
        {
            if(!game.Host)return false;
            var w=grid.Winch(State,game.State.players[seat].pos.Flat(),false);
            if(w==null || w.Setting!=3 && !Switch(seat,w,3))return false;
            State.winch=w.id;
            State.Changed();
            return true;
        }

        public bool RemoteGate(int i)
        {
            if(!game.Host)return false;
            var w=grid.Winch(State,game.State.players[i].pos.Flat(),true);
            if(w==null || !Switch(i,w))return false;
            State.winch=w.id;
            return true;
        }

        public void Dispose()
        {
            EndName();
            lines.Dispose();
            sea.Dispose();
            Art.Remove(root);
        }
    }
}
