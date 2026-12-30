using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        internal static WorksInput Notch(Wharf w,int step)=>new WorksInput
        {command=17,target=w.id,at=w.at,basis=w.Setting,kind=step};

        IEnumerator HuntSailing()
        {
            Tap("hunt");hunt.Select(3,3,1);hunt.Begin(false,false,false);
            hunt.CameraYaw=0;
            yield return Wait(17);
            var t=VoyageCoast;
            var water=hunt.Tides;
            var h=Traveler;
            var rig=hunt.Bodies[0];
            yield return Design(Part(Dam,6,24));
            yield return Design(Part(Gate,10,24));
            yield return Design(Part(Pier,6,20));
            var lockLeaf=t.works[1];
            int money=hunt.State.wood;
            yield return WalkTo(6,16);
            yield return WalkTo(6,20,.68f);
            yield return Still("01-quay");
            PlugIn();
            yield return Stroke(Key.E);
            Check(h.boat && t.pilot==0 && !rig.Joint("Bag").gameObject.activeSelf,"Board "+h.notice);
            yield return HoldFor(28,Key.V,Key.D);
            yield return Stroke(Key.Space);
            Unplug();
            Check(Abs(water.Boat.x-9.61f)<.15f && t.heading==0,"Lateral manoeuvre "+water.Boat);
            yield return Design(Notch(lockLeaf,1));
            yield return Wait(16);
            hunt.Driven=new HuntInput{move=Vector2.up};
            yield return Wait(21);
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(2);
            int damaged=water.Hull;
            Debug.Log($"RUNE_SHIP obstruction={water.Boat} hull={damaged} moored={water.Moored} wear={lockLeaf.wear}");
            Check(damaged<100 && t.pilot==0 && water.Boat.y<22 && water.Moored,"Unsafe under a lowered lock");
            yield return Still("02-mend",6);
            hunt.Driven=new HuntInput{share=true};
            yield return Wait(3);
            Check(water.Hull==100 && hunt.State.wood==money-2,"Repair "+h.notice);
            hunt.Driven=new HuntInput{share=true};
            yield return Wait(3);
            Check(h.notice=="ship.intact" && hunt.State.wood==money-2,"Duplicate caulking");
            yield return Design(Notch(lockLeaf,2));
            yield return Wait(17);
            hunt.Driven=new HuntInput{move=Vector2.up};
            yield return Wait(24);
            hunt.Driven=default;
            Check(water.Boat.y<22 && lockLeaf.Setting==2,"Under-size lock pass");
            yield return Design(Notch(lockLeaf,3));
            yield return Wait(23);
            hunt.Driven=new HuntInput{move=Vector2.up};
            for(int f=0;f<47 && water.Boat.y<23.6f;f++)yield return Wait(1);
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(5);
            Check(Abs(water.Boat.y-24)<.72f,"Stalled passage "+water.Boat+" "+h.notice);
            yield return Design(Notch(lockLeaf,0),"works.obstructed");
            Check(lockLeaf.Goal==1 && lockLeaf.aperture==1 && !water.Sealed,"Guillotine");
            hunt.CameraYaw=163;hunt.CameraPitch=5;
            yield return Still("03-lock",8);
            var seat=water.Seat(true);
            float Hip()=>Abs(seat.InverseTransformPoint(rig.Joint("Body").position).y-.09f);
            float Boot()=>water.Vessel.InverseTransformPoint(rig.Joint("FootL").position).y-.101f;
            int rows=0;
            float palm=0,rest=0;
            hunt.Driven=new HuntInput{move=Vector2.up};
            for(int j=0;j<116 && water.Boat.y<36.3f;j++)
            {
                yield return Wait(1);
                if(water.Rowing<.999f)continue;
                rows++;
                rest=Max(rest,Hip());
                palm=Max(palm,water.GripGap);
                if(rows%12==1)Debug.Log($"RUNE_OAR stroke={t.stroke:F3} gap={water.GripGap:F4} sole={Boot():F4} joint={water.Vessel.InverseTransformPoint(rig.Joint("FootL").position):F3} draft={water.BoatDepth:F3} heel={Hip():F4}");
                if(rows==12)yield return Still("04-oars",1);
                if(rows==16){hunt.CameraYaw=64;hunt.CameraPitch=12;}
                if(rows==28)yield return Still("05-starboard",1);
            }
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(8);
            Debug.Log($"RUNE_OPEN at={water.Boat} hull={t.hull} frames={rows} palm={palm:F4} hip={rest:F4} feet={Boot():F4}");
            Check(rows>=42 && palm<.012f && rest<.002f && water.Boat.y>35 &&
                Abs(Boot()-.163f)<.002f,"Loose grip or seat "+palm);
            Check(t.belayed && !water.Moored && t.knots==0 && hunt.Save(),"Anchor");
            yield return ActionAt();
            yield return Wait(30);
            Check(h.swimming && !h.boat,"Open-water release "+h.pos);
            var initial=water.Boat;
            var away=(h.pos.Flat()-initial).normalized;
            hunt.Driven=new HuntInput{move=away};
            yield return Wait(34);
            hunt.Driven=new HuntInput{cable=true,yaw=Atan2(-away.x,-away.y)*Rad2Deg};
            yield return Wait(4);
            Check(t.towing>0,"Tow "+h.notice);
            yield return Still("06-line",1);
            yield return Wait(48);
            Check(t.towing==0 && (water.Boat-initial).magnitude>1.1f,"Tether motion "+water.Boat);
            yield return ActionAt();
            Check(t.pilot==0 && !water.Moored && t.hull==100 && hunt.State.Valid() && hunt.Save(),"Board after tow");
            Debug.Log($"RUNE_YAWL_OK paid=2 hull={damaged}->{t.hull} rejected=1 hand={palm:F5} seat={rest:F5} frames={rows} towed={(water.Boat-initial).magnitude:F3}");
        }
    }
}
