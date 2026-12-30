using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class TideGrid
    {
        public string PumpStatus(Wharf pump)
        {
            int a=Index(pump.Inlet),b=Index(pump.Outlet);
            if(ground[a]>=Ceiling || ground[b]>=OutfallLimit(basin[b]) || level[a]-ground[a]<.085f)return "home.pumpDry";
            if(basin[a]==basin[b] || basin[a]==0)return "home.pumpLoop";
            if(ReceiverRoom(a,b,false)<.00001f && basin[b]!=1)return "home.pumpFull";
            if(pump.Elevation-level[a]>4.8f)return "home.pumpHigh";
            return null;
        }

        // Allow some discharge head above the tidal reservoir. Closed pools
        // retain their normal overflow limit even during an offshore surge.
        float OutfallLimit(int basinId)=>basinId==1 && Sea>High?Min(Sea+.09f,Ceiling):High;

        // Spread the outfall over a local patch of connected water. A single cell
        // at the lip can be full while the surrounding receiving pool is still low.
        float ReceiverRoom(int inlet,int outlet,bool pour,float amount=0)
        {
            float capacity=0;
            int pool=basin[outlet];
            float limit=OutfallLimit(pool);
            for(int y=-1;y<=1;y++)
            for(int x=-1;x<=1;x++)
            {
                int k=outlet+x+y*N;
                if((uint)k>=Count || k==inlet || Abs(k%N-outlet%N)>1 || basin[k]!=pool)continue;
                if(pool==0 && k!=outlet || ground[k]>=limit)continue;
                float room=Max(0,limit-level[k]);
                if(pour)level[k]+=amount*room;
                capacity+=room;
            }
            return capacity;
        }

        void DrawOff(Wharf pump)
        {
            if(!pump.open || PumpStatus(pump)!=null)return;
            int a=Index(pump.Inlet),b=Index(pump.Outlet);
            float capacity=ReceiverRoom(a,b,false);
            float draw=Step*1.41f*pump.Efficiency*pump.aperture;
            float head=Clamp01(1-.32f*Max(0,level[b]-level[a]));
            float change=Min(draw*head,Min(level[a]-ground[a]-.06f,capacity));
            if(change<=0)return;
            level[a]-=change;
            ReceiverRoom(a,b,true,change/capacity);
            pump.spin=Repeat(pump.spin+change*119,360);
        }
    }
}
