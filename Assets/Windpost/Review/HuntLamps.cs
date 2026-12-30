using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntLamps()
        {
            Tap("hunt");hunt.Select(0);
            hunt.Begin(false,false,false);
            yield return Still("01-landfall",10);
            Check(hunt.Arriving && hunt.Tides.FerryPresent && !hunt.Tides.TwoLights,"Embarkation");
            Vector3 camera=hunt.Eye.transform.position;
            yield return Still("02-both",34);
            yield return Still("03-chixi",39);
            yield return Still("04-start",44);
            Check(!hunt.Arriving && (hunt.Eye.transform.position-camera).sqrMagnitude>8,"Crane to player");
            yield return Design(Part(Works.Dam,-3,22),"port.reserved");
            yield return WalkTo(2,16);
            yield return ActionAt();
            Check(hunt.Harbour.Ringing && Traveler.recorded,"Record bell");
            hunt.CameraYaw=52;hunt.CameraPitch=12;
            yield return Still("05-bell",6);
            yield return WalkTo(0,16);
            yield return ActionAt(1);
            hunt.CameraYaw=179;
            yield return Still("06-point",19);
            Debug.Log("RUNE_FIXTURE Crab cleared to isolate the register, full combat in hunt");
            hunt.State.fight.enemies[0].hp=0;
            yield return Wait(31);
            Check(hunt.Harbour.Extension>.22f && hunt.State.stage==2,"Slip feed");
            yield return WalkTo(1.45f,11.6f);
            hunt.CameraYaw=173;hunt.CameraPitch=24;
            yield return Still("07-slip",4);
            yield return ActionAt(3);
            yield return Still("08-letter",10);
            Check(hunt.Reading && hunt.Harbour.Extension==0,"Ticket");
            PlugIn();
            yield return Stroke(Key.L);
            yield return Still("09-notes",10);
            Check(hunt.PackVisible && hunt.Leaf==0,"Field book");
            yield return Stroke(Key.Digit3);
            yield return Still("10-merchant",2);
            yield return Stroke(Key.Digit4);
            yield return Still("11-guide",2);
            yield return Stroke(Key.L);
            Unplug();
            yield return Wait(10);
            yield return WalkTo(0,14);
            yield return WalkTo(-3,13);
            yield return ActionAt();
            hunt.CameraYaw=-100;hunt.CameraPitch=12;
            yield return Still("12-plates",23);
            var s=hunt.State;
            var p=s.port;
            Debug.Log("RUNE_FIXTURE Advance clock just before rain and midnight");
            s.time=158;yield return Wait(15);
            var initial=hunt.Harbour.Apprentice.root.position;
            s.time=293.3f;
            yield return Wait(127);
            yield return Still("13-awnings",11);
            float shift=Vector3.Distance(initial,hunt.Harbour.Apprentice.root.position);
            Check(hunt.Harbour.Covered && shift>1.97f,"Rain arrival "+shift);
            s.time=531;
            yield return WalkTo(1.36f,11.64f);
            hunt.CameraYaw=187;hunt.CameraPitch=21;
            Check(p.printed==0,"Premature ticket");
            for(int i=0;i<141 && !p.Pending;i++)yield return Wait(1);
            Check(p.printed==1 && p.Pending,"Midnight");
            yield return Still("14-midnight",30);
            int ore=s.oreBank;
            yield return ActionAt();
            yield return ActionAt();
            Check(p.copies==1 && !p.Pending && s.oreBank==ore+1 && hunt.Save(),"Duplicate original");
            hunt.Leave();yield return Wait(10);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(17);
            s=hunt.State;p=s.port;
            yield return ActionAt();
            Check(p.copies==1 && !p.Pending && s.oreBank==ore+1 && !hunt.Arriving,"Receipt replay");
            PlugIn();
            yield return Stroke(Key.L);yield return Stroke(Key.Digit2);
            yield return Still("15-journal",6);
            yield return Stroke(Key.L);Unplug();
            yield return WalkTo(0,14);
            yield return WalkTo(-1.25f,16.88f);
            hunt.CameraYaw=-18;hunt.CameraPitch=16;
            yield return Still("16-alone",9);
            Check(!hunt.Tides.TwoLights,"Lit too early");
            Debug.Log("RUNE_FIXTURE Reveal payment stage, hunt-reload follows the real ledger route");
            s.stage=10;
            yield return Wait(43);
            yield return Still("17-reunion",5);
            Check(hunt.Tides.TwoLights && s.Valid(),"Paired lights");
            s.time=972;yield return Wait(26);
            Check((initial-hunt.Harbour.Apprentice.root.position).magnitude<.17f,"No morning shift");
            s.time=979;yield return Wait(12);
            Check(gathering() && s.Valid(),"Rain shelter");
            bool gathering()=>hunt.World.town.weather==1 && (initial-hunt.Harbour.Apprentice.root.position).magnitude>1.97f;
            Debug.Log($"RUNE_LAMPS_OK original=1 copies={p.copies} deposit={s.oreBank-ore} shelter={shift:F3} moor={p.berth} lights=2 restore=1");
        }
    }
}
