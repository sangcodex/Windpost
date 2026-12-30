using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntTableProof()
        {
            Tap("hunt");hunt.Select(1);hunt.Begin(false,false,false);
            yield return Wait(12);
            Debug.Log("RUNE_FIXTURE after the first cellar delivery, east refectory");
            var s=hunt.State;
            s.stage=6;s.keep.lift=1;
            s.keep.supper.called=true;
            s.time=6.63f+7.31f+10.09f;
            s.fight.enemies[0].hp=0;
            hunt.Warp(0,new Vector3(5.891f,420.053f,-.84f));
            hunt.CameraYaw=58;hunt.CameraPitch=14;
            Traveler.supplies=0;
            Traveler.hp=14;
            yield return Wait(22);
            Check(s.keep.supper.tray==3 && s.keep.supper.board==0 && hunt.Keep.CarriedSoup.gameObject.activeInHierarchy,"First tray");
            yield return ActionAt();
            Check(Traveler.rest==Resting.Seated,"Crew seat");
            hunt.Driven=new HuntInput{heal=true};
            yield return Wait(5);
            Check(Traveler.notice=="room.empty" && Traveler.supplies==0 && Traveler.hp<20,"Ate before service");
            yield return Still("01-table",16);
            hunt.CameraYaw-=47;
            yield return Wait(82);
            float gap=0,rate=0,peak=0;
            Vector3 last=hunt.Keep.CarriedSoup.position;
            for(int j=0;j<112 && s.keep.supper.board==0;j++)
            {
                var active=hunt.Keep.CarriedSoup;
                gap=(active.position-hunt.Keep.ServedSoup.position).magnitude;
                rate=Max(rate,(active.position-last).magnitude);
                last=active.position;
                peak=Max(peak,last.y-420);
                if(j==29)yield return Still("02-course",1);
                yield return Wait(1);
            }
            Check(s.keep.supper.board==3 && s.keep.supper.tray==0 && !hunt.Keep.CarriedSoup.gameObject.activeSelf &&
                gap<.02f && peak>1.071f && rate<.118f,$"Discontinuous {gap}, {peak}, {rate}");
            yield return Still("03-hot");
            hunt.Driven=new HuntInput{heal=true};
            yield return Wait(9);
            Check(Traveler.notice=="room.stove" && Traveler.supplies==0 && Traveler.hp>65 && s.keep.supper.board==2,
                "Stock "+Traveler.notice+" "+s.keep.supper.board);
            yield return Still("04-bowl");
            Check(hunt.Save(),"Save");
            hunt.Leave();yield return Wait(9);Tap("hunt");hunt.Begin(true,false,false);yield return Wait(17);
            s=hunt.State;
            Check(s.keep.supper.board==2 && Traveler.supplies==0 && Traveler.rest==Resting.Seated,"Lost meal");
            s.time=6.63f+7.31f+35.68f+.38f;
            yield return Wait(5);
            Check(s.keep.supper.wave==2 && s.keep.supper.tray==1 && s.keep.supper.board==2 &&
                hunt.Keep.CarriedSoup.gameObject.activeSelf,"Replaced full bowl");
            s.time+=15.98f;
            yield return Wait(7);
            Check(s.keep.supper.tray==0 && s.keep.supper.board==3 && s.Valid(),"Refill");
            yield return Still("05-second");
            Debug.Log($"RUNE_TABLE_OK board={s.keep.supper.board} trip={s.keep.supper.wave} gap={gap:F4} peak={peak:F3} step={rate:F3}");
        }
    }
}
