using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;
using Watch=Windpost.StormWatch;

namespace Windpost
{
    public sealed partial class BayGame
    {
        static void StormExchange()
        {
            const int yaw=31;
            Vector2 center=new Vector2(-3.62f,7.61f);
            var axis=Vector2.right.Turn(yaw);
            var front=Vector2.up.Turn(yaw);
            var west=center-axis*4;
            var east=center+axis*4;
            var state=new TideState{clock=6};
            Wharf divider=null,outer=null;
            for(int pool=0;pool<2;pool++)
            for(int side=0;side<4;side++)
            for(int half=-1;half<=1;half+=2)
            {
                if(pool==1 && side==3)continue;
                var wall=new Wharf{type=Dam,id=state.next++,yaw=yaw+side*90,lift=pool==1 && side==0?0:1};
                wall.at=(pool==0?west:east)+wall.Forward*4+wall.Axis*(2*half);
                if(pool==0 && side==1)divider=wall;
                if(pool==0 && side==3)outer=wall;
                state.works.Add(wall);
            }
            var pump=new Wharf{type=TidePump,id=state.next++,at=west+front*2,yaw=yaw,datum=104};
            state.works.Add(pump);
            var grid=new TideGrid(p=>-2,state);
            Check(grid.pools.Count==2 && grid.Basin(east)!=grid.Basin(west),"Partition");
            Check(state.storm.Begin(3),"Twin inlet alert");
            state.storm.tick=Watch.Warning;
            grid.Rebuild(state);
            void Run(int n){for(int i=0;i<n;i++)grid.Advance(state);}
            float Volume()
            {
                float sum=0;
                for(int i=0;i<TideGrid.Count;i++)
                {
                    var p=TideGrid.At(i);
                    if(grid.Inside(p))sum+=grid.Depth(p);
                }
                return sum;
            }
            Run(Watch.Blow-Watch.Warning);
            float before=grid.Level(west);
            Check(grid.Inside(west) && !grid.Inside(east) && grid.Sea>.91f &&
                grid.PumpStatus(pump)==null && grid.Level(pump.Outlet)>.77f,"No head to lift against");
            pump.open=true;
            pump.aperture=1;
            Run(4*Watch.Hz);
            pump.open=false;
            float drained=grid.Level(west);
            Check(before-drained>.025f && pump.spin>0 && grid.Level(east)>.76f,"Pump above daily high");
            Run(Watch.End-state.storm.tick);
            Check(state.storm.Settle(new HuntState{tide=state}),"Twin receipt");
            Run(5*Watch.Hz);
            float held=grid.Level(east),lower=grid.Level(west);
            Check(grid.pools.Count==2 && held>.81f && held-lower>.4f,"Independent heads");
            float total=Volume();
            state.works.Remove(divider);
            grid.Rebuild(state);
            Check(grid.pools.Count==1 && grid.Level(west)==lower && grid.Level(east)==held,"Bulk transfer on edit");
            Run(18*Watch.Hz);
            float mixed=grid.Level(east),error=Abs(total-Volume());
            Debug.Log($"RUNE_SURGE_MERGE before={before:F4} pumping={drained:F4} high={held:F4} low={lower:F4} west={grid.Level(west):F4} east={mixed:F4} volume_m3={total:F4} error_m3={error:F6}");
            Check(Abs(mixed-grid.Level(west))<.01f && error<.002f,"Conservative breach");
            state.works.Add(divider);
            state.works.Remove(outer);
            grid.Rebuild(state);
            Check(grid.Inside(east) && !grid.Inside(west) && grid.Level(east)==mixed,"Outer breach");
            Run(1);
            Check(Abs(grid.Level(west)-mixed)<.05f,"Instant implosion");
            Run(9*Watch.Hz);
            float released=grid.Level(west);
            state.works.Add(outer);
            grid.Rebuild(state);
            state.levels=grid.Pack();
            var loaded=new TideGrid(p=>-2,state);
            Check(grid.pools.Count==2 && loaded.pools.Count==2 && Abs(loaded.Level(east)-mixed)<.004f &&
                Abs(loaded.Level(west)-released)<.00051f && released<mixed-.085f,"Repair moved water");
            Debug.Log($"RUNE_SURGE_REBUILD west={released:F4} east={grid.Level(east):F4} cells={grid.MovingCells} restored=2");
        }

        IEnumerator StormDistrict()
        {
            Debug.Log("RUNE_FIXTURE supply timber and move to a dense pier benchmark");
            hunt.Warp(0,new Vector3(6,1.3f,16));
            hunt.State.wood=900;
            hunt.ViewBuild=true;
            for(int y=0;y<7;y++)
            for(int x=0;x<12;x++)
            {
                hunt.Driven=BuildAt((int)Walk,x*4-18,y*2+21);
                yield return Wait(1);
            }
            int pieces=VoyageCoast.works.Count,wood=hunt.State.wood;
            Check(pieces>=54 && hunt.State.Valid(),"Stress layout");
            yield return StormMeter("walks-before");
            Check(hunt.Tides.SummonStorm(2),"District warning");
            yield return WaitCrest(Watch.Blow+3);
            yield return StormMeter("walks-peak");
            yield return Still("09-district");
            Check(hunt.Tides.BreakStorm(),"Street wind");
            yield return WaitCrest(Watch.End);
            hunt.ViewBuild=false;
            Check(VoyageCoast.works.Count==pieces && wood==hunt.State.wood &&
                hunt.Tides.StormRating==0 && hunt.State.Valid(),"False barrier award");
            Debug.Log($"RUNE_SURGE_WALKS count={pieces} timber={wood} rating=0");
        }
    }
}
