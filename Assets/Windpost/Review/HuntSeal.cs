using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntSeal()
        {
            Tap("hunt");hunt.Select(3,3,2);
            hunt.Begin(false,false,false);
            yield return Wait(17);
            var s=hunt.State;
            var port=hunt.Harbour;
            var h=Traveler;
            Check(hunt.Arriving,"Skipped landing");
            hunt.Driven=new HuntInput{move=Vector2.right};
            yield return Wait(2);
            Check(!hunt.Arriving,"No control");
            hunt.CameraYaw=6;hunt.CameraPitch=23;
            yield return WalkTo(14.69f,16.36f);
            yield return WalkTo(15,20.36f,1.12f);
            yield return Still("01-sands",6);
            hunt.Driven=new HuntInput{move=Vector2.up,sprint=true};
            yield return Wait(14);
            hunt.Driven=default;
            yield return Wait(42);
            Check(port.Shy && port.Cub.x>17,"Cub did not retreat "+port.Cub);
            hunt.CameraYaw=44;hunt.CameraPitch=28;
            yield return Still("02-timid",6);
            yield return Wait(203);
            Check(!port.Shy && port.Cub.x<16,"Cub not home");
            yield return WalkTo(15.06f,23.76f,1.12f);
            yield return ActionAt();
            Check(h.notice=="port.needFish","Empty basket "+h.notice);
            yield return WalkTo(14.68f,25.42f,1.12f);
            hunt.CameraYaw=0;
            hunt.Driven=new HuntInput{cast=true,yaw=0};
            yield return Wait(12);
            for(int j=0;j<153 && h.pole.phase!=CastPhase.Bite;j++)yield return Wait(1);
            Check(h.pole.phase==CastPhase.Bite,"Bite "+h.notice);
            hunt.Driven=new HuntInput{cast=true};
            yield return Wait(87);
            Check(h.fish==1,"Fish landed");
            yield return WalkTo(15.06f,23.75f,1.12f);
            hunt.CameraYaw=-68;hunt.CameraPitch=23;
            yield return ActionAt();
            Check(s.port.friend && h.fish==0 && h.gesture==Chore.Share && h.hands>0,"Sharing fish");
            float gap=0;
            int held=0;
            for(int j=0;j<57;j++)
            {
                if(port.Caress>.9999f){gap=Max(gap,port.NoseGap);held++;}
                if(j==10)yield return Still("03-treat",1);
                else if(j==23)yield return Still("04-nose",1);
                else yield return Wait(1);
            }
            Debug.Log($"RUNE_NOSE pos={port.Cub} hunter={h.pos} held={held} gap={gap:F5}");
            Check(gap<.014f && held>13 && hunt.Save(),"Palm contact "+gap+" frames="+held);
            hunt.Leave();yield return Wait(10);Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(10);
            s=hunt.State;
            yield return ActionAt();
            yield return Wait(22);
            Check(Traveler.fish==0 && s.port.friend && Traveler.notice=="port.purr" && !s.port.bait && s.Valid(),"Bond lost");
            yield return Still("05-return",3);
            Debug.Log($"RUNE_SEAL_OK keeper={s.port.keeper} shared=1 paid=1 held={held} gap={gap:F5} reload=1");
        }
    }
}
