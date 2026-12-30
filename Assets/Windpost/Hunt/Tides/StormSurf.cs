using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        // The first large breaker reaches exposed mechanisms only once.
        // Salvage and repair keep using the workshop's ordinary wear ledger.
        bool UnderLoad(Wharf w)
        {
            if(w.Sluice)
            {
                float high=Max(Level(w.at+w.Forward*.8f),Level(w.at-w.Forward*.8f));
                return high>.44f && (w.aperture>.05f || high>w.Crest+.017f);
            }
            if(w.type!=Works.TidePump && w.type!=Works.Drawbridge)return false;
            bool exposed=w.type==Works.TidePump?w.open:w.aperture<.3f;
            return exposed && grid.Depth(w.at)>.08f && Level(w.at)>w.Elevation+.04f;
        }

        void StormDamage(HuntInput[] crew)
        {
            ref var watch=ref State.storm;
            foreach(var w in State.works)
            {
                if(w.wear<Wharf.Service && UnderLoad(w))
                {
                    w.Strain();
                    watch.wear++;
                }
                if(w.stocked && !watch.bell && UnsafeDeck(w) && grid.Depth(w.Net)>.08f && w.growth>0)
                {
                    w.growth=Max(0,w.growth-.1f*watch.severity);
                    watch.nets++;
                }
            }
            int pilot=State.pilot;
            if(pilot>=0 && Rider(pilot).active && !State.belayed && !crew[pilot].block && !crew[pilot].jump &&
               Exposed(Boat) && WaterDepth(Boat)>.23f)
            {
                watch.strike=Min(Max(State.hull-1,0),watch.severity*3);
                State.hull-=watch.strike;
                if(watch.strike>0)game.Notify(pilot,"storm.hull");
            }
            if(watch.wear==0 && watch.nets==0)return;
            undo=null;
            State.Changed();
            WarnHarbor(watch.nets>0?"storm.nets":"storm.wear");
        }

        static readonly Vector2 Fetch=new Vector2(-.36f,-.933f);
        float Wave(Vector2 p)=>StormPower*Clamp01((WaterDepth(p)-.12f)*2);
        float Front(Vector2 p)=>game.State.time*2.73f-Vector2.Dot(p,Fetch)*.97f;

        // Choppy crosswind is a boat-handling force. It must not enter the
        // hydraulic current used by pumps, gates and water-volume estimates.
        internal Vector2 Leeway(Vector2 p)
        {
            if(!Exposed(p))return default;
            float t=Front(p);
            return Wave(p)*(Fetch*(.32f+.44f*Sin(t))+Fetch.Side()*(.42f*Cos(t*.67f)));
        }

        void FaceSwell(Vector2 at,float yaw,ref Vector3 pos,ref float pitch,ref float roll)
        {
            if(!Exposed(at))return;
            float t=Front(at), wave=Wave(at), slope=Cos(t)*wave;
            var local=Fetch.Turn(-yaw);
            pos.y+=Sin(t)*wave*.091f;
            pitch+=slope*local.y*3.85f;
            roll+=Sin(t*1.52f)*wave*2.26f-slope*local.x*4.67f;
        }

        void Windcaps()
        {
            if(!Rough)return;
            Vector2 here=Rider(game.Local).pos.Flat();
            Vector2 center=new Vector2(Round(here.x/6)*6,Round(here.y/6)*6);
            Vector2 tangent=Fetch.Side();
            float t=game.State.time;
            for(int v=-4;v<=4;v++)
            for(int u=-4;u<=4;u++)
            {
                var anchor=center+new Vector2(6*u,6*v);
                float seed=Vector2.Dot(anchor,new Vector2(.7963f,.3197f));
                float life=Repeat(t*.45f+seed,1);
                var p=anchor+tangent*(Sin(seed*7.31f)*2.81f)+Fetch*((life-.5f)*5.93f);
                if(!Roadstead.InBounds(p) || WaterDepth(p)<.26f || !Exposed(p) || Roadstead.Blocked(p,.14f))continue;
                float fade=Clamp01((700-(p-here).sqrMagnitude)/280)*StormPower;
                if(fade<.09f)continue;
                var edge=tangent*(.39f+life*.84f);
                var tip=p.Up(Level(p)+.043f);
                float foam=Sin(PI*life)*fade*.82f;
                for(int i=-1;i<=1;i+=2)
                {
                    var tail=p+edge*i-Fetch*(.16f+.061f*Cos(seed));
                    if(WaterDepth(tail)<.13f || ConnectedSea(tail)!=ConnectedSea(p) || Roadstead.Blocked(tail,.16f))continue;
                    var end=tail.Up(Level(tail)+.037f);
                    lines.Froth(tip,end,.076f,Foam,foam);
                    var wake=Fetch.Up(0)*(.21f+life*.28f);
                    lines.Froth(Vector3.Lerp(tip,end,.41f)-wake,end-wake,.039f,Foam,foam*.64f);
                }
            }
        }
    }
}
