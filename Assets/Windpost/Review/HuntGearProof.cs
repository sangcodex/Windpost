using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntGearProof()
        {
            Tap("hunt");
            var keys=InputSystem.AddDevice<Keyboard>();
            hunt.DeviceProof=true;
            IEnumerator PressKey(params Key[] list)
            {
                InputSystem.QueueStateEvent(keys,new KeyboardState(list));
                yield return Wait(2);
                InputSystem.QueueStateEvent(keys,new KeyboardState());
                yield return Wait(2);
            }
            yield return Wait(5);
            yield return PressKey(Key.Digit4);
            yield return PressKey(Key.V);
            yield return PressKey(Key.F);
            Check(Traveler.role==3 && Traveler.appearance==4 && Traveler.weapon==4,"Wardrobe keys");
            hunt.Begin(false,false,false);
            yield return Wait(12);
            var s=hunt.State;
            var h=Traveler;
            var gear=h.gear;
            var wrong=new GearOrder{action=GearAction.Temper};
            Check(!GearRules.Apply(s,0,wrong,GearPlace.Road,out _) && h.ore==2,"Road as workshop");
            // Isolated fixture for armament tests. The continuous journey walks this route.
            s.stage=4;
            hunt.Warp(0,new Vector3(8,420.1f,5.58f));
            h.fish=3;
            s.oreBank=2;
            gear.Wear(4,45);
            yield return Wait(15);
            yield return PressKey(Key.E);
            Check(hunt.PackVisible && h.level==1 && h.ore==2,"Smith opens without spending");
            yield return Still("01-smith");
            yield return PressKey(Key.U);
            Check(h.level==2 && h.ore==1 && s.keep.strikes==1,"Temper");
            Check(!GearRules.Apply(s,0,wrong,GearPlace.Smith,out _) && h.ore==1,"Replay bought a second level");
            yield return PressKey(Key.R);
            Check(gear.edge[4]==100 && h.ore==0 && s.oreBank==2,"Repair");
            yield return PressKey(Key.Digit1);
            yield return PressKey(Key.Enter);
            Check(h.weapon==0,"Choose sword");
            yield return PressKey(Key.Tab);
            yield return PressKey(Key.Digit3);
            yield return PressKey(Key.Enter);
            Check(gear.marks[0]==0 && s.oreBank==2,"No implicit shared spending");
            yield return PressKey(Key.H);
            yield return PressKey(Key.Enter);
            Check(gear.marks[0]==Engraving.Ember && s.oreBank==1 && gear.Own(Engraving.Ember),"Mold payment");
            yield return PressKey(Key.Digit1);
            yield return PressKey(Key.Enter);
            yield return PressKey(Key.Digit3);
            yield return PressKey(Key.Enter);
            Check(gear.marks[0]==Engraving.Ember && s.oreBank==1,"Paid twice for one mold");
            yield return Still("02-engraving");
            yield return PressKey(Key.Tab);
            yield return PressKey(Key.Digit4);
            yield return PressKey(Key.Enter);
            Check(gear.pin==Brooch.Anchor && s.oreBank==0,"Brooch");
            yield return Still("03-brooch");
            yield return PressKey(Key.Tab);
            yield return PressKey(Key.Digit2);
            yield return PressKey(Key.Enter);
            Check(h.appearance==1 && h.role==3 && h.weapon==0,"Independent apparel");
            yield return PressKey(Key.Tab);
            yield return PressKey(Key.Digit3);
            Check(h.fish==1 && h.ore==1,"Barter");
            yield return PressKey(Key.Digit1);
            Check(s.oreBank==1 && h.ore==0,"Deposit");
            yield return PressKey(Key.Digit2);
            Check(s.oreBank==0 && h.ore==1,"Withdraw");
            yield return PressKey(Key.I);
            hunt.Warp(0,new Vector3(-8,420.07f,3.38f));
            yield return Wait(15);
            yield return PressKey(Key.I);
            yield return PressKey(Key.Digit4);
            Check(h.fish==0 && h.supplies==5,"Cook");
            yield return Still("04-kitchen");
            yield return PressKey(Key.I);
            InputSystem.RemoveDevice(keys);
            hunt.DeviceProof=false;
            hunt.Warp(0,new Vector3(0,1.24f,11.42f));
            h.yaw=180;
            yield return Wait(4);
            var crab=s.fight.enemies[0];
            hunt.Driven=new HuntInput{attack=true,yaw=180};
            yield return Wait(10);
            Check(crab.burning>0 && gear.edge[0]==99 && gear.edge[4]==100,"Engraved weapon wear");
            yield return Still("05-ember",1);
            float hp=crab.hp;
            yield return Wait(17);
            Check(crab.hp<hp,"Burn damage");
            Check(hunt.Save(),"Save forged equipment");
            hunt.Leave();yield return Wait(10);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(9);
            var loaded=Traveler;
            Check(loaded.gear.edge[0]==99 && loaded.gear.pin==Brooch.Anchor && loaded.ore==1 &&
                loaded.gear.Mark(0)==Engraving.Ember && loaded.appearance==1 && loaded.weapon==0 && loaded.level==2,
                "Load forged equipment");
            var seats=new HuntState{oreBank=1,guestKnown=true};
            seats.players[1]=Hunter.Start(3,1);
            var last=new GearOrder{action=GearAction.Temper,shared=true};
            foreach(var person in seats.players)person.ore=0;
            Check(GearRules.Apply(seats,0,last,GearPlace.Smith,out _) &&
                !GearRules.Apply(seats,1,last,GearPlace.Smith,out _) && seats.oreBank==0 &&
                seats.players[1].level==1 && seats.players[0].level==2,"Last shared ore");
            Debug.Log("RUNE_GEAR_OK keys=1 temper=1 repair=1 mark=1 replay=1 wear=1 burn=1 brooch=1 dinner=1 disk=1");
        }
    }
}
