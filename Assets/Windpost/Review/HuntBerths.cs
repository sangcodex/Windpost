using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Roadstead;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator FerryShift(Vector2 at)
        {
            phase="draw alongside "+at;
            var water=hunt.Tides;
            for(int k=0;k<1650 && (water.Boat-at).sqrMagnitude>.0061f;k++)
            {
                var move=Vector2.ClampMagnitude((at-water.Boat)*5.66f,1);
                hunt.Driven=new HuntInput{move=move,stroll=true};
                yield return Wait(1);
            }
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(5);
            if((water.Boat-at).sqrMagnitude>.0144f)yield return Still("sideways");
            Check((water.Boat-at).sqrMagnitude<=.0144f,"Sideslip "+water.Boat+" to "+at);
        }

        IEnumerator HuntBerths()
        {
            yield return OutToSea();
            var s=hunt.State;
            var water=hunt.Tides;
            int timber=s.wood;
            bool grazed=false;
            int fish=0,disembarked=0;
            bool[] seen=new bool[6];
            yield return LaneTo(Berth(3)+.181f,8.67f);
            yield return Foot(BerthAt(3,.657f));
            hunt.CameraPitch=28;
            hunt.CameraYaw=-75;
            yield return ActionAt();
            Check(Traveler.boat,"Step back on");
            yield return Pilot(new Vector2(66.66f,water.Boat.y));
            int photo=0;
            for(int order=0;order<6;order++)
            {
                int j=order<4?3-order:order;
                float abeam=j<3?-2.65f:2.65f;
                if(order==0)
                {
                    yield return FerryShift(new Vector2(66.66f,BerthAt(j).z));
                    hunt.CameraYaw=90;
                    hunt.Driven=new HuntInput{move=Vector2.right};
                    yield return Wait(69);
                    hunt.Driven=new HuntInput{jump=true};
                    yield return Wait(11);
                    yield return Still("10-ram");
                    Check(water.Hull<100 && water.Boat.x<71.18f && water.Boat.x>69.7f,"Bow passed through "+water.Boat);
                    grazed=true;
                    yield return DockKey(Key.H,4,4);
                    Check(water.Hull<100 && s.wood==timber,"Repaired offshore");
                    yield return Pilot(new Vector2(66.66f,water.Boat.y));
                }
                foreach(float side in new[]{abeam,-abeam})
                {
                    var dock=BerthAt(j,side);
                    hunt.CameraYaw=side<0?69:119;
                    hunt.CameraPitch=(j%2==0?22:35);
                    yield return FerryShift(new Vector2(66.66f,dock.z));
                    fish=Max(fish,water.VisibleFish);
                    yield return Pilot(dock.Flat());
                    yield return Wait(10);
                    Check(water.Moored && water.Rowing<.04f && s.Valid(),"Unlatched "+j);
                    if(grazed)
                    {
                        int before=water.Hull;
                        yield return DockKey(Key.H);
                        Check(water.Hull==100 && s.wood==timber-2,"Repair at a public dock "+water.Hull);
                        yield return DockKey(Key.H);
                        Check(s.wood==timber-2,"Double repair");
                        grazed=false;
                        Debug.Log($"BERTH_HULL location={j} before={before} restored={water.Hull} wood={s.wood}");
                    }
                    yield return ActionAt();
                    yield return Wait(11);
                    if(!Traveler.boat && Wood(Traveler.pos.Flat(),-.23f))disembarked++;
                    float top=Traveler.pos.y-Deck;
                    Debug.Log($"BERTH_FEET berth={j+1} side={side:F2} y={top:F4} depth={water.BoatDepth:F3} tide={water.Ocean:F3} landing={Traveler.pos:F2} hull={water.Hull} tip={hunt.Prompt}");
                    if(side>0)yield return Still("11-landing-"+(++photo));
                    Check(Traveler.ground && Abs(top)<.024f && !Traveler.boat && !Traveler.swimming &&
                        Wood(Traveler.pos.Flat(),-.23f) && water.Hull==100,"Missed "+j+" "+side);
                    seen[j]=true;
                    yield return ActionAt();
                    Check(Traveler.boat,"Failed to board "+j+" "+Traveler.pos);
                    yield return Pilot(new Vector2(66.66f,water.Boat.y));
                }
            }
            hunt.CameraYaw=90;hunt.CameraPitch=37;
            yield return Pilot(new Vector2(62,water.Boat.y));
            yield return ActionAt();
            yield return Wait(28);
            var start=Traveler.pos;
            Check(Traveler.swimming && !Traveler.boat,"No open sea");
            hunt.Driven=new HuntInput{move=Vector2.left};
            yield return Wait(33);
            hunt.Driven=default;
            yield return Still("12-offshore");
            float way=(Traveler.pos-start).magnitude;
            Check(Traveler.swimming && way>1.39f && hunt.State.Valid(),"Stuck at sea "+way);
            hunt.Driven=new HuntInput{move=Vector2.right};
            for(int k=0;k<80 && (Traveler.pos.Flat()-water.Boat).magnitude>1.46f;k++)yield return Wait(1);
            hunt.Driven=default;
            yield return Wait(5);
            yield return DockKey(Key.E);
            foreach(bool tied in seen)Check(tied,"Missing berth");
            Check(Traveler.boat && fish>1 && water.Hull==100 && disembarked==12,"Missing marine life "+fish);
            Debug.Log($"RUNE_BERTHS_OK visits={disembarked} hull={water.Hull} offshore={fish} swam={way:F3} home={water.Boat:F2}");
        }
    }
}
