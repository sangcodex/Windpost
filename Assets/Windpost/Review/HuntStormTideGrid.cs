using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;
using Watch=Windpost.StormWatch;

namespace Windpost
{
    public sealed partial class BayGame
    {
        static void StormReceipts()
        {
            var state=new HuntState{wood=HuntState.MaxStock-2,catchBank=HuntState.MaxStock-1};
            ref var w=ref state.tide.storm;
            Check(w.Valid() && !w.Begin(0) && !w.Begin(4) && w.Begin(3) && !w.Begin(2),"Storm start");
            for(int i=0;i<Watch.Warning;i++)
            {
                Check(w.Power==0 && w.ETA>0 && w.Surface(41)==TideGrid.Ocean(41),"Too little warning");
                w.Advance();
            }
            for(int i=0;i<38;i++)w.Advance();
            float start=w.Surface(4);
            Check(w.Power>0 && w.Power<1 && w.Break() && !w.Break() && w.Valid() &&
                Abs(start-w.Surface(4))<.000001f,"Discontinuous early retreat");
            while(w.tick<Watch.End)
            {
                float power=w.Power;
                w.Advance();
                Check(w.Power<=power,"Surge resumed");
            }
            Check(w.Settle(state) && w.Valid() && !w.Settle(state) && !w.Begin(2) && w.grade==0,"Aborted receipt");
            for(int i=0;i<Watch.Rest;i++)w.Advance();
            Check(w.Begin(2),"Cooldown stuck");
            w.bell=true;
            while(w.tick<Watch.End)
            {
                w.Advance();
                if(w.AtCrest && w.tick%Watch.Hz==0){w.basins++;w.berths++;w.pens++;}
            }
            Check(w.Settle(state) && w.grade==3 && !w.Settle(state) && state.wood==HuntState.MaxStock &&
                state.catchBank==HuntState.MaxStock && state.catchLot.copper==1 && w.timber==2 && w.fish==1 &&
                w.Valid(),"Stock cap or duplicate");
            var corrupt=w;corrupt.serial++;
            Check(!corrupt.Valid(),"Receipt replay");
            corrupt=w;corrupt.pens++;
            Check(!corrupt.Valid(),"Fabricated survey");
            corrupt=w;corrupt.cut=Watch.Fall;
            Check(!corrupt.Valid(),"Invalid falling envelope");
            corrupt=w;corrupt.nets=1;
            Check(!corrupt.Valid(),"Damage after successful recall");
            var clear=default(Watch);
            Check(clear.Begin(1) && clear.Break() && clear.Diverted && clear.Valid(),"Early storm diversion");
            while(clear.tick<Watch.End)
            {
                clear.Advance();
                Check(clear.Power==0 && clear.Surface(22)==TideGrid.Ocean(22),"Rising after cancellation");
            }
            Check(clear.Settle(state) && clear.grade==0 && clear.timber==0 && clear.Valid(),"Cancellation gift");
            Debug.Log("RUNE_SURGE_LEDGER levels=3 cool=240 warning=84 abort=2 cap=1 corrupt=4");
        }

        // Synthetic inlet, no authored level or camera. Test the shipping solver,
        // including its own rasterisation, mm encoder and dynamic gate apertures.
        static void StormInlets()
        {
            StormReceipts();
            var origin=new Vector2(5.26f,-3.13f);
            var run=System.Diagnostics.Stopwatch.StartNew();
            int samples=0;
            int[] angles={0,17,26,39,45,56,69,75,84,89};
            for(int n=0;n<angles.Length;n++)
            {
                float Bed(Vector2 p)
                {
                    var local=(p-origin).Turn(-angles[n]);
                    if(Max(Abs(local.x),Abs(local.y))>=3.41f)return -2.1f;
                    if(n==9)return .61f;
                    if(n==1 && local.x>1.3f)return .59f;
                    return -.49f-.11f*(n%3)+.04f*local.y;
                }
                var state=new TideState{clock=6};
                int notch=n switch {4=>1,5=>2,6=>3,7=>1,8=>3,_=>0};
                for(int i=0;i<8;i++)
                {
                    var w=new Wharf{id=i+1,yaw=angles[n]+i/2*90,lift=1,type=Dam};
                    w.at=origin+w.Forward*4+w.Axis*(i%2==0?2:-2);
                    if(i==0)
                    {
                        w.type=n switch {2=>Weir,3=>Dam,7 or 8=>ChainGate,_=>Gate};
                        if(n==2 || n==3)w.lift=0;
                        w.open=notch>0;
                        w.notch=notch;
                        w.aperture=w.Goal;
                    }
                    state.works.Add(w);
                }
                state.next=9;
                var grid=new TideGrid(Bed,state);
                Check(state.storm.Begin(3),"Failed to summon crest");
                state.storm.tick=Watch.Warning;
                grid.Rebuild(state);
                float initial=grid.Level(origin),before=Volume(),atPeak=0,memory=0;
                for(int tick=Watch.Warning+1;tick<=Watch.End;tick++)
                {
                    grid.Advance(state);samples++;
                    if(tick!=Watch.Fall-1)continue;
                    atPeak=grid.Level(origin);
                    Check(grid.Sea>.92f && grid.Sea<=.951f && state.storm.Power==1,"Bad sea crest");
                    if(n!=9)Check(grid.Inside(origin)==(n<2),"Unexpected overtopping "+n);
                    state.levels=grid.Pack();
                    var read=new TideGrid(Bed,state);
                    for(int i=0;i<TideGrid.Count;i++)
                    {
                        memory=Max(memory,Abs(grid.level[i]-read.level[i]));
                        float floor=Bed(TideGrid.At(i));
                        Check(grid.level[i]>=floor-.00001f && grid.level[i]<=Max(floor,Watch.Limit)+.00001f,"Flux bounds");
                    }
                    Check(memory<=.00051f && read.Pack()==state.levels,"Millimetre snapshot "+memory);
                    if(n!=0)continue;
                    bool rejected=false;
                    try{read.Read(new TideState{levels=state.levels});}catch(FormatException){rejected=true;}
                    Check(rejected,"Overfull calm save");
                }
                float flowing=grid.Level(origin);
                Check(state.storm.Settle(new HuntState{tide=state}),"Unsettled synthetic coast");
                for(int i=0;i<8*Watch.Hz;i++){grid.Advance(state);samples++;}
                float end=grid.Level(origin);
                Debug.Log($"RUNE_SURGE_INLET set={n} yaw={angles[n]} gate={state.works[0].type} notch={notch} start={initial:F3} crest={atPeak:F3} ebb={flowing:F3} held={end:F3} sea={grid.Sea:F3} error_mm={memory*1000:F3} dV={Volume()-before:F4}");
                if(n<2)Check(grid.Inside(origin) && Abs(end-initial)<.001f && Abs(Volume()-before)<.03f,"Sealed volume "+n);
                if(n==9)Check(grid.Depth(origin)==0 && Abs(Volume()-before)<.00001f,"Dry island");
                if(n>=2 && n<=8)Check(atPeak>initial+.15f,"No incoming flood "+n);
                if(n==2)Check(end<.22f && end>=.079f,"Spillway retention");
                if(n==3)Check(end>.78f && end<.85f,"Berm retention");
                if(n==4)Check(end>.365f && end<.53f,"First notch retention");
                if(n>=5 && n<=8)Check(end<.29f,"Water trapped "+n);

                float Volume()
                {
                    float sum=0;
                    for(int i=0;i<TideGrid.Count;i++)
                    {
                        var p=TideGrid.At(i);
                        var at=(p-origin).Turn(-angles[n]);
                        if(Max(Abs(at.x),Abs(at.y))<3.2f)sum+=grid.Depth(p);
                    }
                    return sum;
                }
            }
            Debug.Log($"RUNE_SURGE_INLETS cases={angles.Length} ticks={samples} total_ms={run.ElapsedMilliseconds}");
        }
    }
}
