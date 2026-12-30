using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public enum Visit { Away, Coming, Market, Leaving }

    [Serializable]
    public sealed class Freight
    {
        public Visit phase;
        public int dock,waypoint,remaining,manifest,receipts,visits;
        public Vector2 at;
        public float heading,stay,cooldown,speed,stall;
        public bool lit;
        // In mooring order. The last point is always offshore.
        public Vector2[] track=Array.Empty<Vector2>();
        public bool Present=>phase!=Visit.Away;

        internal bool Valid(TideState tide)
        {
            if((uint)phase>3 || !(at.sqrMagnitude<22000) || !(Abs(heading)<=720 && stay>=0 && stay<=150 &&
               cooldown>=0 && cooldown<=120 && speed>=0 && speed<=5 && stall>=0 && stall<=90) ||
               (uint)remaining>3 || (uint)manifest>int.MaxValue-1 || (uint)receipts>HuntState.MaxStock ||
               (uint)visits>HuntState.MaxStock || track==null || track.Length>96)return false;
            if(!Present)return dock==0 && track.Length==0;
            if(dock<=0 || manifest<1 || track.Length<3 || (uint)waypoint>=track.Length ||
                phase==Visit.Market && (at-track[0]).sqrMagnitude>.001f)return false;
            foreach(var node in track)if(!(node.sqrMagnitude<22000))return false;
            foreach(var w in tide.works)if(w.id==dock && w.Marina)return true;
            return false;
        }

        internal void Stamp()=>manifest=manifest>=int.MaxValue-2?1:manifest+1;
    }

    public sealed partial class HuntTides
    {
        Freight Trade=>State.freight;
        static float Course(Vector2 delta)=>Atan2(delta.x,delta.y)*Rad2Deg;

        bool Alongside(Vector2 at,float heading,Vector2 small,float yaw)
        {
            if((at-small).sqrMagnitude>39)return false;
            Vector2 nose=Vector2.up.Turn(yaw-heading),relative=(small-at).Turn(-heading);
            foreach(var segment in Keel)
            {
                Vector2 point=relative+nose*segment.z;
                if(Footprint.BoxDistance(point,new Vector2(1.167f,3.08f))<segment.beam+.142f)return true;
            }
            return false;
        }

        // Distinct from the small craft. A mast needs an open sky, a 2.22 m beam
        // and a keel with 0.49 m of water over the deepest section.
        internal bool ShipThere(Wharf w)
        {
            if(!Trade.Present)return false;
            if(Trade.dock==w.id)return true;
            return TradeTouches(w,Trade.at,Trade.heading,false);
        }

        static bool TradeTouches(Wharf w,Vector2 at,float heading,bool inMotion)
        {
            if((w.at-at).sqrMagnitude>46)return false;
            Vector2 center=(at-w.at).Turn(-w.yaw);
            Vector2 direction=Vector2.up.Turn(heading-w.yaw);
            float dot=Abs(direction.x),cross=Abs(direction.y);
            var half=w.Half;
            if(inMotion && w.type==Works.Drawbridge && w.aperture>=.994f && w.open)
            {
                center.y+=1.74f;
                half.y=.316f;
            }
            if(Abs(center.x)>half.x+1.141f*cross+3.14f*dot ||
                Abs(center.y)>half.y+1.141f*dot+3.14f*cross)return false;
            return Abs(Vector2.Dot(center,direction))<3.14f+dot*half.x+cross*half.y &&
                Abs(Vector2.Dot(center,direction.Side()))<1.141f+cross*half.x+dot*half.y;
        }

        static float EdgeOfSea(Vector2 p)=>Max(Abs(p.x),Abs(p.y));
        float SeaAt(Vector2 p)=>EdgeOfSea(p)>Field.Edge-.55f?Ocean:Level(p);

        bool UnderShip(Vector2 p,float radius)
        {
            if(!Trade.Present || (Trade.at-p).sqrMagnitude>23)return false;
            var local=(p-Trade.at).Turn(-Trade.heading);
            return Abs(local.x)<1.13f+radius && Abs(local.y)<3.08f+radius;
        }

        internal float FreightDepth(Vector2 at,float heading)
        {
            if(EdgeOfSea(at)>Field.Edge+3.5f)return 2;
            Vector2 aim=Vector2.up.Turn(heading);
            float level=SeaAt(at);
            float room=4;
            for(int k=-6;k<=6;k++)
            {
                var point=at+aim*(.485f*k);
                float end=Abs(k)/6f;
                var offset=aim.Side()*(1.024f-.568f*end*end);
                Survey(point,.508f-.177f*end*end);
                Survey(point+offset,.322f);
                Survey(point-offset,.322f);
            }
            return room;
            void Survey(Vector2 p,float draft)
            {
                if(EdgeOfSea(p)>Field.Edge-.35f)return;
                if(Terrain.OnBridge(p)){room=-1;return;}
                room=Min(room,Min(level,Level(p))-Terrain.Ground(p)-draft);
            }
        }

        internal bool FreightClear(Vector2 at,float yaw)
        {
            if(Docked && Alongside(at,yaw,Boat,State.heading))return false;
            if(FerryPresent && Alongside(at,yaw,FerryAt,FerryYaw))return false;
            foreach(var w in State.works)if(TradeTouches(w,at,yaw,true))return false;
            return FreightDepth(at,yaw)>.038f;
        }
    }
}
