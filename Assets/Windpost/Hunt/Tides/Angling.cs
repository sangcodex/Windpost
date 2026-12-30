using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        static readonly string[] CatchModels={"Shoal/SilverDart","Shoal/Copperspot","Shoal/SeventhLight"};
        static readonly string[] FishNames={"rod.dart","rod.spot","rod.light"};
        const float ThrowTime=.64f,ReelTime=.83f,DisplayTime=1.48f;
        const float LineLength=7.45f;

        internal bool FishingBank
        {
            get
            {
                var h=Rider(game.Local);
                if(!h.ground || h.hp<=0 || h.pos.y>3 || h.swimming || h.boat ||
                   game.State.fight.duel[game.Local].cut!=Cut.Idle)return false;
                Vector2 front=Vector2.up.Turn(game.CameraYaw);
                var p=h.pos.Flat();
                return WaterDepth(p+front*2.49f)>.38f || WaterDepth(p+front*4.35f)>.38f &&
                    (WaterDepth(p+front*1.27f)>.1f || Nearest(p,.54f,Works.Pier)!=null);
            }
        }

        bool FishingSpot(Vector2 p)
        {
            if(!Roadstead.InBounds(p) || Roadstead.Blocked(p,.13f) || WaterDepth(p)<.41f ||
                Level(p)-Terrain.Ground(p)<.35f || Terrain.OnBridge(p) || Nearest(p,.21f)!=null)return false;
            if(UnderShip(p,.25f) || NearFerry(p,.21f))return false;
            if(!Docked)return true;
            var local=(p-Boat).Turn(-State.heading);
            return Abs(local.x)>.92f || Abs(local.y)>2.23f;
        }

        bool ClearCast(Hunter h,Vector2 at)
        {
            var start=h.pos+Vector3.up*1.48f;
            Vector3 cast=at.Up(Level(at)+.096f)-start;
            // Allow for a slack line and the moving tide on both lips of a wall.
            return !Physics.SphereCast(start,.152f,cast.normalized,out _,cast.magnitude,ShoreMask,
                QueryTriggerInteraction.Ignore);
        }

        float CastYaw(Hunter h,float yaw)
        {
            if(!h.boat)return yaw;
            float side=DeltaAngle(State.heading,yaw);
            // The pilot casts clear of the forward passenger.
            float least=State.passenger>=0 && Rider(State.pilot)==h?61:13;
            return Repeat(State.heading+Sign(side)*Clamp(Abs(side),least,84),360);
        }

        bool FindCurrent(Hunter h,float yaw,float pitch,out Vector2 point)
        {
            var dir=Vector2.up.Turn(yaw);
            Vector2 from=h.pos.Flat();
            float aim=Clamp(5.61f+pitch*.074f,2.95f,6.68f);
            for(int j=0;j<22;j++)
            {
                float range=aim+(j%2==0?-1:1)*((j+1)/2)*.38f;
                if(range<2.26f || range>6.98f)continue;
                point=from+dir*range;
                if(FishingSpot(point) && ClearCast(h,point))return true;
            }
            point=default;
            return false;
        }

        CatchKind Species(Vector2 p,int index)
        {
            float depth=WaterDepth(p);
            bool still=grid.Inside(p);
            float hour=game.World.town.hour;
            bool moon=hour>=18 || hour<6;
            if(moon && depth>.86f && (still || NearBeacon(p) || depth>2.1f) && index%3!=0)
                return CatchKind.Seventh;
            if(depth>1.26f && (index%3==2 || still && index%3==0 || game.World.town.weather==1))
                return CatchKind.Copper;
            return CatchKind.Dart;
        }

        bool NearBeacon(Vector2 p)
        {
            foreach(var w in State.works)
                if((w.at-p).sqrMagnitude<=121 && (w.type==Works.Beacon || w.type==Works.Lantern))
                    return true;
            return false;
        }

        void Throw(int i,float yaw,float pitch)
        {
            var h=Rider(i);
            if(h.fish>=HuntState.MaxStock){game.Notify(i,"gear.full");return;}
            yaw=CastYaw(h,yaw);
            if(!FindCurrent(h,yaw,pitch,out Vector2 point)){game.Notify(i,"rod.shore");return;}
            if(Exposed(point)){game.Notify(i,"storm.fish");return;}
            ref var line=ref h.pole;
            if(!h.boat)h.yaw=yaw;
            line.yaw=yaw;
            line.hook=point;
            line.phase=CastPhase.Swing;
            line.seated=h.boat;
            line.age=0;
            line.casts=Min(HuntState.MaxStock,line.casts+1);
            int pick=line.casts+TideGrid.Index(point)*3+i;
            line.kind=Species(point,pick);
            float next=(pick*173%499)/499f;
            line.wait=2.41f+next*2.38f;
            if(grid.Inside(point))line.wait*=.81f;
            if(game.World.town.weather==1)line.wait*=.76f;
            if(h.role==1)line.wait*=.9f;
            if(i==game.Local)game.Sound("wood",1.36f,.34f);
        }

        void Reel(int i)
        {
            var h=Rider(i);
            ref var line=ref h.pole;
            if(h.fish>=HuntState.MaxStock){line.phase=CastPhase.Idle;game.Notify(i,"gear.full");return;}
            h.basket.Put(ref h.fish,line.kind);
            if(State.catches<int.MaxValue)State.catches++;
            line.caught=Min(HuntState.MaxStock,line.caught+1);
            line.seen|=1<<(int)line.kind;
            int length=line.kind==CatchKind.Dart?23:line.kind==CatchKind.Copper?41:61;
            line.size=RoundToInt(length*(.98f+.19f*line.Bait)+Repeat(line.wait*19.3f,11));
            line.longest=Max(line.size,line.longest);
            line.phase=CastPhase.Haul;
            line.age=0;
        }

        void Angling(float dt,HuntInput[] crew)
        {
            for(int i=0;i<2;i++)
            {
                var h=Rider(i);
                ref var line=ref h.pole;
                var cmd=crew[i];
                if(!cmd.cast && !line.Active)continue;
                bool interrupted=cmd.attack || cmd.block || cmd.held || cmd.skill || cmd.dodge || cmd.jump ||
                    cmd.echo || cmd.tide || cmd.cable || cmd.sheathe || cmd.switchWeapon || cmd.share ||
                    cmd.net || cmd.interact || cmd.heal || cmd.works.command!=0 || cmd.move.sqrMagnitude>.01f;
                if(!h.active || h.hp<=0 || h.pos.y>=20 || !h.boat && (!h.ground || h.scrambling || h.swimming ||
                   h.AtRest || h.rope.hooked || h.slide>0 || h.hands>0 || game.State.fight.duel[i].cut!=Cut.Idle) ||
                   interrupted || line.Active && line.seated!=h.boat)
                {
                    if(cmd.cast && h.active && h.hp>0 && !interrupted)game.Notify(i,"rod.busy");
                    line.phase=CastPhase.Idle;
                    continue;
                }
                if(h.boat && (!State.belayed || Abs(State.knots)>.06f))
                {
                    if(cmd.cast || line.Active)game.Notify(i,"rod.stop");
                    line.phase=CastPhase.Idle;
                    continue;
                }
                if(!line.Active){Throw(i,cmd.yaw,cmd.elevation);continue;}
                line.age+=dt;
                if(line.phase==CastPhase.Haul)
                {
                    if(line.age>=ReelTime){line.phase=CastPhase.Show;line.age=0;}
                    continue;
                }
                if(line.phase==CastPhase.Show)
                {
                    if(cmd.cast || line.age>DisplayTime)line.phase=CastPhase.Idle;
                    continue;
                }
                if(Exposed(line.hook)){line.phase=CastPhase.Idle;game.Notify(i,"storm.fish");continue;}
                var drift=line.hook+Current(line.hook)*(.64f*dt);
                if((drift-h.pos.Flat()).sqrMagnitude>LineLength*LineLength || !FishingSpot(drift) || !ClearCast(h,drift))
                {
                    line.phase=CastPhase.Idle;game.Notify(i,"rod.tangle");
                    continue;
                }
                line.hook=drift;
                if(line.phase==CastPhase.Bite)
                {
                    if(line.age>line.Window){line.phase=CastPhase.Idle;game.Notify(i,"rod.lost");}
                    else if(cmd.cast)Reel(i);
                }
                else if(cmd.cast){line.phase=CastPhase.Idle;game.Notify(i,"rod.early");}
                else if(line.phase==CastPhase.Swing && line.age>=ThrowTime)
                {
                    line.phase=CastPhase.Waiting;line.age=0;
                }
                else if(line.phase==CastPhase.Waiting && line.age>=line.wait)
                {
                    line.phase=CastPhase.Bite;line.age=0;
                }
            }
        }
    }
}
