using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntChartPair()
        {
            bool guest=Has("--hunt-guest-survey");
            yield return PairOpen("survey",guest);
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE Letter in hand, visiting a working harbour");
                hunt.State.fight.enemies[0].hp=0;
                hunt.State.stage=3;
            }
            yield return Until("letter in hand",()=>hunt.State.stage==3);
            yield return PairWalk(guest?.76f:-.56f,4.6f);
            yield return ActionAt();
            yield return Until("toward table",()=>Navigator.pos.y>419 && Passenger.pos.y>419);
            // PairWalk stops inside a 0.33 m radius. Keep that entire circle
            // within the readiness boundary, even before the last host snapshot.
            yield return PairWalk(guest?.81f:-.81f,1.61f);
            yield return Until("both ready",()=>Passenger.pos.z<2.06f && Navigator.pos.z<2.06f);
            var a=guest?new Vector2(-14,18):new Vector2(3,18);
            var b=guest?new Vector2(-6,27):new Vector2(13,26);
            Survey Drawing(int n)=>hunt.State.keep.Plan(n);
            yield return Wait(13);PlugIn();yield return Wait(6);
            yield return Stroke(Key.P);
            yield return Wait(11);
            yield return Stroke(Key.Digit4);
            yield return PointMouse(hunt.ChartPixel(a),true);
            yield return PointMouse(hunt.ChartPixel(b),true);
            yield return Until("two outlines",()=>Drawing(0).Has(3) && Drawing(1).Has(3));
            yield return Stroke(guest?Key.Digit2:Key.Digit3);
            yield return PointMouse(hunt.ChartPixel(guest?new Vector2(-16,26):new Vector2(-15,-15)),true);
            yield return Until("independent marks",()=>Drawing(0).revision==2 && Drawing(1).revision==2);
            Check(Drawing(0).marks==12 && Drawing(1).marks==10 && Drawing(hunt.Local).corner==a,"Plan owner");
            yield return Still("01-plans",7);
            yield return Stroke(Key.P);
            Unplug();
            if(guest)
            {
                yield return PairWalk(3.25f,5.61f);
                yield return PairWalk(3.25f,7.62f);
                yield return Until("colleague outside",()=>Navigator.pos.y<2 && Navigator.pos.z>8.8f);
                PlugIn();yield return LeanThrough("02-friend");Unplug();
                hunt.Driven=new HuntInput{mark=true};
                yield return Until("seen through glass",()=>hunt.State.markOwner==0);
                yield return PairWalk(3.32f,5.7f);
                yield return PairWalk(.79f,5.66f);
                yield return PairWalk(.79f,7.61f);
                yield return ActionAt();
                yield return Until("guest leaves keep",()=>Passenger.pos.y<2);
            }
            else
            {
                yield return PairWalk(0,7.56f);
                yield return ActionAt();
                yield return PairWalk(2.64f,9.25f);
                yield return Until("partner on sill",()=>Passenger.pos.z>7 && hunt.State.markOwner==1 && hunt.State.marker.y>410);
                hunt.Driven=new HuntInput{mark=true};
            }
            yield return Until("crew home",()=>Passenger.pos.y<2);
            yield return PairWalk(0,14);
            yield return PairWalk(guest?-7.74f:7.51f,16);
            hunt.CameraYaw=0;
            PlugIn();
            yield return Stroke(Key.B);
            yield return Still("03-zones",17);
            Check(hunt.Tides.Building && hunt.Tides.Ranges==2,"Crew lines");
            yield return Stroke(Key.B);
            Unplug();
            yield return Wait(11);
            if(guest)
            {
                hunt.Link.Disconnect();
                yield return Until("fresh survey",()=>hunt.Link.Connected && Passenger.active && Drawing(0).revision==3,22);
                hunt.Driven=new HuntInput{mark=true};
            }
            else
            {
                yield return Until("partner left",()=>!Passenger.active);
                hunt.Driven=new HuntInput{stroke=new ChartStroke{set=true,id=2,revision=2,erase=true}};
                yield return Wait(8);
                Check(hunt.Save(),"Store chart");
                yield return Until("back on deck",()=>Passenger.active,19);
            }
            yield return Until("checked plans",()=>hunt.State.markOwner==1 && hunt.State.marker.y<4);
            Check(Drawing(0).marks==8 && Drawing(0).revision==3 && Drawing(1).marks==10 &&
                Drawing(1).port==new Vector2(-16,26) && Drawing(hunt.Local).corner==a &&
                hunt.State.wood==80 && hunt.State.Valid(),"Reloaded surveys");
            Debug.Log($"PAIR_CHART_OK seat={hunt.Local} regions=2 marks={Drawing(0).marks}/{Drawing(1).marks} revisions=3/2 port={Drawing(1).port} reconnect=1");
            if(!guest)yield return Wait(35);
        }
    }
}
