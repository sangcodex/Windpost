using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator KeepReturn()
        {
            Tap("hunt");hunt.Select(0);hunt.Begin(true,false,false);
            yield return Wait(12);
            Check(hunt.State.stage==10 && hunt.State.keep.under.inlet && Traveler.notice=="lock.return" &&
                Traveler.pos.y>415.81f && Traveler.pos.z< -4,"Unsafe disk arrival "+Traveler.pos+" "+Traveler.notice);
            yield return Still("01-safe");
            Debug.Log($"RUNE_KEEP_BACK_OK seat={Traveler.pos} level={hunt.Keep.Waterline}");
        }

        IEnumerator CrossSill(bool into,string label)
        {
            int swaps=0,behind=0;
            bool hall=!into;
            Vector3 eye=hunt.Eye.transform.position;
            float shift=0;
            var pre=Traveler.pos;
            for(int i=0;i<53;i++)
            {
                if(into?Traveler.pos.y>400 && Traveler.pos.z<6:Traveler.pos.y<100 && Traveler.pos.z>6.44f)break;
                hunt.Driven=new HuntInput{move=into?Vector2.down:Vector2.up,stroll=i<=18};
                yield return Wait(1);
                if(Traveler.pos.y>400!=hall)
                {
                    swaps++;hall=!hall;
                    Check(Abs(Traveler.pos.x-pre.x)<.08f,"Crossed into a pillar");
                }
                var next=hunt.Eye.transform.position;
                if(next.y>400!=hall)behind++;
                if(eye.y>400!=(next.y>400))eye+=new Vector3(0,418.8f,6)*(next.y>400?1:-1);
                if((eye-next).sqrMagnitude>.35f*.35f)
                    Debug.Log($"RUNE_EYE jump={i} from={eye:F3} to={next:F3} feet={Traveler.pos:F3}");
                shift=Max(shift,Vector3.Distance(eye,next));
                if(i==16 || i==28 || i==37)yield return Still(label+"-"+i,1);
                eye=next;
            }
            hunt.Driven=default;
            Debug.Log($"RUNE_SILL hall={hall} position={Traveler.pos:F3} sides={swaps} reverse={behind} peak={shift:F4}");
            Check(hall==into && swaps==1 && Traveler.ground,"Gate transfer "+Traveler.pos);
            Check(shift<.423f && behind>5,"Camera failed to follow through the opening "+shift);
            yield return Wait(6);
        }

        IEnumerator KeepRevisit()
        {
            Tap("hunt");hunt.Select(0);hunt.Begin(false,false,false);
            yield return Wait(17);
            var s=hunt.State;
            var k=hunt.Keep;
            Debug.Log("RUNE_FIXTURE harbour fight complete, before signing the first slip");
            s.fight.enemies[0].hp=0;
            hunt.Story(1);
            yield return WalkTo(0,4.37f);
            hunt.CameraYaw=180;hunt.CameraPitch=6;
            hunt.Driven=new HuntInput{move=Vector2.down};
            yield return Wait(27);
            yield return ActionAt(2);
            Check(Traveler.pos.z>3.346f && k.OpenAngle<.15f && Traveler.notice=="keep.pass","Unlocked before letter");
            yield return Still("01-locked");
            yield return WalkTo(0,11.492f);
            yield return WalkTo(1.697f,11.528f);
            hunt.Driven=new HuntInput{move=Vector2.down};
            yield return Wait(13);
            hunt.Driven=default;
            yield return Still("02-drawer",5);
            float Distance()=>Vector3.Dot(Traveler.pos-hunt.Harbour.Press,Quaternion.Euler(0,-11,0)*Vector3.forward);
            Debug.Log("RUNE_DRAWER face="+Distance()+" at="+Traveler.pos);
            Check(Distance()>.628f,"Inside printer");
            yield return ActionAt(3);
            s.time=537;
            yield return Wait(5);
            yield return ActionAt(3);
            Check(s.port.signed==1 && s.port.copies==1 && Distance()>.627f,"Duplicate pull");
            hunt.Driven=new HuntInput{dodge=true,move=Vector2.down,yaw=180};
            float nearest=2;
            for(int i=0;i<21;i++)
            {
                yield return Wait(1);
                var press=Quaternion.Euler(0,11,0)*(Traveler.pos-hunt.Harbour.Press);
                var gap=new Vector2(Max(0,Abs(press.x)-.7805f),Max(0,Abs(press.z-.005f)-.405f));
                nearest=Min(nearest,gap.magnitude);
                Check(nearest>.223f,"Dodged through press "+press+" gap "+nearest);
            }
            Debug.Log("RUNE_DRAWER sliding="+nearest);
            hunt.Driven=default;
            yield return WalkTo(0,11.226f);
            yield return WalkTo(-1.86f,12);
            hunt.Driven=new HuntInput{move=Vector2.left};
            yield return Wait(14);
            hunt.Driven=default;
            Check(Traveler.pos.x> -2.339f && s.loot==0,"Strongbox collision "+Traveler.pos);
            yield return ActionAt();
            yield return WalkTo(-3,12);
            Check(s.loot==1,"Chest did not go away");
            yield return WalkTo(-1.7f,12);
            s.keep.under.finds=15;
            Debug.Log("RUNE_FIXTURE hour before the apprentice walks away from the plate rack");
            s.time=3163.24f;
            yield return Wait(5);
            Vector3 work=hunt.Harbour.Apprentice.root.position;
            Check(work.z<12.41f,"Apprentice missing before dusk");
            yield return ActionAt();
            yield return Wait(169);
            yield return ActionAt();
            Check(!s.keep.under.delivered && (hunt.Harbour.Apprentice.root.position-Traveler.pos).sqrMagnitude>21,
                "Spoke from empty chest");
            Check((hunt.Harbour.Apprentice.root.position-work).sqrMagnitude>5.6f,"Did not leave during dusk");
            yield return WalkTo(-4.898f,12.414f);
            hunt.Driven=new HuntInput{move=Vector2.down};
            yield return Wait(16);
            hunt.Driven=default;
            Check(Traveler.pos.z>11.965f && hunt.Prompt.Contains(hunt.T("use.leaveLamp")),"Plate rack "+Traveler.pos+" "+hunt.Prompt);
            int stock=s.oreBank;
            yield return ActionAt();
            yield return ActionAt();
            Check(s.keep.under.delivered && s.oreBank==stock+3 && k.AtBoard && Traveler.notice=="lock.burning","Night delivery");
            yield return Still("03-names");
            yield return WalkTo(-5.824f,13.509f);
            yield return ActionAt();
            Check(Traveler.notice=="lock.restored","Off-shift visit "+Traveler.notice);
            yield return WalkTo(0,13.542f);
            yield return WalkTo(0,4.32f);
            lighting.SetQuality(2);
            hunt.CameraPitch=6;hunt.CameraYaw=180;
            yield return Still("04-open",29);
            Check(k.OpenAngle>77.86f && k.LookingIn,"False wall angle "+k.OpenAngle+" lens "+k.LookingIn);
            hunt.CameraYaw=160;
            yield return Still("05-right",5);
            hunt.CameraYaw=207;
            yield return Still("06-left",5);
            hunt.CameraYaw=180;
            yield return Wait(5);
            yield return CrossSill(true,"07-in");
            Check(s.stage==4,"Missed first entrance");
            hunt.CameraYaw=0;
            yield return Still("08-out",23);
            yield return CrossSill(false,"09-out");
            yield return WalkTo(0,4.011f);
            hunt.CameraYaw=180;
            yield return ActionAt();
            Check(Traveler.pos.y>400,"Quick entry");
            yield return WalkTo(0,7.763f,420);
            yield return ActionAt();
            Check(Traveler.pos.y<10,"Quick exit");

            foreach(var old in new[]{new Vector3(1.6922f,1.203f,10.6474f),new Vector3(-4.95f,1.21f,11.68f),
                new Vector3(10.7f,1.213f,7.8f),new Vector3(-10.285f,420.006f,2.006f)})
            {
                hunt.Warp(0,old);
                k.Recover(0);
                float step=(Traveler.pos-old).magnitude;
                Check(step>.091f && step<1.72f,"Arrival after refit "+old+" "+Traveler.pos);
                var next=Traveler.pos;
                k.Recover(0);
                Check(Traveler.pos==next,"Repeated recovery "+old);
            }

            Debug.Log("RUNE_FIXTURE after log book, rear lane from the street");
            for(int j=5;j<=10;j++)hunt.Story(j);
            s.keep.under=new Underflow{primed=true,opening=1};
            s.keep.drain=1;
            hunt.Warp(0,new Vector3(2.751f,UnderStreet+.042f,14.49f));
            hunt.CameraYaw=0;
            yield return WalkTo(2.751f,19.78f,UnderStreet);
            hunt.CameraYaw=180;
            for(int j=-1;j<=1;j++)
            {
                yield return WalkTo(5.516f*j,19.78f,UnderStreet);
                Check(!k.Detail(Traveler,out _,out _,out _,out _),"Inspect from lane");
                yield return ActionAt();
                Check(s.keep.under.finds==0,"Read through wall");
                if(j==0)yield return Still("10-alley");
            }
            yield return WalkTo(2.788f,19.78f,UnderStreet);
            yield return WalkTo(2.788f,14.522f,UnderStreet);
            yield return WalkTo(9.47f,14.522f,UnderStreet);
            yield return WalkTo(9.47f,15.32f,UnderStreet,.087f);
            yield return Still("11-under");
            Check(Underflow.Downstream(Traveler.pos),"Missed lower passage");
            s.keep.drain=.14f;
            s.keep.under.inlet=true;
            Check(s.Valid() && hunt.Save(),"Late save");
            Debug.Log($"RUNE_KEEP_CHECK_OK angle=78 houses=3 supply=1 stock={s.oreBank} mark={Traveler.pos}");
        }
    }
}
