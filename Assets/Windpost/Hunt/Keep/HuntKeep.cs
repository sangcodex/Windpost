using System;
using System.Collections.Generic;
using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    [Serializable]
    public sealed class KeepState
    {
        public float lift,drain,crank,forged,entrance;
        public int strikes;
        public int yard;
        public Survey master,partner;
        public KitchenRun supper;
        public Underflow under;
        public RoomPlan chamber;
        public TowerWatch watch;
        public bool lampOff,readLog,nightBox;
        public Survey Plan(int seat)=>seat==0?master:partner;
        public bool Valid()=>lift>=0 && lift<=1 && drain>=0 && drain<=1 &&
            crank>=0 && crank<1e8f && strikes>=0 && strikes<HuntState.MaxStock && master.Valid && partner.Valid &&
            supper.Valid(lift) && under.Valid && chamber.Valid() && forged>=0 && forged<1e9f &&
            entrance>=0 && entrance<=1 && (uint)yard<=2 && watch.Valid;
    }

    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public sealed partial class HuntKeep : IDisposable
    {
        readonly HuntGame g;
        readonly Transform root,inside;
        const float LiftSeconds=6,DrainSeconds=4;
        static readonly Vector3 Doorstep=V(0,1.2f,3.7f);
        static readonly Vector3 Origin=V(0,420,0);
        enum Station { None,Entrance,Leave,Chart,Supper,Lift,Meng,Forge,Bed,Winch,Book,Gate,Archive,
            Cook,Pantry,Cart,Armoury,Pump,Selector,Shop,Latch,Relic,KeyBench,Salvage,
            Writing,Tea,Books,Settle,Wardrobe,Chest,Globe,Mirror,MengDesk,Chair,StudySeat,Glass,Peal,Tender }
        readonly struct Spot
        {
            public readonly Station action;
            public readonly Vector3 p;
            public readonly string prompt;
            public readonly float reach;
            public readonly int index;
            public Spot(Station action,Vector3 p,string key,float reach,int index=0)
            {
                this.action=action;
                this.p=p;
                prompt="keep."+key;
                this.reach=reach;
                this.index=index;
            }
        }
        static readonly Spot[] Spots={
            new Spot(Station.Entrance,Doorstep,"enter",2.31f),
            new Spot(Station.Leave,Origin+V(0,0,8.46f),"leave",1.81f),
            new Spot(Station.Chart,Origin,"chart",2.48f),
            new Spot(Station.Supper,Origin+V(-8.52f,0,2.32f),"supper",2.14f),
            new Spot(Station.Lift,Origin+V(-9.53f,0,7.14f),"lift",2.14f),
            new Spot(Station.Cook,Origin+V(-8.31f,0,-.59f),"cook",1.73f),
            new Spot(Station.Pantry,Origin+V(-5.91f,0,-1.29f),"pantry",1.47f),
            new Spot(Station.Cart,Origin+V(-9.24f,-4,4.89f),"cart",2.11f),
            new Spot(Station.Meng,Origin+V(-6.11f,0,6.77f),"meng",1.97f),
            new Spot(Station.Forge,Origin+V(8,0,4.89f),"forge",1.89f),
            new Spot(Station.Archive,Origin+V(-6.39f,4,0),"archive",2.35f),
            new Spot(Station.Winch,Origin+V(0,-4,-6.91f),"winch",2.21f),
            new Spot(Station.Book,Origin+V(0,-4,6.14f),"book",1.98f),
            new Spot(Station.Gate,Origin+V(0,-4,-3.23f),"gate",1.38f),
            new Spot(Station.Pump,Origin+V(-2.878f,-4,-7.047f),"pump",1.972f),
            new Spot(Station.Selector,Origin+V(2.91f,-4,-7.047f),"choose",1.972f)
        };
        readonly List<Spot> stations=new List<Spot>(Spots);

        public HuntKeep(HuntGame game)
        {
            g=game;
            root=Art.Node("Tidemark",game.Root);
            inside=Art.Node("Keep • continuous interior",root);
            inside.position=Origin;
            Fortress();
            Hall();
            Rooms();
            Cistern();
            warmth=air.Finish(inside);air=null;
        }

        Spot Near(Hunter h)
        {
            if(h.boat || h.hp<=0)return default;
            if(InRoom(h))return RoomNear(h);
            float best=float.PositiveInfinity;
            Spot nearest=default;
            foreach(var spot in stations)
            {
                if(spot.action==Station.Gate && g.State.keep.under.opening>=1)continue;
                var delta=h.pos-spot.p;
                float range=delta.sqrMagnitude;
                if(Abs(delta.y)>.87f || range>=spot.reach*spot.reach || range>=best)continue;
                if(spot.action==Station.Shop && !AtCounter(h.pos,spot.index))continue;
                best=range;
                nearest=spot;
            }
            return nearest;
        }

        internal GearPlace PlaceFor(Hunter hero)=>Near(hero).action switch {
            Station.Forge=>GearPlace.Smith, Station.Supper or Station.Cook=>GearPlace.Kitchen,
            Station.Pantry or Station.Chest=>GearPlace.Store, Station.Wardrobe=>GearPlace.Wardrobe,
            _=>GearPlace.Road
        };

        public bool Use(int i)
        {
            if(!g.Host)return false;
            HuntState s=g.State;
            Hunter h=s.players[i];
            var here=Near(h);
            switch(here.action)
            {
                case Station.Entrance:
                    if(s.stage<3){g.Notify(i,"keep.pass");break;}
                    h.yaw=180;
                    h.Act(Chore.Reach);
                    g.Warp(i,Origin+V(.78f*i,.074f,5.98f));
                    g.Story(4);
                    g.Sound("wood",.76f);
                    break;
                case Station.Leave:
                    h.yaw=0;
                    h.Act(Chore.Reach);
                    g.Warp(i,Doorstep+V(.78f*i,.07f,1.87f));
                    g.Sound("wood");
                    break;
                case Station.Chart:
                    h.Act(Chore.Letter);
                    s.marker=g.Tides.Sealed?g.Tides.PoolMarker.Up(g.Tides.PoolLevel):V(8,.31f,25);
                    s.markOwner=i;
                    g.Notify(i,g.Tides.Sealed?"keep.moored":"keep.west");
                    g.Sound("paper");
                    break;
                case Station.Supper:
                    h.Act(Chore.Bowl);
                    if(s.stage==4)
                    {
                        s.keep.supper.Call(s.time);
                        g.Story(5);
                    }
                    else g.Notify(i,"keep.bowl");
                    g.Sound("drop");
                    break;
                case Station.Cook:
                    h.Act(Chore.Bowl);
                    g.Notify(i,s.keep.supper.rounds>0?"keep.cookAfter":"keep.recipe");
                    break;
                case Station.Pantry:
                    h.Act(Chore.Reach);
                    g.Notify(i,"keep.stock");
                    break;
                case Station.Cart:
                    TakeParcel(i);
                    break;
                case Station.Archive:
                    h.Act(Chore.Letter);
                    g.Notify(i,s.stage>=10?"keep.archiveAfter":"keep.archiveBefore");
                    g.Sound("paper");
                    break;
                case Station.Lift:
                    SendParcel(i);
                    break;
                case Station.Meng:
                    if(s.stage==6)g.Story(7);
                    else g.Notify(i,s.stage<6?"keep.nudge":"keep.lesson");
                    break;
                case Station.Forge:
                    g.Notify(i,"gear.open");
                    break;
                case Station.Armoury:
                    TryBlade(i,here.index);
                    break;
                case Station.Winch:Winch(i);break;
                case Station.Pump:Pump(i);break;
                case Station.Glass:TakeWatch(i,Resting.Scope);break;
                case Station.Peal:TakeWatch(i,Resting.Pealing);break;
                case Station.Tender:
                    h.Act(Chore.Reach);
                    g.Notify(i,s.keep.under.unlatched>0?"spire.memory":s.keep.watch.peals>0?"spire.echo":"spire.dawn");
                    break;
                case Station.Selector:SelectGate(i);break;
                case Station.Shop:Visit(i,here.index);break;
                case Station.Latch:KnockDoor(i);break;
                case Station.Relic:LiftLantern(i);break;
                case Station.KeyBench:MakeKey(i);break;
                case Station.Salvage:RecoverChest(i);break;
                case Station.Gate:
                    g.Notify(i,s.stage<9?"keep.turn":s.keep.under.inlet?"lock.valve":"keep.wait");
                    break;
                case Station.Book:
                    h.Act(Chore.Letter);
                    if(s.keep.drain<1)g.Notify(i,"keep.wait");
                    else
                    {
                        if(s.stage==9)s.keep.under.book=s.time;
                        g.Story(10);
                        g.Sound("paper");
                        g.Notify(i,"keep.memory");
                    }
                    break;
                default:return UseSeatOrRoom(i,here);
            }
            return true;
        }

        public void Step(float dt)
        {
            if(!g.Host)return;
            var state=g.State.keep;
            SwingLeaves(state,dt);
            if(g.State.stage>=6)AdvanceLift(state,dt);
            if(g.State.stage>=5)ServeBoard(ref state.supper,g.State.time);
            state.under.Advance(g.State,dt,DrainSeconds,g.Tides.Ocean);
            RaiseGrille(state.under.opening);
            OpenCell(dt);
        }

        public void Render(float dt)
        {
            SyncChamber();
            Hunter me=g.State.players[g.Local];
            var near=Near(me);
            if(near.action!=Station.None)
                g.Prompt=g.T(near.action switch {
                    Station.Winch when g.State.stage>=9=>"keep.remote",
                    Station.Pump when g.State.keep.under.inlet=>"keep.empty",
                    Station.Latch=>LatchPrompt(me),
                    Station.Relic when (g.State.keep.under.finds&8)!=0=>"keep.scrap",
                    Station.KeyBench when g.State.keep.under.keyCut>0=>"keep.cast",
                    Station.Salvage when g.State.keep.under.salvaged>0=>"keep.linen",
                    Station.Lift when g.State.stage>=6=>LiftPrompt(me),
                    Station.Cart when g.State.keep.supper.waiting>0=>"keep.collect",
                    Station.Writing when g.State.keep.lampOff=>"room.light",
                    Station.Mirror when g.State.keep.nightBox=>"room.fold",
                    _=>near.prompt
                });
            if(g.State.stage>=9 && near.action is Station.Winch or Station.Selector)
                g.Prompt+="   ·   "+GatePrompt();
            if(InRoom(me))g.Prompt+=(near.action==Station.None?"":"    ")+g.T("room.build");
            if(ByWell(me))g.Prompt+="    "+g.T("lock.capture");
            if(g.Running && AtWindow(me,out _,out _))
                g.Prompt=near.action==Station.None?g.T("keep.lean"):g.Prompt+"    "+g.T("keep.leanPlus");
            else if(g.Running && Detail(me,out _,out _,out _,out _))
                g.Prompt=near.action==Station.None?g.T(OnLookout(me)?"keep.gallery":"keep.inspect"):g.Prompt+"    "+g.T("keep.close");
            float t=g.State.time;
            bool within=me.pos.y>100;
            CarryLight(t);
            ShowChimes(t,me,within);
            ShowWatch(t,dt,within);
            SoundKnocks(t);
            if(!g.Host)RaiseGrille(g.State.keep.under.opening);
            OrientLeaves(g.State.keep.entrance);
            if(within)LightSteps(me,t);
            if(!within && (g.State.keep.entrance<=0 || !CanSeeHall(me.pos)))return;
            Waterworks(t,dt);
            Prison(t);
            Supper(t,dt);
            Blacksmith(t,dt);
            LampRoom(dt,t);
            hearth.intensity=4.46f+.29f*Sin(11*t)+.39f*Cos(7*t);
            PointNeedle(t);
        }

        public void Draw()
        {
            var local=g.State.players[g.Local].pos;
            if(local.y<100)return;
            int stage=g.State.stage;
            Vector3 p=local-Origin;
            void Mark(Vector3 point,string text,float ratio=-1)
            {
                g.Label(Origin+point,g.T("keep."+text),new Color(1,.86f,.53f),ratio);
            }
            if(p.y>4.41f || Winding.Track(local,out _))
            {
                if(p.y>11.41f && p.x< -2.702f && !Winding.Track(local,out _))
                {
                    Mark(Drive+V(0,1.912f,0),"tower");
                    Mark(Spyglass+V(0,1.967f,0),"lookout");
                }
                return;
            }
            if(p.y>3.27f)
            {
                if(p.x< -1.68f && p.z<4.01f)Mark(Entry-Origin+V(-.133f,1.675f,0),"spire");
                if(!g.State.players[g.Local].AtRest)Mark(g.State.keep.chamber.Get(0).Center.Up(5.32f),"rest");
                Mark(V(-6.18f,5.62f,0),"records");
                return;
            }
            if(p.y< -3.27f)
            {
                if(p.x< -3.2f && g.State.keep.supper.waiting>0)
                    Mark(p.z< -2.86f?V(-7.525f,-1.81f,-3.57f):V(-9.24f,-2.51f,4.93f),"cellar");
                if(stage<=8)Mark(V(0,-1.3f,-6.97f),"valve");
                else if(p.z<8.99f && g.State.keep.under.inlet)Mark(V(-2.84f,-1.167f,-7.32f),"redrain");
                else if(g.State.keep.drain<1 && p.z<8.99f)Mark(V(0,-1.5f,-2.87f),"lower",g.State.keep.drain);
                else if(stage==9 && p.z<9.011f)Mark(V(-.773f,-2.442f,6.19f),"line");
                if(p.z>8.65f && stage>=10)
                    for(int j=0;j<3;j++)
                        if((g.State.keep.under.finds&(1<<j))==0)
                            Mark(homes[j].localPosition+V(0,2.764f,-1.601f),"shop."+j);
                return;
            }
            if(Abs(p.y)>.96f)return;
            if(stage==4)Mark(V(-8.846f,1.65f,2.13f),"meal");
            else if(stage==5)Mark(V(-9.53f,2.09f,7.12f),"shaft");
            else if(stage==6)Mark(V(-6.11f,2.09f,6.81f),"teacher");
            else if(stage==7 || stage>=10)Mark(V(0,2.26f,8.45f),"port");
            if(stage>=8 || p.x< -2.1f)Mark(V(-4,1.37f,3.95f),"below");
            if(p.x>1.25f || p.z>4.6f)
            {
                Mark(V(4,1.37f,3.95f),"above");
                Mark(V(8,1.85f,4.39f),"iron");
            }
        }

        public void Dispose()
        {
            ReleaseGlass();
            UnityEngine.Object.Destroy(tailwater);
            UnityEngine.Object.Destroy(warmth);
            UnityEngine.Object.Destroy(stained);
            Art.Remove(root);
        }
    }
}
