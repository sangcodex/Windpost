using System;
using System.Collections;
using System.Diagnostics;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.Profiling;
using Debug=UnityEngine.Debug;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntMeter()
        {
            Time.captureFramerate=0;
            Tap("hunt");
            hunt.Begin(false,false,false);
            QualitySettings.vSyncCount=0;
            Application.targetFrameRate=-1;
            yield return Slice("quay");
            hunt.Warp(0,new Vector3(0,420.05f,5.6f));
            yield return Slice("hall");
            hunt.Warp(0,new Vector3(-9,1.26f,11.22f));
            hunt.CameraYaw=157;
            yield return Slice("practice");
            hunt.Warp(0,new Vector3(6,1.3f,16));
            hunt.State.wood=900;
            hunt.State.time=302;
            hunt.CameraYaw=0;hunt.ViewBuild=true;
            for(int y=0;y<7;y++)
            for(int x=0;x<12;x++)
            {
                hunt.Driven=BuildAt(3,x*4-18,y*2+21);
                yield return Wait(1);
            }
            Check(hunt.State.tide.works.Count>=54,"Storm test layout");
            yield return Slice("rain");
            yield return Still("storm");
            lighting.SetQuality(0);
            prefs.quality=0;
            QualitySettings.vSyncCount=0;
            Application.targetFrameRate=-1;
            yield return Slice("rain-low");
            yield return Still("low");
        }

        IEnumerator Slice(string name)
        {
            yield return Wait(65);
            using var calls=ProfilerRecorder.StartNew(ProfilerCategory.Render,"Draw Calls Count");
            using var tris=ProfilerRecorder.StartNew(ProfilerCategory.Render,"Triangles Count");
            using var gc=ProfilerRecorder.StartNew(ProfilerCategory.Memory,"GC Allocated In Frame");
            using var physics=ProfilerRecorder.StartNew(ProfilerCategory.Physics,"Physics.Simulate");
            const int frames=300;
            double[] times=new double[frames];
            var frame=new WaitForEndOfFrame();
            long allocated=GC.GetAllocatedBytesForCurrentThread();
            long last=Stopwatch.GetTimestamp();
            double total=0;
            long draws=0,triangles=0,allocations=0,simulate=0;
            int renders=0,memSamples=0,physicsSamples=0;
            int collections=GC.CollectionCount(0);
            long Sample(ProfilerRecorder r)=>r.Valid && r.Count>0?r.LastValue:-1;
            for(int n=0;n<frames;n++)
            {
                if(name=="practice" && n%38==0)hunt.Driven=new HuntInput{yaw=180,attack=true};
                hunt.CameraYaw+=.045f;
                yield return frame;
                long now=Stopwatch.GetTimestamp();
                times[n]=(now-last)*1000.0/Stopwatch.Frequency;
                total+=times[n];last=now;
                long draw=Sample(calls),tri=Sample(tris),bytesInFrame=Sample(gc),sim=Sample(physics);
                if(draw>0 && tri>0){draws+=draw;triangles+=tri;renders++;}
                if(bytesInFrame>=0){allocations+=bytesInFrame;memSamples++;}
                if(sim>0){simulate+=sim;physicsSamples++;}
                proofFrames++;
            }
            long bytes=(GC.GetAllocatedBytesForCurrentThread()-allocated)/frames;
            Array.Sort(times);
            long Average(long sum,int count)=>count==0?-1:sum/count;
            Debug.Log($"HUNT_METER name={name} n={frames} fps={1000*frames/total:F1} median_ms={times[150]:F2} p95_ms={times[285]:F2} p99_ms={times[297]:F2} heap_mb={Profiler.GetMonoUsedSizeLong()/1048576} memory_mb={Profiler.GetTotalAllocatedMemoryLong()/1048576} thread_bytes={bytes} render_n={renders} draw={Average(draws,renders)} triangles={Average(triangles,renders)} frame_gc={Average(allocations,memSamples)} collections={GC.CollectionCount(0)-collections} physics_n={physicsSamples} physics_ns={Average(simulate,physicsSamples)} pieces={hunt.State.tide.works.Count}");
        }
    }
}
