using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        const float UnderStreet=416-.446f,Catwalk=420-2.158f;

        IEnumerator HuntSluice()
        {
            Tap("hunt");hunt.Select(0,0,0);
            hunt.Begin(false,false,false);
            yield return Wait(18);
            var s=hunt.State;
            var keep=hunt.Keep;
            Debug.Log("RUNE_FIXTURE receipt and harbour fight complete for night watch");
            s.stage=3;s.fight.enemies[0].hp=0;
            yield return PlaceAt(0,6,24);
            yield return PlaceAt(1,10,24);
            yield return PlaceAt(1,2,28);
            yield return WalkTo(0,4.441f);
            yield return ActionAt(4);
            yield return WalkTo(-8.27f,5.574f,420);
            yield return WalkTo(-8.27f,3.41f,420);
            yield return ActionAt(5);
            yield return WalkTo(-9.836f,5.723f,420);
            int quick=0,longer=0;
            void Pulse(string id,float pitch,float power)
            {
                if(id!="wood" || power<=0)return;
                if(Abs(pitch-1.417f)<.0001f)quick++;
                if(Abs(pitch-.716f)<.0001f)longer++;
            }
            sound.Cue+=Pulse;
            yield return ActionAt(6);
            hunt.CameraYaw=21;hunt.CameraPitch=16;
            yield return Still("01-shaft",22);
            yield return Wait(47);
            sound.Cue-=Pulse;
            Check(keep.KnockCount==7 && quick==2 && longer==5,"Audible knock "+keep.KnockCount+" "+quick+" "+longer);
            PlugIn();yield return Wait(9);yield return HoldFor(3,Key.G);Unplug();
            Check(Traveler.recorded && Traveler.voice==Voice.Well,"Well not recorded");
            yield return WalkTo(-5.969f,5.729f,420);
            yield return ActionAt(8);
            yield return WalkTo(-4,5.625f,420);
            yield return WalkTo(-4,-5.752f,416);
            yield return WalkTo(7.615f,-5.492f,416);
            yield return WalkTo(7.61f,-1.119f,416);
            hunt.CameraPitch=13;hunt.CameraYaw=0;
            yield return Still("02-iron",9);
            yield return ActionAt();
            Check(Traveler.notice=="lock.hint","Latch missing "+Traveler.notice);
            yield return StudyClose("03-ring");
            PlugIn();yield return Wait(9);yield return HoldFor(3,Key.G);Unplug();
            yield return Wait(10);
            Check(!Traveler.recorded && keep.LatchLights==2 && keep.LockAngle==0,"Early pins "+keep.LatchLights);
            yield return Still("04-two",1);
            yield return Wait(50);
            Check(keep.LatchLights==7 && keep.LockAngle<=.003f,"Latch timing "+keep.LatchLights+" "+keep.LockAngle);
            yield return Still("05-five",1);
            yield return Wait(42);
            float bound=keep.LockAngle;
            Check(bound>.1f && bound<88,"Door not waiting for player "+bound);
            yield return WalkTo(7.684f,-2.128f,416);
            yield return Wait(39);
            Check(Abs(90-keep.LockAngle)<.002f,"Blocked iron door "+keep.LockAngle+" at "+Traveler.pos);
            yield return Still("06-free",8);
            yield return WalkTo(7.562f,3.161f,416);
            yield return WalkTo(5.87f,3.092f,416);
            hunt.CameraYaw=-69;hunt.CameraPitch=18;
            yield return Still("07-cell",13);
            yield return StudyClose("08-lamp");
            yield return ActionAt();
            Check(Traveler.notice=="lock.found" && s.keep.under.finds==8 && keep.OnBelt,"No lantern "+Traveler.notice);
            yield return WalkTo(7.431f,3.141f,416);
            yield return WalkTo(7.427f,6.624f,416);
            yield return WalkTo(6.016f,6.643f,416);
            yield return StudyClose("08-key");
            yield return ActionAt();
            Check(s.keep.under.keyCut>0 && Traveler.notice=="lock.key","No key "+Traveler.notice);
            yield return WalkTo(7.386f,6.671f,416);
            yield return WalkTo(7.419f,3.115f,416);
            yield return WalkTo(9.436f,3.222f,416);
            hunt.CameraYaw=7;
            yield return WalkTo(9.424f,9.896f,Catwalk);
            yield return WalkTo(9.322f,13.163f,Catwalk);
            hunt.CameraYaw=-63;hunt.CameraPitch=14;
            yield return Still("09-full",16);
            yield return StudyClose("09-view");
            yield return WalkTo(9.469f,15.364f,Catwalk);
            yield return ActionAt();
            Check(Traveler.notice=="keep.turn" && s.keep.drain==0,"Premature pump "+Traveler.notice);
            yield return WalkTo(9.473f,3.12f,416);
            yield return WalkTo(7.626f,3.017f,416);
            yield return WalkTo(7.61f,-5.427f,416);
            yield return WalkTo(.011f,-5.647f,416);
            hunt.CameraYaw=180;hunt.CameraPitch=7;
            yield return StudyClose("10-train");
            yield return ActionAt(9);
            Check(s.tide.winch==s.tide.works[1].id && hunt.Tides.GateOpen,"Wrong retained bay");
            hunt.CameraYaw=0;hunt.CameraPitch=4;
            float gear=0,water=0,edge=0,last=Underflow.Full;
            for(int j=0;j<134;j++)
            {
                yield return Wait(1);
                Check(last>=keep.Waterline,"Reverse flow");
                last=keep.Waterline;
                water=Max(water,Abs(keep.Waterline-keep.SheetY));
                gear=Max(gear,Abs(DeltaAngle(2*keep.GearAngle+keep.DriveAngle,15)));
                edge=Max(edge,Abs(keep.Headroom-Min(.013f+keep.GateRise,1.218f+keep.GateRise*1.2f/2.41f)));
                if(last>-4)Check(keep.GateRise==0,"Grille lifted against head");
                if(j==96)yield return Still("11-release",0);
            }
            Debug.Log($"RUNE_FLOW gear={gear:F6} water={water:F6} edge={edge:F6} y={last:F4} clear={keep.Headroom:F4}");
            Check(water<.001f && gear<.001f && edge<.001f && keep.Headroom>2.41f && s.keep.drain==1,"Grille");
            yield return WalkTo(2.864f,-5.914f,416);
            yield return ActionAt();
            Check(s.tide.winch==s.tide.works[2].id && !hunt.Tides.GateOpen,"Next remote "+Traveler.notice);
            yield return WalkTo(0,-5.902f,416);
            yield return ActionAt();
            Check(s.tide.works[1].open && s.tide.works[2].open,"Remote toggle "+Traveler.notice);
            yield return Wait(17);
            yield return ActionAt();
            Check(s.tide.works[1].open && !s.tide.works[2].open,"Remote return");
            yield return WalkTo(0,5.523f,416);
            yield return StudyClose("12-seven");
            yield return ActionAt(10);
            yield return WalkTo(0,8.373f,416);
            hunt.CameraYaw=0;hunt.CameraPitch=7;
            yield return Still("13-open",11);
            yield return WalkTo(0,11.514f,UnderStreet);
            yield return Still("14-street",15);
            yield return WalkTo(0,14.856f,UnderStreet);
            for(int j=0;j<3;j++)
            {
                float x=(j-1)*5.516f;
                yield return WalkTo(x,14.856f,UnderStreet);
                yield return WalkTo(x,17.628f,UnderStreet);
                yield return StudyClose("15-house-"+j);
                yield return ActionAt();
                Check(Traveler.notice=="lock.mark."+j,"No trace "+j+" "+Traveler.notice);
                yield return ActionAt();
                Check(Traveler.notice=="lock.return."+j,"No reply "+j);
                yield return Wait(14);
                yield return StudyClose("15-detail-"+j);
                Check(keep.Unfolding(j)==1,"Clue still folded "+j);
                yield return WalkTo(x,14.856f,UnderStreet);
            }
            Check(s.keep.under.finds==15,"Memories");
            yield return WalkTo(-8.662f,14.785f,UnderStreet);
            yield return WalkTo(-8.561f,11.259f,UnderStreet);
            int wood=s.wood;
            yield return ActionAt();
            yield return Wait(25);
            Check(Traveler.notice=="lock.wedges" && s.wood==wood+5 && s.oreBank==2 && keep.OpenChest>63.9f,
                "No splices "+Traveler.notice+" lid="+keep.OpenChest);
            yield return StudyClose("15-sash");
            yield return ActionAt();
            Check(Traveler.notice=="lock.note" && s.wood==wood+5 && s.oreBank==2,"Twice salvaged");
            yield return WalkTo(-8.561f,14.813f,UnderStreet);
            yield return WalkTo(3.161f,14.856f,UnderStreet);
            yield return WalkTo(3.107f,12.62f,UnderStreet);
            yield return WalkTo(9.577f,12.62f,Catwalk);
            yield return WalkTo(9.469f,15.326f,Catwalk);
            yield return ActionAt();
            Check(s.keep.under.inlet,"Gallery valve "+Traveler.notice);
            yield return Wait(24);
            Check(keep.Headroom<.28f && s.keep.drain>.98f,"Inrush before gate");
            hunt.CameraYaw=-133;hunt.CameraPitch=24;
            yield return Still("16-returning",69);
            float part=s.keep.drain;
            Check(part>.19f && part<.85f && hunt.Save(),"Mid-fill save "+part);
            hunt.Leave();yield return Wait(10);Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(13);
            s=hunt.State;
            Check(s.keep.under.door==1 && s.keep.under.inlet && s.keep.drain<part && s.keep.drain>part-.111f &&
                s.keep.under.finds==15 && s.tide.winch==s.tide.works[2].id,"Lost lock state");
            yield return Wait(207);
            Check(s.keep.drain==0,"Incomplete return");
            yield return WalkTo(9.477f,3.241f,416);
            yield return WalkTo(7.64f,3.161f,416);
            yield return WalkTo(7.614f,-5.623f,416);
            yield return WalkTo(-2.813f,-5.864f,416);
            yield return ActionAt();
            yield return Wait(132);
            Check(s.keep.drain==1 && hunt.Keep.Headroom>2.41f,"Reset pump "+Traveler.notice);
            yield return WalkTo(-4,-5.671f,416);
            yield return WalkTo(-4,5.635f,420);
            yield return WalkTo(0,5.595f,420);
            yield return WalkTo(0,7.813f,420);
            yield return ActionAt();
            yield return WalkTo(0,13.14f);
            yield return WalkTo(-3.958f,12.638f);
            if(!s.keep.under.delivered)yield return ActionAt();
            if(!s.keep.under.delivered)yield return ActionAt();
            Check(s.keep.under.delivered && s.oreBank==5 && hunt.Keep.AtBoard && !hunt.Keep.OnBelt &&
                hunt.Keep.OpenChest>63.9f && s.wood==wood+5+8*s.loot,"Hand over old plates "+Traveler.notice);
            yield return Still("17-letters",10);
            yield return ActionAt();
            Check(s.Valid() && s.oreBank==5 && hunt.Save(),"Duplicate old copper");
            Debug.Log($"RUNE_SLUICE_OK taps={quick}+{longer} held={bound:F1} houses=3 switches=3 edge={edge:F6} gear={gear:F6} water={water:F6} part={part:F3} old=15 bank={s.oreBank}");
        }
    }
}
