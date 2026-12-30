using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        Hunter Rider(int seat)=>game.State.players[seat];
        static readonly int ShoreMask=~((1<<8)|(1<<4));
        static readonly int[] CastOff={90,-90,45,-45,135,-135,0,180};

        internal bool DeckEdge(Hunter h,Vector2 facing,out float gap)
        {
            gap=0;
            var p=h.pos.Flat();
            if(Roadstead.Wood(p,.39f) && Roadstead.Wood(p+facing*.51f,.015f))
            {
                gap=Roadstead.Deck-h.pos.y;
                var step=(p+facing*.55f).Up(Roadstead.Deck);
                return gap>=-.046f && gap<=2.366f &&
                    !Physics.CheckCapsule(step+Vector3.up*.321f,step+Vector3.up*1.36f,.245f,ShoreMask,
                        QueryTriggerInteraction.Ignore);
            }
            var dock=Nearest(p,.399f,Works.Pier);
            if(dock==null || dock.Distance(p+facing*.51f)>.02f)return false;
            float top=WharfArt.Top(Terrain,dock);
            gap=top-h.pos.y;
            if(gap<-.041f || gap>2 || top-Level(p)>1.21f)return false;
            var land=(p+facing*.59f).Up(top);
            return !Physics.CheckCapsule(land+Vector3.up*.34f,land+Vector3.up*1.36f,.245f,
                ShoreMask,QueryTriggerInteraction.Ignore);
        }

        bool Boardable(Hunter h)
        {
            if(!Docked || h.boat || State.passenger>=0 || Abs(State.knots)>1.87f ||
                h.pos.y>3 || h.scrambling)return false;
            var axis=Vector2.up.Turn(State.heading);
            var rail=Boat+axis*Clamp(Vector2.Dot(h.pos.Flat()-Boat,axis),-.84f,.84f);
            if((rail-h.pos.Flat()).sqrMagnitude>BoardRange*BoardRange)return false;
            var to=rail.Up(Level(Boat)+1.02f);
            var from=h.pos+Vector3.up*(h.swimming?1.19f:.85f);
            return !Physics.Linecast(from,to,ShoreMask,QueryTriggerInteraction.Ignore);
        }

        bool AllAboard(int i)
        {
            var h=Rider(i);
            if(State.pilot==i || h.AtRest || game.State.fight.duel[i].cut!=Cut.Idle)
            {game.Notify(i,"ship.hands");return true;}
            h.boat=true;
            h.slide=h.speed=h.hands=h.vertical=0;
            h.stowed=true;
            h.ground=h.scrambling=h.swimming=false;
            h.rope=default;
            if(State.pilot<0)State.pilot=i;
            else State.passenger=i;
            State.towing=0;State.towSeat=-1;
            undo=null;
            BoardPoint(i);
            game.Sound("wood",1.24f);
            return true;
        }

        bool Landing(int i,out Vector3 spot)
        {
            int other=1-i;
            bool Valid(Vector3 point)
            {
                if(!Roadstead.InBounds(point.Flat(),.08f))return false;
                var mate=Rider(other);
                if(mate.active && !mate.boat && (mate.pos-point).sqrMagnitude<.36f)return false;
                Vector3 eyes=Boat.Up(Level(Boat)+1.05f);
                if(Physics.Linecast(eyes,point+Vector3.up*.94f,ShoreMask,QueryTriggerInteraction.Ignore))return false;
                return !Physics.CheckCapsule(point+Vector3.up*.32f,point+Vector3.up*1.41f,.245f,
                    ShoreMask,QueryTriggerInteraction.Ignore);
            }
            if(Roadstead.Dockside(Boat,out int berth,out var offset))
                for(int j=0;j<3;j++)
                {
                    spot=Roadstead.Landing(berth,offset,j);
                    if(Valid(spot))return true;
                }
            var dock=Nearest(Boat,3,Works.Pier);
            if(dock!=null)
            {
                float level=WharfArt.Top(Terrain,dock)+.048f;
                for(int j=0;j<5;j++)
                {
                    Vector2 at=dock.at+dock.Forward*(j%2==0?1:-1)*((j+1)/2*.68f);
                    spot=at.Up(level);
                    if(Valid(spot))return true;
                }
            }
            for(int n=0;n<CastOff.Length;n++)
            {
                float angle=State.heading+CastOff[n];
                Vector2 at=Boat+Vector2.up.Turn(angle)*(n<2?1.23f:n<6?1.84f:2.43f);
                float land=Terrain.Ground(at),level=Level(at);
                if(land-level>1.06f)continue;
                spot=at.Up(Max(land,level)+.062f);
                if(Valid(spot))return true;
            }
            spot=Boat.Up(Level(Boat)+.09f);
            return false;
        }

        void Release(int i,Vector3 where)
        {
            var h=Rider(i);
            if(State.pilot==i)State.pilot=-1;
            if(State.passenger==i)State.passenger=-1;
            h.boat=false;
            h.speed=0;
            h.ground=false;
            game.Warp(i,where);
        }

        bool StepAshore(int i)
        {
            if(!Landing(i,out var spot)){game.Notify(i,"ship.noRoom");return true;}
            Release(i,spot);
            CheckCrew();
            game.Sound(Level(spot.Flat())>Terrain.Ground(spot.Flat())+.11f && spot.y<.57f?"splash":"wood");
            return true;
        }

        void CheckCrew()
        {
            for(int i=0;i<2;i++)
            {
                var h=Rider(i);
                if(h.active && h.hp>0 && h.boat && (State.pilot==i || State.passenger==i))continue;
                if(h.boat)
                {
                    Landing(i,out var spot);
                    Release(i,spot);
                }
                if(State.pilot==i)State.pilot=-1;
                if(State.passenger==i)State.passenger=-1;
            }
            if(State.pilot>=0)return;
            State.knots=State.steering=0;
            State.belayed=Docked;
            if(State.passenger<0)return;
            State.pilot=State.passenger;
            State.passenger=-1;
            State.exchange=.85f;
            BoardPoint(State.pilot);
            game.Notify(State.pilot,"ship.inherit");
        }

        void BoardPoint(int i)
        {
            if(i<0)return;
            var h=Rider(i);
            Vector2 axis=Vector2.up.Turn(State.heading);
            var p=Boat+axis*(State.pilot==i?-.555f:.535f);
            h.speed=Abs(State.knots);
            h.yaw=State.heading;
            game.Warp(i,p.Up(DeckLevel-.033f));
        }

        void Exchange()
        {
            int captain=State.pilot;
            if(State.exchange>0)return;
            if(State.passenger<0){game.Notify(captain,"ship.solo");return;}
            State.pilot=State.passenger;
            State.passenger=captain;
            State.exchange=.85f;
            game.Notify(State.pilot,"ship.inherit");
            game.Notify(captain,"ship.front");
            game.Sound("wood");
        }

        void RepairKeel(int i)
        {
            if(State.hull==100){game.Notify(i,"ship.intact");return;}
            if(!Mooring(2.84f) || Abs(State.knots)>.12f)
            {game.Notify(i,"ship.berthFirst");return;}
            if(!game.State.freeCraft && game.State.wood<2){game.Notify(i,"works.cost");return;}
            if(!game.State.freeCraft)game.State.wood-=2;
            State.hull=100;
            undo=null;
            game.Notify(i,"ship.caulked");
            game.Sound("build",.74f);
        }
    }
}
