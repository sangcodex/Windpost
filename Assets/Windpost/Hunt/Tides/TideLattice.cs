using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class TideGrid
    {
        // Wind patterns use the lake material's foam channel. They never feed
        // back into the current used by swimmers or the water balance.
        internal Vector2 WindFoam;

        // The four copies of a lattice corner have equal heights if the water can
        // pass between all four cells. Closed walls can carry two different levels.
        internal float Corner(int k,int du,int dv)
        {
            if(Border(k))return VisibleLevel(k);
            int x=k+du,z=k+dv,diagonal=x+dv;
            if(boundary[k] && boundary[x] && boundary[z] && boundary[diagonal] &&
                level[k]==level[x] && level[k]==level[z] && level[k]==level[diagonal])return level[k];
            bool across=Pass(k,x),along=Pass(k,z);
            float total=0;
            int count=0;
            Use(k);
            if(across)Use(x);
            if(along)Use(z);
            if(across && Pass(x,diagonal) || along && Pass(z,diagonal))Use(diagonal);
            return count>0?total/count:VisibleLevel(k);

            void Use(int i)
            {
                if(!WetCell(i))return;
                total+=level[i];
                count++;
            }
        }

        bool Pass(int a,int b)=>Pass(Edge(a,b),a,b,false);

        // Flux remains continuous. Ground, topological reachability and corner
        // sharing use the same millimetre ruler on either end of a snapshot.
        bool Pass(int edge,int a,int b,bool basinCheck)
        {
            if(sillMm[edge]==int.MinValue || gap[edge]>0)return true;
            int high=Max(surfaceMm[a],surfaceMm[b]);
            // At the lip of a lowered gate the pond is not safe to stock, but
            // the ocean below the blade must not draw down its surface vertices.
            return sillMm[edge]<high || basinCheck && sillMm[edge]==high &&
                gate[edge] && crest[edge]<builtHeight[edge];
        }

        internal void Displace(Vector3[] points,Vector2[] current)
        {
            bool windy=WindFoam.sqrMagnitude>.00001f;
            for(int k=0;k<Count;k++)
            {
                int j=k*4;
                if(Border(k) || ground[k]>High+1.32f)
                {
                    points[j].y=points[j+1].y=points[j+2].y=points[j+3].y=VisibleLevel(k);
                    current[j]=current[j+1]=current[j+2]=current[j+3]=Vector2.zero;
                    continue;
                }
                points[j].y=Corner(k,-1,-N);
                points[j+1].y=Corner(k,-1,N);
                points[j+2].y=Corner(k,1,-N);
                points[j+3].y=Corner(k,1,N);
                var flow=Current(At(k));
                if(windy && basin[k]==1)flow+=WindFoam*Clamp01((level[k]-ground[k]-.12f)*2);
                current[j]=current[j+1]=current[j+2]=current[j+3]=flow;
            }
        }
    }
}
