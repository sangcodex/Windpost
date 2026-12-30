using System.Collections;
using UnityEngine;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator PairKeepCheck()
        {
            bool guest=Has("--hunt-guest-keepcheck");
            yield return PairOpen("keepcheck",guest);
            var k=hunt.Keep;
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE two hunters on opposite sides of the doors, outside near the hinge");
                for(int i=1;i<=4;i++)hunt.Story(i);
                hunt.State.fight.enemies[0].hp=0;
                hunt.Warp(0,new Vector3(-.51f,1.24f,4.972f));
                hunt.Warp(1,new Vector3(.51f,420.05f,6.16f));
            }
            yield return Until("two sides",()=>Navigator.pos.z<5.1f && Passenger.pos.y>419 && k.OpenAngle>77);
            hunt.CameraYaw=guest?0:180;
            hunt.CameraPitch=8;
            yield return Still("01-door",18);
            Check(guest?k.Seaward:k.LookingIn,"Partner space");
            hunt.Driven=new HuntInput{move=guest?Vector2.up:Vector2.down,stroll=true};
            yield return Until("change storeys",()=>Passenger.pos.y<4 && Navigator.pos.y>419);
            hunt.Driven=default;
            yield return Wait(7);
            Check(Passenger.pos.x>.28f && Navigator.pos.x<-.28f,"Clashed in gateway");
            yield return Still("02-through",7);
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("at harbour",()=>hunt.State.markOwner==1);
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE dry street and pump, vertically aligned");
                for(int i=5;i<=10;i++)hunt.Story(i);
                hunt.State.keep.under=new Underflow{primed=true,opening=1,finds=15,carrier=1};
                hunt.State.keep.drain=1;
                hunt.Warp(0,new Vector3(9.47f,Catwalk+.046f,15.32f));
                hunt.Warp(1,new Vector3(9.47f,UnderStreet+.046f,15.32f));
            }
            yield return Until("at valve",()=>Passenger.pos.y>415 && Passenger.ground && Navigator.pos.y<418 && Navigator.ground);
            if(!guest)yield return ActionAt();
            yield return Until("reject",()=>Navigator.notice=="lock.occupied");
            Check(!hunt.State.keep.under.inlet && hunt.State.keep.drain==1 && !Underflow.Downstream(Navigator.pos) &&
                Underflow.Downstream(Passenger.pos),"Upper filter");
            hunt.CameraYaw=guest?-130:85;
            yield return Still("03-valve",15);
            if(guest)
            {
                hunt.Driven=new HuntInput{jump=true};
                yield return Wait(6);
                hunt.Driven=new HuntInput{mark=true};
            }
            yield return Until("low mark",()=>hunt.State.marker.y>415 && hunt.State.markOwner==1);
            if(!guest)
            {
                Check(Underflow.Downstream(Passenger.pos),"Jump evaded valve");
                yield return ActionAt();
                Check(!hunt.State.keep.under.inlet && hunt.State.keep.drain==1,"Jumped into sea");
                hunt.Warp(1,new Vector3(1.08f,416.12f,-5.636f));
                yield return ActionAt();
            }
            yield return Until("cleared",()=>hunt.State.keep.under.inlet && hunt.State.keep.drain<.785f);
            Check(Navigator.pos.z>15 && k.Waterline< -2.42f,"Pump seat lost");
            yield return Still("04-return",8);
            if(!guest)
            {
                hunt.Warp(0,new Vector3(-4.486f,1.236f,12.343f));
                hunt.State.loot=1;
                hunt.State.time=365;
                yield return Wait(12);
                yield return ActionAt();
                Check(!hunt.State.keep.under.delivered && Navigator.notice=="lock.together","Remote lantern");
                hunt.Warp(1,new Vector3(-5.488f,1.237f,12.316f));
            }
            hunt.CameraYaw=180;
            yield return Until("joint handover",()=>Navigator.pos.y<2 && Passenger.pos.y<2);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("hung once",()=>hunt.State.keep.under.delivered && k.AtBoard);
            yield return Wait(18);
            yield return ActionAt();
            Check(!k.OnBelt && hunt.State.oreBank==3 && hunt.State.Valid(),"Double payment "+hunt.State.oreBank);
            yield return Still("05-plate",9);
            Debug.Log($"PAIR_KEEP_CHECK_OK seat={hunt.Local} bank={hunt.State.oreBank} crossing=2 levels=2 ping={hunt.Link.Ping}");
            yield return Wait(25);
        }
    }
}
