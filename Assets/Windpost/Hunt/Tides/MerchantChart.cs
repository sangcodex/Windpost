using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        MerchantChart chart;
        internal bool PlotFreight(Wharf dock,out Vector2[] course)
        {
            chart??=new MerchantChart(this);
            return chart.Plan(dock,out course);
        }

        // A sparse turn graph is built on a signal, never on the render path.
        // Long straight reaches need only the beam. A turn needs a full swing circle.
        sealed class MerchantChart
        {
            const int N=TideGrid.N;
            readonly HuntTides sea;
            readonly int[] parents=new int[TideGrid.Count],work=new int[TideGrid.Count];
            readonly byte[] swing=new byte[TideGrid.Count];
            readonly int[] offsets={-N,1,N,-1,N+1,N-1,-N+1,-N-1};
            readonly List<Vector2> route=new List<Vector2>(32);
            readonly List<Vector2> track=new List<Vector2>(32);
            readonly List<int> reached=new List<int>(128);
            public MerchantChart(HuntTides tides){sea=tides;}

            public bool Plan(Wharf dock,out Vector2[] course)
            {
                course=null;
                Array.Clear(swing,0,swing.Length);
                if(!dock.Marina)return false;
                for(int attempt=0;attempt<8;attempt++)
                {
                    bool end=attempt>=4;
                    int side=(attempt&1)>0?1:-1;
                    Vector2 right=dock.Axis,front=dock.Forward;
                    float shift=(attempt&2)>0?1.06f:0;
                    Vector2 tie=end?
                        dock.at+front*(dock.Half.y+1.57f)+right*side*shift:
                        dock.at+right*side*(dock.Half.x+1.52f)+front*(1.74f+shift);
                    Vector2 outward=end?right*side:front;
                    if(EdgeOfSea(tie)>40 || sea.grid.Basin(tie)!=1 || !sea.FreightClear(tie,Course(-outward)))continue;
                    Vector2 start=tie+outward*6.25f;
                    if(!Leg(tie,start) || !Room(start))continue;
                    track.Clear();track.Add(tie);track.Add(start);
                    if(Straight(start,outward) || Around(start))
                    {
                        course=track.ToArray();
                        return true;
                    }
                }
                return false;
            }

            bool Straight(Vector2 start,Vector2 outward)
            {
                Vector2 end=start;
                while(EdgeOfSea(end)<63)end+=outward*4;
                if(!Leg(start,end))return false;
                track.Add(end);
                return true;
            }

            bool Leg(Vector2 from,Vector2 to)
            {
                float heading=Course(from-to);
                int n=Max(1,CeilToInt((to-from).magnitude/.42f));
                for(int j=0;j<=n;j++)
                {
                    Vector2 p=Vector2.Lerp(from,to,j/(float)n);
                    if(EdgeOfSea(p)>Field.Edge+4)continue;
                    if(!sea.FreightClear(p,heading))return false;
                }
                return true;
            }

            bool Room(Vector2 p)
            {
                const float clearance=3.48f;
                if(sea.Docked && (sea.Boat-p).sqrMagnitude<33)return false;
                if(sea.FerryPresent && (sea.FerryAt-p).sqrMagnitude<33)return false;
                foreach(var w in sea.State.works)
                    if((w.at-p).sqrMagnitude<53 && w.Distance(p)<clearance)return false;
                for(int dx=-3;dx<=3;dx++)
                for(int dz=-3;dz<=3;dz++)
                {
                    if(dx*dx+dz*dz>12)continue;
                    var q=p+new Vector2(dx,dz);
                    if(EdgeOfSea(q)>=Field.Edge)continue;
                    if(sea.grid.Basin(q)!=1 || sea.grid.Depth(q)<.734f || sea.Terrain.OnBridge(q))return false;
                }
                return true;
            }

            bool CanTurn(int i)
            {
                if(swing[i]==0)swing[i]=(byte)(Room(TideGrid.At(i))?1:2);
                return swing[i]==1;
            }

            bool Around(Vector2 start)
            {
                if(EdgeOfSea(start)>Field.Edge-1)return false;
                Array.Fill(parents,-1);
                int root=TideGrid.Index(start);
                parents[root]=root;
                int head=0,tail=0;
                work[tail++]=root;
                int goal=-1;
                while(head<tail)
                {
                    int i=work[head++];
                    if(EdgeOfSea(TideGrid.At(i))>Field.Edge-1){goal=i;break;}
                    foreach(int step in offsets)
                    {
                        int j=i+step;
                        if(parents[j]>=0 || !CanTurn(j))continue;
                        parents[j]=i;
                        work[tail++]=j;
                    }
                }
                if(goal<0)return false;
                route.Clear();
                for(int k=goal;k!=root;k=parents[k])route.Add(TideGrid.At(k));
                route.Add(start);
                reached.Clear();
                int to=route.Count-1;
                while(to>0)
                {
                    int from=0;
                    while(from<to && !Leg(route[to],route[from]))from++;
                    if(from==to || reached.Count>=88)return false;
                    reached.Add(from);
                    to=from;
                }
                Vector2 port=route[0];
                Vector2 ray=Abs(port.x)>Abs(port.y)?Vector2.right*Sign(port.x):Vector2.up*Sign(port.y);
                Vector2 last=port+ray*23;
                if(!Leg(port,last))return false;
                foreach(int index in reached)track.Add(route[index]);
                track.Add(last);
                return true;
            }
        }
    }
}
