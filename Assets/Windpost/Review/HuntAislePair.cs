using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator PairAisle()
        {
            bool guest=Has("--hunt-guest-aisle");
            yield return PairOpen("aisle",guest);
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE Watch from the kitchen as the second guest comes towards the porter.");
                var s=hunt.State;
                for(int j=1;j<=5;j++)hunt.Story(j);
                s.fight.enemies[0].hp=0;
                hunt.Warp(0,new Vector3(-6.03f,420.048f,2));
                hunt.Warp(1,new Vector3(-5.538f,420.048f,3.832f));
                s.keep.supper.Call(s.time);
            }
            var k=hunt.Keep;
            float Day()=>hunt.State.time-hunt.State.keep.supper.call;
            yield return Until("called",()=>hunt.State.keep.supper.called && Passenger.pos.y>419 && Navigator.pos.y>419);
            hunt.CameraYaw=guest?-147:-61;
            hunt.CameraPitch=25;
            float blade=3,trayWall=3,trayBody=3,holders=3;
            int sample=0;
            bool shot=false;
            yield return Until("lift bowl",()=>Day()>1.124f);
            while(Day()<3.369f)
            {
                var tray=k.ServingTray;
                var a=k.Runner.root.position;
                if(guest)hunt.Driven=new HuntInput{move=Passenger.pos.z>.923f?Vector2.down:Vector2.zero,stroll=true};
                foreach(var h in hunt.State.players)
                {
                    if(a.z>1.384f && a.z<2.657f)
                    {
                        sample++;
                        holders=Min(holders,(a-h.pos).Flat().magnitude-.554f);
                    }
                    if(tray.position.z<1.268f || tray.position.z>2.956f || Abs(tray.position.y-420)>.1f+1.24f)continue;
                    var p=tray.InverseTransformPoint(h.pos.Flat().Up(tray.position.y));
                    var d=new Vector2(Max(0,Abs(p.x)-.437f),Max(0,Abs(p.z)-.141f));
                    trayBody=Min(trayBody,d.magnitude-.247f);
                    for(int x=-1;x<=1;x+=2)for(int z=-1;z<=1;z+=2)
                    {
                        var corner=tray.TransformPoint(new Vector3(.437f*x,0,z*.14f));
                        if(corner.z<1.529f || corner.z>2.471f)continue;
                        trayWall=Min(trayWall,Min(-5.28f-corner.x,corner.x+7.5525f));
                    }
                }
                blade=Min(blade,(Passenger.pos-Navigator.pos).Flat().magnitude-.494f);
                if(!shot && tray.position.z>1.744f)
                {
                    shot=true;
                    yield return Still("01-pass",1);
                }
                else yield return Wait(1);
            }
            hunt.Driven=default;
            Debug.Log($"PAIR_PASS {hunt.Local} swept={sample} wall={trayWall:F4} tray={trayBody:F4} shoulders={holders:F4} spill={blade:F4} z={Passenger.pos.z:F3}");
            Check(sample>5 && trayWall>.015f && trayBody>.015f && holders>.016f && blade>=-.05f && Passenger.pos.z<1.568f,
                "Blocked meal route");
            yield return Until("plated",()=>k.Loaded && !k.AtTable);
            if(!guest)
            {
                yield return PairWalk(-6.082f,5.683f);
                yield return PairWalk(-9.566f,5.755f);
                yield return ActionAt();
            }
            yield return Until("lift",()=>hunt.State.stage==6 && hunt.State.keep.lift>0);
            if(guest)
            {
                yield return PairWalk(-5.733f,5.436f);
                yield return PairWalk(6.181f,5.399f);
                yield return PairWalk(6.08f,-2.362f);
            }
            else
            {
                yield return PairWalk(6.213f,5.876f);
                yield return PairWalk(6.049f,-.85f);
            }
            yield return ActionAt();
            yield return Until("two seats",()=>Navigator.rest==Resting.Seated && Passenger.rest==Resting.Seated);
            yield return Until("two bowls",()=>hunt.State.keep.supper.board==3,27);
            yield return Still("02-meal",12);
            hunt.Driven=new HuntInput{heal=true};
            if(!guest)
            {
                yield return Until("leave full portions",()=>Navigator.notice=="room.full" && Passenger.notice=="room.full");
                Check(hunt.State.keep.supper.board==3,"Wasted a meal at full health");
                yield return Wait(15);
                Debug.Log("PAIR_FIXTURE both guests hungry after the watch");
                Navigator.hp=Passenger.hp=42;
                hunt.Driven=new HuntInput{heal=true};
            }
            else
            {
                yield return Until("first helping",()=>hunt.State.keep.supper.board==2 && Passenger.hp>65 &&
                    Passenger.hp<80 && Passenger.notice=="room.bowl" && Passenger.hands<=0);
                hunt.Driven=new HuntInput{heal=true};
            }
            yield return Until("served all",()=>hunt.State.keep.supper.board==0);
            Check(Navigator.rest==Resting.Seated && Passenger.rest==Resting.Seated && Navigator.hp>80 && Passenger.hp>80 &&
                hunt.State.Valid(),"Seating or supper");
            Debug.Log($"PAIR_AISLE_OK seat={hunt.Local} gap={trayBody:F3} wall={trayWall:F3} guest={Passenger.pos:F3} host={Navigator.pos:F3}");
            yield return Wait(22);
        }
    }
}
