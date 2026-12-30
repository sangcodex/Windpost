using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        static WorksInput Part(Works type,float x,float z,int yaw=0,int tier=0,int datum=0)=>new WorksInput
        {
            command=1,kind=(int)type,at=new Vector2(x,z),yaw=yaw,tier=tier,datum=datum
        };

        IEnumerator Design(WorksInput input,string refusal=null)
        {
            var s=hunt.State;
            var t=s.tide;
            int rev=t.revision,wood=s.wood,notice=Traveler.noticeId;
            phase="order "+input.command+" "+(Works)input.kind+" at "+input.at;
            hunt.Driven=new HuntInput{works=input};
            yield return Wait(2);
            Debug.Log($"RUNE_PLAN cmd={input.command} part={(Works)input.kind} at={input.at} n={t.works.Count} cost={wood-s.wood} note={Traveler.notice}");
            if(refusal!=null)
            {
                Check(Traveler.noticeId>notice && Traveler.notice==refusal && t.revision==rev && s.wood==wood,
                    "Expected "+refusal+" for "+phase+" got "+Traveler.notice);
                yield break;
            }
            Check(input.command==7?Traveler.notice=="works.copied":t.revision>rev,
                "Order failed "+phase+" "+Traveler.notice);
        }

        IEnumerator BuildHouseProof()
        {
            Tap("hunt");hunt.Select(3,3,1);
            hunt.Begin(false,false,false);
            yield return Wait(11);
            var s=hunt.State;
            var h=Traveler;
            var t=s.tide;
            yield return Design(Part(OakFloor,-7,19));
            int datum=t.works[0].datum;
            float floor=datum*.01f;
            Check(floor>=1.2f && floor<1.47f,"Threshold height "+floor);
            yield return Design(Part(OakFloor,-7,19),"works.overlap");
            yield return Design(Part(OakPanel,-7,23,0,0,datum),"works.unsupported");
            yield return Design(Part(OakFloor,-7,23));
            yield return Design(Part(StoneFloor,-11,23));
            yield return Design(Part(OakFloor,-7,27));
            foreach(var piece in t.works)Check(piece.datum==datum,"Uneven floor "+piece.at+" "+piece.datum);
            yield return Design(Part(OakDoor,-7,21,180));
            var door=t.works[^1];
            yield return Design(Part(StoneWindow,-11,21,180));
            yield return Design(Part(StonePanel,-13,23,270));
            yield return Design(Part(StoneWindow,-11,25));
            yield return Design(Part(OakDoor,-9,23,90));
            yield return Design(Part(OakWindow,-5,23,90));
            yield return Design(Part(OakRail,-5,27,90));
            yield return Design(Part(OakPanel,-9,27,270));
            yield return Design(Part(Gable,-7,23,0,1));
            yield return Design(Part(Gable,-11,23,0,1));
            yield return Design(Part(OakStair,-7,27));
            yield return Design(Part(OakFloor,-7,31,0,1));
            yield return Design(Part(OakRail,-7,33,0,1));
            yield return Design(Part(OakRail,-5,31,90,1));
            yield return Design(Part(OakRail,-9,31,270,1));
            yield return Design(Part(OakFloor,-7,27,0,1),"works.overlap");
            yield return Design(Part(LampChair,-8.43f,21.9f,70));
            yield return Design(Part(TidemarkBed,-11.84f,23.56f,180));
            yield return Design(Part(BeaconLamp,-10.68f,24.28f));
            yield return Design(Part(SailChest,-10.36f,21.68f));
            yield return Design(Part(LampChair,-10.36f,21.68f),"works.overlap");
            var foundation=t.works[1];
            yield return Design(new WorksInput{command=2,target=foundation.id,at=foundation.at},"works.bearing");
            Check(s.Valid(),"House data");
            hunt.CameraYaw=13;hunt.ViewBuild=true;
            yield return Still("01-room",9);
            hunt.ViewBuild=false;
            yield return WalkTo(-4.14f,15.91f);
            yield return WalkTo(-7,15.96f);
            hunt.CameraYaw=0;
            yield return WalkTo(-7,19.9f,floor);
            yield return Still("02-front",9);
            Check(hunt.Tides.Home(h)==door,"Missing door action "+hunt.Prompt);
            hunt.Driven=new HuntInput{move=Vector2.up};
            yield return Wait(13);
            hunt.Driven=default;
            Check(h.pos.z<20.81f,"Closed door let us through");
            yield return WalkTo(-7,19.99f,floor);
            hunt.Driven=new HuntInput{freeAim=true,attack=true,yaw=0};
            yield return Wait(18);
            var dart=System.Array.Find(s.fight.bolts,b=>b.stuck>0 && b.mounting==door.id);
            Check(dart!=null && dart.joint==1,"Arrow missed wooden door "+s.fight.duel[0].effect);
            Vector3 struck=dart.pos,flight=dart.velocity;
            yield return ActionAt();
            yield return Still("03-enter",10);
            Check(door.aperture==1 && door.open,"Door opening "+h.notice);
            float arc=Vector3.Angle(dart.velocity,flight);
            Check(dart.stuck>0 && Abs(arc-95)<.1f && (dart.pos-struck).sqrMagnitude>.5f,"Door carried shaft "+arc);
            Debug.Log($"RUNE_DOOR turn={arc:F2} pin={dart.stud:F3} moved={(dart.pos-struck).magnitude:F3}");
            yield return WalkTo(-7,21.01f,floor,.076f);
            yield return ActionAt();
            Check(door.open && h.notice=="works.swing","Door pinch protection "+h.notice);
            yield return WalkTo(-7,22.85f,floor);
            yield return Still("04-inside",11);
            hunt.CameraYaw=-102;
            yield return WalkTo(-7.88f,22.29f,floor);
            yield return ActionAt();
            Check(h.rest==Resting.Seated,"Chair "+h.notice+" "+hunt.Prompt);
            yield return Still("05-sit",16);
            var rig=hunt.Bodies[0];
            var boot=rig.Joint("FootL");
            float brace=Abs(boot.position.y-floor-.101f-.2235f);
            Check(brace<.008f && !rig.Joint("Bag").gameObject.activeSelf,"Boot rest or pack "+brace);
            yield return ActionAt();
            Check(!h.AtRest && h.ground && rig.Joint("Bag").gameObject.activeSelf,"Stand");
            yield return WalkTo(-8.12f,23,floor);
            yield return ActionAt();
            yield return Wait(14);
            Check(t.works[8].aperture==1,"Bedroom latch "+h.notice);
            yield return WalkTo(-10.74f,23,floor);
            yield return ActionAt();
            Check(h.rest==Resting.Asleep && h.hp==100,"Bed "+h.notice+" "+hunt.Prompt);
            yield return Still("06-berth",36);
            float heel=Abs(boot.position.y-floor-.088f-.659f);
            Check(heel<.018f && !rig.Joint("Scarf").gameObject.activeSelf,"Bedding "+heel);
            int count=t.works.Count;
            hunt.Leave();yield return Wait(10);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(9);
            h=Traveler;
            Check(h.rest==Resting.Asleep && hunt.State.tide.works.Count==count,"Room restored");
            yield return ActionAt();
            yield return WalkTo(-7,23,floor);
            hunt.CameraYaw=0;
            yield return WalkTo(-7,24.71f,floor);
            float worst=0;
            var motion=hunt.Motion[0];
            int steps=motion.Steps;
            int soles=0;
            int planted=0;
            float error=0;
            hunt.Driven=new HuntInput{move=Vector2.up,stroll=true};
            for(int frame=0;frame<155 && h.pos.z<29.52f;frame++)
            {
                if(frame==52)yield return Still("07-ascent",1);
                else yield return Wait(1);
                worst=Max(worst,motion.Gap);
                if(h.pos.z>25.6f && h.pos.z<28.4f)
                {
                    var body=hunt.Bodies[0];
                    float Off(Transform foot)
                    {
                        int n=Clamp(1+FloorToInt((foot.position.z-25)*4),1,16);
                        return Abs(foot.position.y-.102f-n*.1875f-floor);
                    }
                    float near=Min(Off(body.Joint("FootL")),Off(body.Joint("FootR")));
                    if(motion.GroundContacts>0)
                    {
                        planted++;
                        error=Max(error,near);
                    }
                    if(near<.012f)soles++;
                }
            }
            hunt.Driven=default;
            yield return Wait(5);
            Debug.Log($"RUNE_LANDING foot={worst:F5} steps={motion.Steps-steps} soles={soles} planted={planted} quantization={error:F3} footrest={brace:F4} heel={heel:F4} at={h.pos:F3}");
            Check(planted>20 && soles>=planted && error<.012f,"Support missed step "+error);
            Check(h.pos.z>=29.41f && Abs(h.pos.y-floor-3)<.06f && motion.Steps-steps>=5,"Missed landing");
            yield return WalkTo(-7,31.4f,floor+3);
            hunt.CameraYaw=-11;
            yield return Still("08-view",11);
            hunt.CameraYaw=180;
            yield return WalkTo(-7,23.5f,floor);
            yield return Still("09-down");
            Debug.Log($"RUNE_HOUSE_OK count={count} datum={datum} ascent=1 descent=1 doors=2 pinch=1 sit=1 rest=1 restored=1 gap={worst:F4}");
        }
    }
}
