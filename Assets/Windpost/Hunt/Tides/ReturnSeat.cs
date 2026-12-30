using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        // A disconnected hunter holds neither a berth nor a door. Check again
        // on return because the shore can be rebuilt while that player is away.
        internal void ParkGuest()
        {
            var h=Rider(1);
            if(h.active)return;
            if(h.boat)CheckCrew();
            if(State.towSeat==1){State.towSeat=-1;State.towing=0;}
            if(h.AtRest)game.Warp(1,h.stand+Vector3.up*.023f);
            h.rest=Resting.None;
            h.pole.phase=CastPhase.Idle;
            h.rope=default;
            h.slide=h.speed=h.vertical=h.hands=0;
            if(h.pos.y>100)return;
            Physics.SyncTransforms();
            if(ReturnClear(h.pos))return;

            var center=h.pos.Flat();
            var door=Mechanism(center,1.92f);
            var axis=door?.Forward??Vector2.up;
            if(door!=null && Vector2.Dot(axis,center-door.at)<0)axis=-axis;
            for(int ring=1;ring<=12;ring++)
            {
                // Try the original side before crossing any gate line.
                for(int k=0;k<16;k++)
                {
                    float angle=22.5f*((k+1)/2)*(k%2==0?1:-1);
                    var at=center+axis.Turn(angle)*(.53f*ring);
                    if(!Roadstead.InBounds(at) || Field.Inside(at) && !Terrain.CanWalk(at))continue;
                    float top=Max(Terrain.Height(at),Level(at));
                    if(Roadstead.Wood(at,-.24f))top=Roadstead.Deck;
                    var spot=at.Up(top+.052f);
                    if(!ReturnClear(spot))continue;
                    game.Warp(1,spot);
                    return;
                }
            }
            game.Warp(1,new Vector3(1.3f,1.26f,16));
        }

        bool ReturnClear(Vector3 point)
        {
            var at=point.Flat();
            if(!Roadstead.InBounds(at) || (Rider(0).pos-point).sqrMagnitude<.38f)return false;
            if(point.y<1.5f)
            {
                if(UnderShip(at,.29f) || NearFerry(at,.29f))return false;
                if(Docked)
                {
                    var local=(at-Boat).Turn(-State.heading);
                    if(Abs(local.x)<1.019f && Abs(local.y)<2.16f)return false;
                }
            }
            foreach(var w in State.works)
            {
                if(!w.Hinged || w.Modular && (point.y>w.TopExtent+.11f || point.y+1.64f<w.LowExtent))continue;
                if(w.Distance(at)<(w.Door?1.72f:.39f))return false;
            }
            return !Physics.CheckCapsule(point+Vector3.up*.31f,point+Vector3.up*1.39f,.244f,
                ShoreMask,QueryTriggerInteraction.Ignore);
        }
    }
}
