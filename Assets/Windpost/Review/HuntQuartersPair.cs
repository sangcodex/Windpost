using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntQuartersPair()
        {
            bool guest=Has("--hunt-guest-quarters");
            yield return PairOpen("quarters",guest);
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE both guests housed for the night");
                hunt.State.stage=4;
                hunt.State.fight.enemies[0].hp=0;
                hunt.Warp(0,new Vector3(7.743f,424.052f,.07f));
                hunt.Warp(1,new Vector3(8.162f,424.064f,3.74f));
            }
            yield return Until("upper room",()=>HuntKeep.InRoom(Navigator) && HuntKeep.InRoom(Passenger));
            RoomPlan Layout()=>hunt.State.keep.chamber;
            void Place(int slot,int x,int z,int yaw,int revision)=>hunt.Driven=new HuntInput{
                room=new RoomMove{command=1,slot=slot,revision=revision,where=new Setting(x,z,yaw)}};
            Place(2,guest?649:630,610,guest?45:15,0);
            yield return Until("same piece",()=>Layout().revision==1 && (Navigator.notice=="room.updated" || Passenger.notice=="room.updated"));
            Check(Navigator.notice=="room.set" && Layout().Get(2).yaw==15 || Passenger.notice=="room.set" &&
                Layout().Get(2).yaw==45,"Conflict did not match initiator");
            int first=Layout().Get(2).yaw;
            yield return Still("01-held",6);
            if(!guest)yield return ActionAt();
            yield return Until("sleep",()=>Navigator.rest==Resting.Asleep);
            if(guest)Place(0,620,630,0,1);
            yield return Until("bed in use",()=>Passenger.notice=="room.occupied");
            Check(Layout().revision==1,"Moved bed with occupant");
            if(guest)
            {
                int signature=Passenger.noticeId;
                Place(7,779,3,0,1);
                yield return Until("wake point",()=>Passenger.noticeId>signature && Passenger.notice=="room.occupied");
                Place(7,716,483,90,1);
            }
            yield return Until("other piece",()=>Layout().revision==2);
            Check(Layout().Get(7).x==716 && Navigator.rest==Resting.Asleep && Navigator.hp==100,"Free move while peer sleeps");
            yield return Still("02-sleep",63);
            if(!guest)
            {
                Place(8,815,375,0,2);
                yield return Until("editing while asleep refused",()=>Navigator.notice=="room.floor");
                Check(Layout().revision==2,"Edited while sleeping");
                yield return ActionAt();
            }
            yield return Until("left bed",()=>!Navigator.AtRest && Navigator.ground);
            if(guest)hunt.Link.Disconnect();
            else
            {
                yield return Until("empty apartment",()=>!Passenger.active);
                Place(8,815,375,0,2);
                yield return Until("guest floor changed",()=>Layout().revision==3);
            }
            yield return Until("return corridor",()=>hunt.Link.Connected && Passenger.active &&
                Layout().revision==3 && Passenger.pos.z< -4.6f);
            Check(Passenger.notice=="room.return" && !Navigator.AtRest && Layout().Get(2).yaw==first &&
                (hunt.Keep.PieceAt(8).position-Layout().Get(8).Center.Up(424)).sqrMagnitude<.03f,"Unsafe bedroom reconnect");
            yield return Still("03-return",7);
            if(!guest)yield return PairWalk(8,-5.66f);
            yield return Until("awake",()=>Navigator.pos.z< -4.87f && !Navigator.AtRest);
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE after-patrol supper at opposite places");
                hunt.Warp(0,new Vector3(5.96f,420.064f,-2.38f));
                hunt.Warp(1,new Vector3(10.228f,420.064f,-2.38f));
                Navigator.hp=Passenger.hp=31;
            }
            yield return Until("long board",()=>Abs(Navigator.pos.y-420)<.041f && Abs(Passenger.pos.y-420)<.041f &&
                Navigator.ground && Passenger.ground);
            yield return ActionAt();
            yield return Until("both seated",()=>Navigator.AtRest && Passenger.AtRest);
            Check(Abs(Abs(DeltaAngle(Navigator.yaw,Passenger.yaw))-180)<.05f && Abs(Navigator.pos.z-Passenger.pos.z)<.1f,
                "Not facing each other");
            if(guest)hunt.Driven=new HuntInput{heal=true};
            yield return Until("shared meal",()=>Passenger.notice=="room.share" && Navigator.notice=="room.bowl");
            yield return Still("04-dinner",22);
            Check(Navigator.supplies==3 && Passenger.supplies==2 && Navigator.hp>=57 && Passenger.hp>=73 &&
                Navigator.gesture==Chore.Bowl && Passenger.gesture==Chore.Bowl && hunt.State.Valid(),"One bowl for two");
            if(!guest)Check(hunt.Save(),"Supper save");
            Debug.Log($"PAIR_QUARTERS_OK seat={hunt.Local} revision={Layout().revision} winner={first} meal={Traveler.supplies} ping={hunt.Link.Ping}");
            yield return Wait(26);
        }
    }
}
