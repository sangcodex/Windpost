using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntSurvey()
        {
            Tap("hunt");
            hunt.Select(0,4,0);
            hunt.Begin(false,false,false);
            yield return Wait(18);
            var s=hunt.State;
            var a=new Vector2(3,19);
            var b=new Vector2(13,25);
            var c=new Vector2(-8,21);
            var target=new Vector2(20,-6);
            Survey Mine()=>hunt.State.keep.Plan(0);
            PlugIn();
            yield return Stroke(Key.P);
            Check(hunt.CompassOpen,"Lost chart input");
            yield return PointMouse(hunt.ChartPixel(target),true);
            Check(Mine().marks==0,"Forged chart");
            yield return Stroke(Key.Escape);
            Check(!hunt.CompassOpen,"Close chart");
            Unplug();
            Debug.Log("RUNE_FIXTURE receipt collected to check survey routes");
            s.stage=3;s.fight.enemies[0].hp=0;
            yield return PlaceAt(0,6,24);
            yield return PlaceAt(1,10,24);
            yield return PlaceAt(2,6,20);
            yield return WalkTo(0,4.44f);
            yield return ActionAt(4);
            yield return WalkTo(0,2.13f,420);
            yield return ActionAt();
            PlugIn();
            yield return Stroke(Key.P);
            yield return PointMouse(hunt.ChartPixel(target),true);
            Check(s.markOwner==0 && s.marker.Flat()==target && Mine().marks==1,"Shared map "+s.marker);
            yield return Stroke(Key.Digit2);
            yield return PointMouse(hunt.ChartPixel(c),true);
            yield return Still("01-port");
            Check(Mine().At(1)==c,"Berth pin");
            yield return Stroke(Key.Digit3);
            yield return PointMouse(hunt.ChartPixel(new Vector2(-14,-15)),true);
            yield return Stroke(Key.Backspace);
            Check(Mine().marks==3 && s.markOwner==-1,"Erase local pin");
            yield return Stroke(Key.Digit4);
            yield return PointMouse(hunt.ChartPixel(a),true);
            Check(hunt.Plotting,"First corner");
            yield return PointMouse(hunt.ChartPixel(b),false);
            yield return Still("02-survey");
            yield return PointMouse(hunt.ChartPixel(a),true,MouseButton.Right);
            Check(!hunt.Plotting && Mine().marks==3,"Cancel survey");
            yield return PointMouse(hunt.ChartPixel(a),true);
            yield return PointMouse(hunt.ChartPixel(a+Vector2.up),true);
            Check(hunt.Plotting && Mine().marks==3,"Too small");
            yield return PointMouse(hunt.ChartPixel(b),true);
            Check(!hunt.Plotting && Mine().marks==11 && Mine().revision==5 && Mine().At(3)==(a+b)*.5f,"Outline accepted "+Mine().marks);
            yield return Still("03-chart");
            yield return Stroke(Key.P);
            Unplug();
            yield return WalkTo(0,7.57f,420);
            yield return ActionAt();
            yield return WalkTo(0,14);
            yield return WalkTo(7.51f,16);
            hunt.CameraYaw=0;
            hunt.Driven=new HuntInput{stroke=new ChartStroke{set=true,id=3,erase=true,revision=5}};
            yield return Wait(6);
            Check(Mine().marks==11 && Traveler.notice=="chart.desk","Remote land claim");
            hunt.Driven=new HuntInput{stroke=new ChartStroke{set=true,id=0,erase=true,revision=4}};
            yield return Wait(6);
            Check(Mine().marks==11 && Traveler.notice=="chart.stale","Stale ink");
            PlugIn();
            yield return Stroke(Key.B);
            yield return PointMouse(new Vector2(Screen.width*.53f,Screen.height*.57f));
            yield return Still("04-coast");
            Check(hunt.Tides.Building && hunt.Tides.Ranges==1,"No survey");
            yield return Stroke(Key.B);
            Unplug();
            Check(hunt.Save(),"Keep plans");
            hunt.Leave();yield return Wait(10);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(9);
            PlugIn();yield return Stroke(Key.P);
            yield return PointMouse(hunt.ChartPixel(new Vector2(31,26)));
            yield return Still("05-copy");
            Check(Mine().marks==11 && Mine().opposite==b && Mine().port==c &&
                Mine().search==target && hunt.State.keep.partner.marks==0 && hunt.State.Valid(),"Restore personal chart");
            yield return Stroke(Key.Escape);Unplug();
            Debug.Log($"RUNE_CHART_OK marks={Mine().marks} revision={Mine().revision} area=60 corners={a}/{b} reloaded=1");
        }
    }
}
