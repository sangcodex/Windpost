using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;
using Watch=Windpost.StormWatch;

namespace Windpost
{
    public sealed partial class BayGame
    {
        static WorksInput Raised(Works kind,int x,int z)
        {
            var command=Part(kind,x,z);
            command.lift=1;
            return command;
        }

        IEnumerator WaitCrest(int step)
        {
            phase="watch "+step;
            for(int n=0;n<6000 && VoyageCoast.storm.tick<step;n++)yield return Wait(1);
            Check(VoyageCoast.storm.tick>=step && hunt.State.Valid(),"Storm stopped at "+VoyageCoast.storm.tick);
        }

        IEnumerator HuntStormTide()
        {
            StormInlets();
            StormExchange();
            yield return DockSession();
            BeforeStormFormat();
            yield return StormShelter();
            yield return DockSession();
            yield return StormOpenWater();
            foreach(bool rung in new[]{false,true})
            {
                yield return DockSession();
                yield return StormNet(rung);
            }
            yield return DockSession();
            yield return StormForecastProof();
            yield return DockSession();
            yield return StormDistrict();
            Debug.Log("RUNE_STORMTIDE_OK coasts=10 alarm=1 save=1 legacy=1 rollback=1 pump=1 sailing=1 trade=1 rain=1 capture=2");
        }

        HuntArchive StormTestBook()
        {
            Check(Trial && Has("--hunt-stormtide"),"Isolated archive only");
            return new HuntArchive(Path.Combine(proofDir,"TestShelf",System.Guid.NewGuid().ToString("N")));
        }

        void BeforeStormFormat()
        {
            using var book=StormTestBook();
            book.Acquire();
            book.Write(hunt.State);
            var text=File.ReadAllText(book.FileName);
            var field="\"storm\":"+JsonUtility.ToJson(default(StormWatch));
            Check(text.Contains(field),"Calm state missing");
            string older=text.Replace(field+",","").Replace(","+field,"");
            Check(!older.Contains(field),"Field removal");
            File.WriteAllText(book.FileName,older);
            var legacy=book.Load(hunt.World.field.Ground);
            Check(!book.Recovered && legacy.tide.storm.serial==0 && legacy.Valid() &&
                legacy.tide.levels==VoyageCoast.levels,"Missing-field compatibility");
            Debug.Log("RUNE_SURGE_LEGACY fixture=missing-field bytes="+(text.Length-older.Length));
        }

        void StormRollback()
        {
            var state=hunt.State;
            using var book=StormTestBook();
            book.Acquire();
            book.Write(state);
            book.Write(state);
            var text=File.ReadAllText(book.FileName);
            string good=JsonUtility.ToJson(state.tide.storm);
            var broken=state.tide.storm;
            broken.settled=broken.serial+1;
            Check(text.Contains(good),"Missing storm record");
            File.WriteAllText(book.FileName,text.Replace(good,JsonUtility.ToJson(broken)));
            var recovered=book.Load(hunt.World.field.Ground);
            Check(book.Recovered && recovered.Valid() && recovered.tide.storm.tick==VoyageCoast.storm.tick &&
                recovered.tide.levels==VoyageCoast.levels && recovered.wood==state.wood &&
                recovered.catchBank==state.catchBank,"Bad storm fallback");
            Debug.Log($"RUNE_SURGE_ARCHIVE serial={broken.serial} tick={broken.tick} rle={VoyageCoast.levels.Length} bytes={text.Length} backup=1");
        }

        IEnumerator StormMeter(string place)
        {
            // Warm the weather and reflections, then start both samples at the
            // same sun angle and scheduled rainfall.
            hunt.State.time=303;
            hunt.CameraYaw=-7;hunt.CameraPitch=18;
            yield return Wait(120);
            hunt.State.time=307;
            Time.captureFramerate=0;
            yield return Slice(place);
            Time.captureFramerate=30;
            hunt.CameraYaw=0;
            var copy=JsonUtility.FromJson<TideState>(JsonUtility.ToJson(VoyageCoast));
            var solver=new TideGrid(hunt.World.field.Ground,copy);
            var timer=System.Diagnostics.Stopwatch.StartNew();
            for(int i=0;i<72;i++)solver.Advance(copy);
            timer.Stop();
            Debug.Log($"RUNE_SURGE_BENCH site={place} cells={solver.MovingCells} step_ms={timer.Elapsed.TotalMilliseconds/72:F3} resolution={Screen.width}x{Screen.height} gpu={SystemInfo.graphicsDeviceName} engine={Application.unityVersion} level={prefs.quality}");
        }

        IEnumerator StormShelter()
        {
            var water=hunt.Tides;
            yield return Design(Raised(Dam,6,24));
            yield return Design(Raised(Gate,10,24));
            yield return Design(Part(Pier,6,20));
            yield return Design(Part(HarborBell,9,16));
            yield return WalkTo(6,16);
            yield return WalkTo(6,17.35f);
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(4);
            var pier=VoyageCoast.works[2];
            Check(Traveler.fish==2 && water.Sealed && water.Docked,"Stocking the west pier "+Traveler.notice);
            CrewOrder(new WorksInput{command=10,at=pier.at});
            yield return Wait(6);
            Check(Traveler.fish==1 && pier.stocked && water.HarborGrade()==3,"Protected nursery");
            int timber=hunt.State.wood;
            float held=water.PoolLevel;
            yield return StormMeter("surge-before");
            yield return Design(Part(Lantern,12,16));
            Check(!water.SummonStorm(4) && water.SummonStorm(3) && !water.SummonStorm(2) &&
                !water.SignalStorm(-1) && !water.SignalStorm(1) && !water.SignalStorm(0) &&
                water.StormETA==84 && water.StormPower==0,"Unqualified signal");
            yield return Still("01-warning",8);
            yield return Design(new WorksInput{command=4});
            Check(hunt.State.wood==timber && VoyageCoast.works.Count==4,"Alert broke build undo");
            yield return WalkTo(7.42f,16);
            yield return ActionAt();
            Check(water.StormSignaled && !water.SignalStorm(0) && Traveler.recorded,"Bell "+Traveler.notice+" "+hunt.Prompt);
            yield return WalkTo(6,16);
            yield return WalkTo(6,17.35f);
            PlugIn();
            yield return Stroke(Key.G);
            yield return Stroke(Key.B);
            yield return Stroke(Key.RightBracket);
            yield return Still("02-forecast",10);
            yield return Stroke(Key.B);
            Unplug();
            Check(!VoyageCoast.freight.Present && hunt.State.wood==timber,"Repeated signal");
            yield return WaitCrest(Watch.Warning-2);
            Check(water.StormPower==0 && water.StormETA>0 && pier.growth==1,"Unsafe warning interval");
            float predicted=water.ForecastOcean(1);
            int sample=VoyageCoast.storm.tick;
            yield return WaitCrest(sample+Watch.Hz);
            Check(Abs(water.Ocean-predicted)<.0001f && water.ForecastOcean(float.NaN)==water.Ocean,
                "Wrong swell prediction");
            yield return WaitCrest(Watch.Crest+4);
            Check(water.StormPower==1 && water.StormETA==0,"Missing crest");
            yield return StormMeter("surge-peak");
            yield return WaitCrest(Watch.Blow+2);
            Debug.Log($"RUNE_SURGE_FARM initial={held:F4} now={water.PoolLevel:F4} sea={water.Ocean:F4} enclosed={water.Sealed} pens={VoyageCoast.storm.pens} fish={water.VisibleFish} room={water.FishRoom:F3}");
            Check(water.Sealed && water.HarborGrade()==3 && Abs(water.PoolLevel-held)<.001f &&
                water.Ocean>.91f && water.Leeway(water.Boat)==Vector2.zero && water.FishRoom>0,"Breach");
            yield return Still("03-shield",6);
            hunt.Driven=new HuntInput{net=true};
            yield return Wait(4);
            Check(Traveler.fish==4 && pier.growth<.1f && pier.stocked,"Sheltered net");
            int tick=VoyageCoast.storm.tick;
            Check(hunt.Save(),"Save crest");
            yield return DockSession(true);
            water=hunt.Tides;
            Check(VoyageCoast.storm.tick>=tick && VoyageCoast.storm.tick<tick+10 &&
                water.StormSignaled && Abs(water.PoolLevel-held)<.001f && Traveler.fish==4,"Reload crest");
            StormRollback();
            yield return WaitCrest(Watch.End);
            var token=VoyageCoast.storm;
            Debug.Log($"RUNE_SURGE_REWARD samples={token.sampled} basins={token.basins} piers={token.berths} pens={token.pens} grade={token.grade} wood={token.timber} fish={token.fish}");
            Check(!water.IsStorm && !water.SummonStorm(1) && water.StormRating==3 && token.pens==22 &&
                hunt.State.wood==timber+5 && hunt.State.catchBank==2 && hunt.State.catchLot.copper==2 &&
                hunt.Save(),"Guard award");
            yield return Still("04-receipt",9);
            yield return DockSession(true);
            Check(!hunt.Tides.IsStorm && !hunt.Tides.SummonStorm(3) && hunt.State.wood==timber+5 &&
                hunt.State.catchBank==2 && VoyageCoast.storm.serial==1,"Replay receipt");
            StormRollback();
            yield return Design(Part(WatchClock,12,16));
            yield return WalkTo(6,14.5f);
            yield return WalkTo(12,14.5f);
            Check(hunt.Prompt==hunt.T("storm.record",hunt.T("storm.grade3"),5,2),"Log "+hunt.Prompt);
            yield return ActionAt();
            Check(Traveler.notice=="home.low" || Traveler.notice=="home.high","Clock interaction lost");
        }

        IEnumerator StormForecastProof()
        {
            var water=hunt.Tides;
            Check(water.ConfigureStormRain(2,8) && !water.ConfigureStormRain(-1) &&
                !water.ConfigureStormRain(3,float.NaN),"Invalid configuration");
            Debug.Log("RUNE_FIXTURE completed chapter and weather clock for automatic storm");
            hunt.State.time=301;
            yield return Wait(258);
            Check(!water.IsStorm,"Rain before chapter ten");
            hunt.State.stage=10;
            yield return Wait(130);
            Check(VoyageCoast.storm.rain>24 && !water.IsStorm,"Rain counter");
            hunt.State.time=342;
            yield return Wait(8);
            Check(VoyageCoast.storm.rain==0,"Broken shower");
            hunt.State.time=642;
            yield return Wait(252);
            Check(water.IsStorm && water.StormETA>82 && water.StormPeak==.75f,"Rain signal "+water.StormETA);
            Check(water.ConfigureStormRain(0),"Stop automatic storms");
            yield return WaitCrest(Watch.Warning+75);
            float sea=water.Ocean,wind=water.StormPower;
            Check(wind>.3f && water.BreakStorm() && !water.BreakStorm() && water.Ocean==sea &&
                Abs(wind-water.StormPower)<.0001f,"Ebb discontinuity");
            yield return Wait(115);
            Check(water.StormPower<wind && water.StormPower>0 && hunt.Save(),"Early ebb");
            yield return DockSession(true);
            yield return WaitCrest(Watch.End);
            Check(!hunt.Tides.IsStorm && VoyageCoast.storm.broken && hunt.Tides.StormRating==0 &&
                VoyageCoast.storm.sampled==0 && hunt.State.wood==80,"Early ebb on disk");
            Debug.Log($"RUNE_SURGE_RAIN reset=1 level=2 broken=1 before={sea:F3} release={wind:F3} end={hunt.Tides.Ocean:F3}");
        }
    }
}
