using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntSky()
        {
            Tap("hunt");hunt.Select(4,4,3);hunt.Begin(false,false,false);
            yield return Wait(14);
            var sky=hunt.Weather;
            var dock=hunt.Harbour;
            var s=hunt.State;
            Check(!sky.Visible && !dock.Ringing && dock.Spread==0 && Abs(dock.FlightHeight)<.005f,"Morning perch");
            yield return WalkTo(-1.92f,16.16f);
            hunt.CameraYaw=-43;hunt.CameraPitch=10;
            yield return Still("01-lift",7);
            float highest=0,spread=0;
            for(int j=0;j<218;j++)
            {
                highest=Max(highest,dock.FlightHeight);
                spread=Max(spread,dock.Spread);
                yield return Wait(1);
                if(j==40)
                {
                    hunt.CameraYaw=-7;hunt.CameraPitch=-18;
                    yield return Still("02-flight",4);
                }
            }
            yield return WalkTo(-.12f,15);
            yield return Wait(233);
            Check(highest>6 && spread>.99f && dock.FlightHeight<.004f,"Bird did not return "+highest+" spread="+spread);
            yield return WalkTo(-8,16);
            yield return Design(Part(Pier,-8,20));
            yield return Design(Part(OakFloor,-12,23));
            yield return Design(Part(OakWindow,-14,23,270));
            yield return Design(Part(OakPanel,-10,23,90));
            yield return Design(Part(Gable,-12,23,0,1));
            hunt.CameraPitch=19;hunt.CameraYaw=162;
            Debug.Log("RUNE_FIXTURE advance the world clock between weather samples");
            s.time=966;
            yield return Still("03-crosswind",19);
            var before=sky.Wind;
            s.time=980;
            yield return Wait(76);
            Check(sky.Visible && sky.Spawned>1600 && sky.Intensity>.95f && !sky.Roof,
               $"Clear air rain={sky.Visible} n={sky.Spawned} roof={sky.Roof} wind={sky.Wind}");
            yield return Still("04-shower",12);
            hunt.CameraYaw=-23;hunt.CameraPitch=11;
            yield return Wait(36);
            yield return Still("05-water",16);
            yield return WalkTo(-12,16);
            float y=s.tide.works[1].datum*.01f+.05f;
            hunt.Warp(0,new Vector3(-12,y,23));
            yield return Still("06-inside",22);
            Check(hunt.Weather.Roof,"Roof missed");
            s.time=1017;
            yield return Wait(17);
            float after=sky.Intensity;
            Check(after<.53f && sky.Moisture>.93f,"Rain did not ease");
            yield return AtCoast(-8,16,162);
            s.time=1023;
            yield return Still("07-drying",62);
            float damp=sky.Moisture;
            Check(!sky.Visible && damp>.91f,"No dampness after precipitation");
            s.time=1102;
            yield return Still("08-dry",12);
            Check(!sky.Visible && sky.Moisture<.001f && sky.Soil>25 && sky.Tidal>25 && sky.Stone>25 && sky.Boards>5,
                $"Incomplete material hits {sky.Stone}:{sky.Soil}:{sky.Tidal}:{sky.Boards}");
            Check((sky.Wind-before).sqrMagnitude>.073f,"No gusts");
            Debug.Log($"RUNE_SKY_OK lift={highest:F3} wet={damp:F3} fading={after:F3} samples={sky.Spawned} soil={sky.Soil} stone={sky.Stone} wood={sky.Boards} wetHits={sky.Tidal} roof=1");
        }
    }
}
