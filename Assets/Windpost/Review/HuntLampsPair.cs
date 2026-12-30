using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntLampsPair()
        {
            bool guest=Has("--hunt-guest-lamps");
            yield return PairOpen("lamps",guest);
            if(!guest)
            {
                Debug.Log("PAIR_FIXTURE Clear first crab, advance clock before midnight");
                hunt.State.fight.enemies[0].hp=0;
                hunt.State.stage=2;
                hunt.State.time=528;
            }
            yield return Until("slip released",()=>hunt.State.port.freed);
            yield return PairWalk(guest?2.25f:1.18f,11.39f);
            hunt.CameraYaw=guest?-156:152;hunt.CameraPitch=16;
            yield return Until("two readers",()=>Navigator.pos.z<11.8f && Passenger.pos.z<11.8f);
            if(guest)hunt.Driven=new HuntInput{interact=true};
            yield return Until("letter from seven",()=>hunt.State.stage==3);
            Check(hunt.State.port.printed==0 && hunt.State.oreBank==0,"Late to the counter");
            yield return Until("automatic midnight",()=>hunt.State.port.Pending && hunt.Harbour.Extension>.214f);
            yield return Still("01-midnight",5);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("one duplicate",()=>hunt.State.port.copies==1 &&
                (Passenger.notice=="port.read" || Navigator.notice=="port.read"));
            Check(hunt.State.oreBank==1 && !hunt.State.port.Pending,"Two credits");
            yield return PairWalk(2,14);
            yield return PairWalk(14.74f,16.25f);
            yield return PairWalk(14.77f,25.51f);
            hunt.CameraYaw=0;hunt.CameraPitch=19;
            hunt.Driven=new HuntInput{cast=true,yaw=guest?24:-5};
            yield return Until("night bite",()=>Traveler.pole.phase==CastPhase.Bite);
            hunt.Driven=new HuntInput{cast=true};
            yield return Until("two lines",()=>Passenger.fish==1 && Navigator.fish==1 &&
                !Passenger.pole.Active && !Navigator.pole.Active);
            yield return PairWalk(guest?15.72f:14.53f,23.77f);
            hunt.CameraYaw=guest?-66:56;
            yield return Until("quiet feet",()=>Passenger.pos.z<24.16f && Navigator.pos.z<24.16f &&
                Passenger.speed<.12f && Navigator.speed<.12f);
            yield return Wait(7);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("shared feeding",()=>hunt.State.port.friend);
            int paid=hunt.State.port.keeper;
            Check(hunt.State.players[paid].fish==0 && hunt.State.players[1-paid].fish==1,"Payment");
            float gap=0;
            int held=0;
            for(int i=0;i<123;i++)
            {
                if(hunt.Harbour.Caress>.999f){gap=Max(gap,hunt.Harbour.NoseGap);held++;}
                if(i==46)yield return Still("02-feeding",1);
                else yield return Wait(1);
            }
            Check(held>9 && gap<.02f,"Remote contact held="+held+" gap="+gap);
            if(guest)
            {
                hunt.Link.Disconnect();
                yield return Until("signed copy",()=>hunt.Link.Connected && Passenger.active &&
                    hunt.State.markOwner==0,21);
                hunt.Driven=new HuntInput{interact=true};
            }
            else
            {
                yield return Until("keeper ashore",()=>!Passenger.active);
                Check(hunt.Save(),"Ticket save");
                hunt.Driven=new HuntInput{mark=true};
                yield return Until("last client",()=>Passenger.active,22);
            }
            yield return Until("friendly seal",()=>Passenger.notice=="port.purr");
            Check(hunt.State.port.keeper==1 && !hunt.State.port.bait &&
                hunt.State.oreBank==1 && hunt.State.port.copies==1 && hunt.State.players[paid].fish==0 &&
                hunt.State.players[1-paid].fish==1 && hunt.State.Valid(),"Duplicates on return");
            Debug.Log($"PAIR_LAMPS_OK seat={hunt.Local} prints={hunt.State.port.printed} bank={hunt.State.oreBank} paid={paid} gap={gap:F5} held={held} reconnect=1");
            if(!guest)yield return Wait(53);
        }
    }
}
