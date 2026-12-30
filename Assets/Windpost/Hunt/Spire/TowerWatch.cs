using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    [Serializable]
    public struct TowerWatch
    {
        public int peals;
        public float stroke,azimuth,tilt;
        public bool sighted;
        public bool Valid=>(uint)peals<=HuntState.MaxStock && stroke>=0 && stroke<1e9f &&
            Abs(azimuth)<=76 && tilt>=-14 && tilt<=36;

        internal float Inclination=>sighted?tilt:-14;
        internal float Charge(float now)=>peals==0?0:Clamp01(1-(now-stroke)*.306f);
    }

    sealed partial class HuntKeep
    {
        static readonly Vector3 Drive=V(-.156f,RoofWalk,3.484f),Spyglass=V(3.654f,RoofWalk,8.448f),
            Tender=V(4.982f,RoofWalk,3.993f),Footing=Drive+V(.103f,.016f,.861f);
        internal const float WindUp=.241f,WindDown=2.421f,StrikeAt=2.356f,ResumeAt=2.804f;

        internal float DriveAge
        {
            get
            {
                foreach(var h in g.State.players)
                    if(h.active && h.rest==Resting.Pealing)return Max(0,g.State.time-h.restedAt);
                return 0;
            }
        }

        void AssignWatch()
        {
            stations.Add(new Spot(Station.Glass,Origin+Spyglass,"glass",1.724f));
            stations.Add(new Spot(Station.Peal,Origin+Drive+V(.018f,0,.417f),"wind",1.262f));
            stations.Add(new Spot(Station.Tender,Origin+Tender,"rope",1.611f));
        }

        internal bool AtCrank(Hunter h)=>h.pos.y>431 && Near(h).action==Station.Peal;

        internal static Vector3 StandHeight(float bearing,float pitch)
        {
            // A half-moon foot lift follows the brass eyepiece through its arc.
            float sine=Sin(pitch*Deg2Rad);
            float rise=.039f+.717f*(sine+Sin(14*Deg2Rad));
            return Spyglass-Vector2.up.Turn(bearing).Up(0)*(.717f*Cos(pitch*Deg2Rad)+.267f)+V(0,rise,0);
        }

        void TakeWatch(int seat,Resting job)
        {
            var k=g.State.keep.watch;
            var mate=g.State.players[1-seat];
            if(mate.active && mate.rest==job){g.Notify(seat,"spire.busy");return;}
            if(job==Resting.Pealing)
            {
                if(k.Charge(g.State.time)>.814f){g.Notify(seat,"spire.return");return;}
                g.Rest(seat,job,Origin+Footing,180);
            }
            else
            {
                float tilt=k.sighted?k.tilt:27;
                var p=StandHeight(k.azimuth,tilt);
                if(g.Rest(seat,job,Origin+p,k.azimuth))
                {
                    g.State.keep.watch.sighted=true;
                    g.State.keep.watch.tilt=tilt;
                }
            }
        }

        // The lens, the disk under the hunter's feet and the map mark use
        // one authoritative pair of angles. No guest world point is accepted.
        internal void AimGlass(int seat,HuntInput input,float dt)
        {
            var h=g.State.players[seat];
            ref var k=ref g.State.keep.watch;
            var mate=g.State.players[1-seat];
            if(input.sighting)
            {
                float yaw=MoveTowards(k.azimuth,Clamp(input.yaw,-76,76),dt*134);
                float pitch=MoveTowards(k.Inclination,Clamp(-input.elevation,-14,36),dt*85);
                var p=Origin+StandHeight(yaw,pitch);
                if(!mate.active || mate.pos.y<431 || (mate.pos-p).Flat().sqrMagnitude>.637f*.637f)
                {
                    k.sighted=true;
                    k.azimuth=yaw;
                    k.tilt=pitch;
                    h.yaw=yaw;
                    g.Warp(seat,p);
                }
                else if(input.mark)g.Notify(seat,"spire.busy");
            }
            if(!input.mark)return;
            if(!PlotSight(out var to,out bool boat)){g.Notify(seat,"spire.haze");return;}
            g.State.marker=to;
            g.State.markOwner=seat;
            g.Notify(seat,boat?"spire.skiff":"spire.plot");
            g.Sound("paper",.872f);
        }

        internal void TurnHandle(int seat)
        {
            var h=g.State.players[seat];
            ref var k=ref g.State.keep.watch;
            if(g.State.time-h.restedAt<StrikeAt || k.peals!=0 && k.stroke>=h.restedAt)return;
            k.peals=Min(k.peals+1,HuntState.MaxStock);
            k.stroke=g.State.time;
            g.Wilds.Record(seat,Voice.Bell);
        }

        internal Quaternion ScopeRotation
        {
            get
            {
                var k=g.State.keep.watch;
                return Quaternion.Euler(k.Inclination,k.azimuth,0);
            }
        }
        internal Vector3 ScopeLens=>Origin+Spyglass+V(0,1.411f,0)+ScopeRotation*V(0,0,1.033f);
        internal Vector3 ScopeQuay=>ScopeLens-Origin+outside.position;

        internal bool PlotSight(out Vector3 to,out bool boat)
        {
            boat=false;
            to=default;
            var origin=ScopeQuay;
            var ray=ScopeRotation*Vector3.forward;
            if(ray.y>=-.034f)return false;
            float distance=189;
            bool solid=Physics.Raycast(origin,ray,out var hit,distance,~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore);
            if(solid)distance=hit.distance;
            var skiff=g.Tides.Boat.Up(g.Tides.Level(g.Tides.Boat)+.46f);
            float along=Clamp(Vector3.Dot(skiff-origin,ray),0,distance);
            if(g.Tides.Docked && (skiff-origin-ray*along).sqrMagnitude<1.53f)
            {
                boat=true;
                to=skiff;
                return true;
            }
            float a=0;
            for(int n=1;n<=431;n++)
            {
                float b=Min(distance,n*.44f);
                var p=origin+ray*b;
                if(!Roadstead.InBounds(p.Flat()))return false;
                float Top(Vector2 q)=>Max(g.Tides.Level(q),g.World.field.Ground(q));
                if(p.y<=Top(p.Flat()))
                {
                    for(int i=0;i<7;i++)
                    {
                        float mid=(a+b)*.5f;
                        Vector3 next=origin+ray*mid;
                        if(next.y>Top(next.Flat()))a=mid;else b=mid;
                    }
                    to=origin+ray*b;
                    return true;
                }
                if(b>=distance){to=p;return solid;}
                a=b;
            }
            return false;
        }
    }
}
