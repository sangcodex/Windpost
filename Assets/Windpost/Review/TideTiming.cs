using System;
using System.Collections;
using System.Diagnostics;
using UnityEngine;
using UnityEngine.Profiling;
using Debug=UnityEngine.Debug;

namespace Windpost
{
    public sealed partial class BayGame
    {
        // Enter after the desktop launch and the proof runner's initial 12 frames.
        IEnumerator TideTiming()
        {
            Check(Trial && Has("--measure") && Time.captureFramerate==0,"Timing requires the real frame clock");
            Check(hunt!=null && !hunt.Running && hunt.OpeningVisible && hunt.OpeningTime<6,"Opening already passed");
            var end=new WaitForEndOfFrame();
            var samples=new double[8192];
            var clock=Stopwatch.StartNew();
            const double milliseconds=1000.0;
            double scale=milliseconds/Stopwatch.Frequency;
            Debug.Log(FormattableString.Invariant($"TIDE_TIMING_START width={Screen.width} height={Screen.height} quality={lighting.Quality} warmup={proofFrames} capture={Time.captureFramerate} vsync={QualitySettings.vSyncCount} target={Application.targetFrameRate}"));

            IEnumerator Measure(string name,double duration,Action start=null,Cut move=Cut.Idle)
            {
                phase=name;
                int count=0,skipped=0,background=0;
                double elapsed=0,first=0,maximum=0;
                long allocated=0,peak=0;
                // Absorb sorting, logging and iterator setup before dispatching the real interaction.
                yield return end;
                proofFrames++;
                bool focused=Application.isFocused;
                bool suspended=Time.timeScale<=0;
                float opening=hunt.OpeningTime;
                int collections=GC.CollectionCount(0);
                long lastBytes=GC.GetAllocatedBytesForCurrentThread();
                long last=Stopwatch.GetTimestamp();
                start?.Invoke();
                Check(move==Cut.Idle || hunt.State.fight.duel[0].cut==move,"Preview action did not start");
                for(int i=0;i<samples.Length;i++)
                {
                    yield return end;
                    long now=Stopwatch.GetTimestamp();
                    long bytes=GC.GetAllocatedBytesForCurrentThread();
                    proofFrames++;
                    Check(clock.Elapsed.TotalSeconds<42,"Timing exceeded 42 seconds");
                    Check(!hunt.Running,"Timing entered the world");
                    bool focus=Application.isFocused;
                    bool paused=Time.timeScale<=0 || Time.deltaTime<=0;
                    // Keep genuine long frames, including shader compilation. A background launch
                    // is allowed and labelled. A focus change would invalidate a first-use sample.
                    if(paused || suspended || focused!=focus)
                    {
                        skipped++;
                        Check(start==null || i>0,"First-use frame interrupted");
                    }
                    else
                    {
                        if(!focus)background++;
                        double ms=(now-last)*scale;
                        long delta=bytes-lastBytes;
                        if(count==0)first=ms;
                        samples[count++]=ms;
                        elapsed+=ms;
                        maximum=Math.Max(maximum,ms);
                        allocated+=delta;
                        peak=Math.Max(peak,delta);
                    }
                    last=now;
                    lastBytes=bytes;
                    focused=focus;
                    suspended=paused;
                    if(duration==0?hunt.OpeningTime>=6:elapsed>=duration &&
                       (move==Cut.Idle || hunt.State.fight.duel[0].cut==Cut.Idle))break;
                }
                Check(count>0 && (duration==0?hunt.OpeningTime>=6:elapsed>=duration),"Timing sample budget exhausted");
                Check(move==Cut.Idle || hunt.State.fight.duel[0].cut==Cut.Idle,"Preview action did not finish");
                int gc=GC.CollectionCount(0)-collections;
                long heap=Profiler.GetMonoUsedSizeLong(),memory=Profiler.GetTotalAllocatedMemoryLong();
                Array.Sort(samples,0,count);
                double p95=samples[(count*95+99)/100-1];
                Debug.Log(FormattableString.Invariant($"TIDE_TIMING name={name} n={count} skipped={skipped} background_n={background} opening_from={opening:F3} sampled_ms={elapsed:F2} fps={1000*count/elapsed:F2} first_ms={first:F3} p95_ms={p95:F3} max_ms={maximum:F3} main_alloc_bytes={allocated} bytes_per_frame={allocated/count} max_frame_bytes={peak} collections={gc} heap_bytes={heap} unity_bytes={memory}"));
            }

            yield return Measure("opening",0);
            Check(hunt.OpeningVisible,"Menu missing after opening");
            yield return Measure("menu",1800);
            yield return Measure("selection",1200,()=>hunt.ChooseEntry(1));
            Check(!hunt.OpeningVisible,"Selection did not open");
            int appearance=Traveler.appearance==StarfallWardrobe.Lyssia?StarfallWardrobe.Evelyn:StarfallWardrobe.Lyssia;
            var look=StarfallWardrobe.Look(appearance);
            yield return Measure("switch",1200,()=>hunt.Select(look.Role,appearance,look.Weapon));
            Check(Traveler.appearance==appearance,"Hunter switch failed");
            yield return Measure("slash",1100,()=>hunt.PreviewAction(Cut.Slash),Cut.Slash);
            yield return Measure("cast",1400,()=>hunt.PreviewAction(Cut.Cast),Cut.Cast);
            Debug.Log("TIDE_TIMING_OK windows=6 appearance="+appearance+" entered=0");
        }
    }
}
