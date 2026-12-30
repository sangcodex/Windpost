using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        internal Wharf Home(Hunter h)
        {
            if(h.pos.y>=64 || h.rest!=Resting.None || h.boat || h.hp<=0)return null;
            Wharf best=null;
            float score=1.67f;
            var forward=Vector2.up.Turn(h.yaw);
            foreach(var w in State.works)
            {
                if(!w.Door && !w.Appliance && w.type!=Bench && w.type!=Drawbridge && w.type!=Beacon)continue;
                if((w.at-h.pos.Flat()).sqrMagnitude>14 || Abs(WharfArt.Top(Terrain,w)-h.pos.y)>1.03f)continue;
                var delta=w.at-h.pos.Flat();
                float gap=Max(0,w.Distance(h.pos.Flat()));
                float distance=gap+.21f*(1-Vector2.Dot(delta.normalized,forward))+.12f*delta.magnitude;
                if(w.Door && Abs(Vector2.Dot(w.Axis,delta))>1.29f || distance>=score)continue;
                if(w.type!=Drawbridge && w.type!=Beacon && w.type!=Bench &&
                    Physics.Linecast(h.pos+Vector3.up*.94f,w.at.Up(w.Elevation+.78f),out var hit,
                        ~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore) &&
                    hit.collider.GetComponentInParent<PlotAnchor>()?.Art.source.id!=w.id)continue;
                best=w;score=distance;
            }
            return best;
        }

        internal GearPlace Station(Hunter h)=>Home(h)?.type switch
        {
            KilnBench=>GearPlace.Smith,PilotStove=>GearPlace.Kitchen,SailChest=>GearPlace.Store,
            PortWardrobe=>GearPlace.Wardrobe,FishBooth=>GearPlace.Market,_=>GearPlace.Road
        };

        string HomeTip(Wharf w)
        {
            if(w.type==HarborBell && State.storm.WarningOnly && !StormSignaled)return game.T("storm.ring");
            if(w.type==WatchClock && !IsStorm && State.storm.settled>0)
                return game.T("storm.record",game.T("storm.grade"+StormRating),State.storm.timber,State.storm.fish);
            if(w.Door)return game.T(w.open?"home.close":"home.enter");
            if(w.type==TidePump)return game.T(w.open?"home.pumpStop":grid.PumpStatus(w)??"home.TidePump");
            if(w.type==Drawbridge)return game.T(w.open?"home.lower":"home.raise");
            return game.T("home."+w.type);
        }

        bool UseHome(int i,Wharf w)
        {
            var h=game.State.players[i];
            if(w.Hinged)return Switch(i,w);
            var basis=w.at.Up(WharfArt.Top(Terrain,w));
            var facing=w.Forward.Up(0);
            switch(w.type)
            {
                case Bench:
                    float side=Vector2.Dot(w.Axis,h.pos.Flat()-w.at)<0?-.43f:.43f;
                    game.Rest(i,Resting.Seated,basis+w.Axis.Up(0)*side-facing*.072f,w.yaw+180);
                    break;
                case LampChair:game.Rest(i,Resting.Seated,basis+facing*.029f,w.yaw);break;
                case TidemarkBed:
                    game.Rest(i,Resting.Asleep,basis+facing*.846f+Vector3.up*.924f,w.yaw);
                    break;
                case HarborBell:
                    h.Act(Chore.Lever);
                    w.aperture=1;
                    game.Wilds.Record(i,Voice.Bell);
                    SoundBell(i,basis);
                    break;
                case WatchClock:
                    game.Notify(i,IsStorm?State.storm.WarningOnly?"storm.warning":"storm.tide":
                        grid.Sea>0?"home.high":"home.low");
                    h.Act(Chore.Letter);
                    game.Sound("chime");
                    break;
                case TidePump:
                    if(!w.open && grid.PumpStatus(w) is string invalid)
                    {game.Notify(i,invalid);return false;}
                    if(!w.open)w.Strain();
                    w.open=!w.open;
                    State.Changed();
                    h.Act(Chore.Lever);
                    game.Notify(i,w.open?"home.pumpOn":"home.pumpOff");
                    game.Sound("build");
                    break;
                case Beacon:
                case ChartEasel:
                    game.State.marker=basis;
                    game.State.markOwner=i;
                    game.Notify(i,"home.marked");
                    h.Act(Chore.Letter);
                    game.Sound("paper");
                    break;
                case RegistryShelf:
                    game.Notify(i,game.State.stage>=10?"home.names":"home.register");
                    h.Act(Chore.Letter);
                    game.Sound("paper");
                    break;
                case BeaconLamp:
                    w.open=!w.open;
                    game.Sound("click");
                    h.Act(Chore.Reach);
                    break;
                case PantryHutch:
                case StraitTable:
                    if(h.fish<=0){game.Notify(i,"gear.noFish");return false;}
                    if(h.hp>=100){game.Notify(i,"home.full");return false;}
                    h.EatFish();h.hp=Min(100,h.hp+32);h.Act(Chore.Bowl);
                    game.Sound("drop");
                    break;
                case WatchArmor:
                    h.Act(Chore.Change);
                    h.stowed=!h.stowed;
                    game.Sound("wood");
                    break;
                default:return false;
            }
            return true;
        }
    }
}
