using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        void ReconcileBoat()
        {
            if(ById(State.dock)?.Marina!=true)
            {
                State.dock=0;State.pilot=State.passenger=-1;
                State.towing=State.steering=State.knots=0;
                State.belayed=false;
                foreach(var w in State.works)
                    if(w.Marina && Moor(w,out var location))
                    {
                        State.dock=w.id;
                        State.boat=location;
                        State.heading=w.yaw;
                        State.belayed=true;
                        break;
                    }
            }
            else if(State.pilot<0 && !Channel(Boat,State.heading) &&
                Moor(ById(State.dock),out var room))
            {
                // A saved short skiff may no longer fit the longer yawl.
                State.boat=room;
                State.heading=ById(State.dock).yaw;
                State.belayed=true;
            }
            CheckCrew();
        }
        bool TetherClear(Hunter h)
        {
            var p=h.pos+Vector3.up;
            var end=Boat.Up(Level(Boat)+.27f);
            return h.active && h.hp>0 && State.pilot<0 && Docked &&
                (p-end).sqrMagnitude<144 && !Physics.Linecast(p,end,~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore);
        }

        public bool PullBoat(int i)
        {
            if(!game.Host || State.towing>0)return false;
            var h=game.State.players[i];
            if(h.boat || h.cooldown>0 || !TetherClear(h))return false;
            h.cooldown=1.6f;
            h.effect=0;
            State.towSeat=i;
            State.towing=1.4f;
            undo=null;
            game.Notify(i,"works.tow");
            game.Sound("wood",1.26f);
            return true;
        }

        void Tow(float dt)
        {
            if(State.towSeat<0 || State.towing<=0)return;
            var h=game.State.players[State.towSeat];
            State.towing=Max(0,State.towing-dt);
            if(!TetherClear(h)){State.towing=0;return;}
            var offset=h.pos.Flat()-Boat;
            if(offset.sqrMagnitude<3.24f){State.towing=0;return;}
            if(!Push(offset.normalized*(dt*4.6f),0))State.towing=0;
        }

        string ActionTip(int i)
        {
            var h=game.State.players[i];
            if(!h.active || h.hp<=0 || h.pos.y>=64)return "";
            if(h.boat)return game.T(Aground?"ship.aground":State.passenger==i?"ship.mate":State.passenger>=0?"ship.two":"works.leave");
            var fixture=Home(h);
            if(fixture!=null)return HomeTip(fixture);
            if(h.pos.y>3)return "";
            if(Nearest(h.pos.Flat(),.55f,Works.Shelter)!=null)return game.T("works.rest");
            var farm=Nearest(h.pos.Flat(),1.4f,Works.Pier);
            bool exposed=farm!=null && UnsafeDeck(farm);
            if(!exposed && farm!=null && farm.stocked && farm.growth>=1 && Nursery(farm))return game.T("works.ready");
            if(Boardable(h))
            {
                string board=game.T(State.pilot<0?"works.board":"ship.board");
                return !exposed && OnQuay(h,farm)?game.T("rod.choices",board):board;
            }
            var w=Nearest(h.pos.Flat(),GateReach,Works.Gate);
            if(w!=null)return game.T(w.open?"works.stop":"works.start");
            if(exposed)return game.T("storm.rolled");
            if(farm!=null)return farm.stocked?FisheryLabel(farm):game.T("works.fish");
            return "";
        }

        public bool Use(int i)
        {
            if(!game.Host)return false;
            var h=game.State.players[i];
            Vector2 p=h.pos.Flat();
            if(h.pos.y>=64 || !h.active || h.hp<=0)return false;
            if(h.boat)return StepAshore(i);
            var fixture=Home(h);
            if(fixture!=null)return UseHome(i,fixture);
            if(h.pos.y>3)return false;
            var shelter=Nearest(p,.55f,Works.Shelter);
            if(shelter!=null)
            {
                float deck=WharfArt.Top(Terrain,shelter);
                if(h.pos.y<deck-.18f)game.Warp(i,shelter.at.Up(deck+.09f));
                h.hp=100;
                game.Notify(i,game.Save()?"works.rested":"error.save");
                game.Sound("chime",.8f);
                return true;
            }
            var dock=Nearest(p,1.4f,Works.Pier);
            if(Collect(i,dock))return true;
            if(Boardable(h))return AllAboard(i);
            var gate=Nearest(p,GateReach,Works.Gate);
            if(gate!=null){Switch(i,gate);return true;}
            return Gather(i,dock);
        }

    }
}
