using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator AtCoast(float x,float z,float yaw,float pitch=15)
        {
            hunt.Driven=default;
            hunt.Warp(0,hunt.World.field.Place(new Vector2(x,z),.043f));
            Traveler.yaw=hunt.CameraYaw=yaw;
            hunt.CameraPitch=pitch;
            yield return Wait(11);
        }

        IEnumerator HuntWildsProof()
        {
            Tap("hunt");
            hunt.Select(4,4,0);
            hunt.Begin(false,false,false);
            yield return Wait(13);
            var s=hunt.State;
            var salvage=s.salvage;
            var h=Traveler;
            var beast=s.fight.enemies[3];
            var d=s.fight.duel[0];
            var keys=InputSystem.AddDevice<Keyboard>();
            var mouse=InputSystem.AddDevice<Mouse>();
            IEnumerator Press(Key key,int after=2)
            {
                hunt.DeviceProof=true;
                InputSystem.QueueStateEvent(keys,new KeyboardState(key));
                yield return Wait(1);
                InputSystem.QueueStateEvent(keys,new KeyboardState());
                yield return Wait(after);
                hunt.DeviceProof=false;
            }
            IEnumerator Click(int after=14)
            {
                hunt.DeviceProof=true;
                InputSystem.QueueStateEvent(mouse,new MouseState().WithButton(MouseButton.Left));
                yield return Wait(1);
                InputSystem.QueueStateEvent(mouse,new MouseState());
                yield return Wait(after);
                hunt.DeviceProof=false;
            }
            yield return WalkTo(-3.65f,15.94f);
            yield return WalkTo(-4.18f,12.58f);
            yield return WalkTo(-11.76f,12.58f);
            hunt.CameraYaw=0;
            yield return WalkTo(-12.18f,14.14f);
            yield return Still("01-beach");
            yield return Click();
            Check(salvage.Gone(Repair.Driftwood),"Plain sword did not touch crate "+d.point+" "+d.effect);
            int wood=s.wood;
            yield return Press(Key.E);
            yield return Press(Key.E);
            Check(s.wood==wood+5 && salvage.Taken(Repair.Driftwood),"Repeated salvage payout");
            yield return Still("02-recovered");
            yield return AtCoast(-15,-13.42f,0);
            for(int j=0;j<68 && beast.wind<=0;j++)yield return Wait(1);
            Check(beast.wind>0,"Boar telegraph at "+beast.pos+" e "+beast.yaw);
            Debug.Log($"RUNE_BEAST yaw={beast.yaw} at={beast.pos} target={h.pos} wind={beast.wind}");
            yield return Still("03-wind",6);
            while(beast.wind>.293f)yield return Wait(1);
            hunt.Driven=new HuntInput{dodge=true,move=Vector2.left,yaw=0};
            yield return Wait(1);
            hunt.Driven=default;
            yield return Wait(23);
            hunt.CameraYaw=143;
            yield return Still("04-ram",6);
            Debug.Log($"RUNE_RAM pos={beast.pos} player={h.pos} rush={beast.rush} stun={beast.stun} broken={salvage.broken}");
            Check(beast.stun>0 && salvage.Gone(Repair.Breaker),"Lure through the wall");
            yield return AtCoast(-15,-15.84f,177);
            yield return ActionAt();
            Check(salvage.Taken(Repair.Breaker),"Cracked chamber");
            yield return Still("05-courier");
            yield return AtCoast(-2,-17.39f,180);
            yield return Press(Key.Q,13);
            Check(salvage.fuse>0,"Fire cast missed tinder "+h.pos);
            yield return Still("06-match",8);
            yield return Wait(61);
            Check(salvage.Gone(Repair.Powder),"Oil did not burn");
            yield return WalkTo(-2,-18.65f,1.31f);
            yield return Press(Key.E);
            Check(salvage.Taken(Repair.Powder),"Read water mark");
            yield return AtCoast(14.62f,.75f,-90);
            yield return Press(Key.G);
            Check(h.recorded && h.voice==Voice.Glass,"Record chime "+hunt.Prompt);
            yield return Still("07-glass");
            yield return AtCoast(-7.9f,-17.27f,0);
            yield return Press(Key.G);
            Check(!h.recorded && salvage.Gone(Repair.Treasury),"Resonant door");
            yield return Press(Key.E);
            yield return Still("08-treasury",16);
            Check(salvage.Taken(Repair.Treasury) && s.oreBank==5,"Collect below tower");
            yield return AtCoast(16,-10.05f,180,-9);
            yield return Press(Key.F);
            Check(h.weapon==1,"F to bow");
            yield return Still("09-aim");
            yield return Click(12);
            yield return Still("10-drop",3);
            Check(salvage.Gone(Repair.Rigging) && salvage.falling>0,"Shot missed at "+d.point+" aim "+d.aim);
            yield return Wait(28);
            yield return WalkTo(17.33f,-10.05f);
            yield return WalkTo(17.33f,-14f);
            yield return WalkTo(16.19f,-14.31f);
            yield return ActionAt();
            Check(salvage.Taken(Repair.Rigging),"Coffer on the ground");
            yield return Still("11-supper");
            yield return AtCoast(4.1f,12.84f,90);
            var start=h.pos;
            yield return Press(Key.X);
            Check(h.rope.hooked,"Grapple willow "+h.notice);
            yield return Still("12-line",4);
            yield return Press(Key.X);
            float run=(h.pos-start).magnitude;
            Check(!h.rope.hooked && run>.77f && run<4,"Partial pull and detach "+run);
            yield return Wait(11);
            yield return Press(Key.X,34);
            Check(!h.rope.hooked && h.pos.x>9,"Full grapple x "+h.pos.x);
            yield return AtCoast(-10.92f,13.01f,66);
            var across=new Vector3(-6.4f,h.pos.y+.59f,15);
            Check(Physics.Linecast(h.pos+Vector3.up*.59f,across,out var post,~((1<<8)|(1<<4)),
                QueryTriggerInteraction.Ignore) && post.collider.name=="Market","Missing fabric booth obstruction");
            yield return Press(Key.X);
            Check(!h.rope.hooked,"Grapple through stall "+h.rope.pin);
            Check(s.Valid() && hunt.Save(),"Salvage save");
            InputSystem.RemoveDevice(mouse);
            InputSystem.RemoveDevice(keys);
            hunt.Leave();yield return Wait(9);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(11);
            var next=hunt.State;
            Check(next!=s && next.salvage.broken==salvage.broken && next.salvage.looted==salvage.looted &&
                next.wood==s.wood && Traveler.ore==h.ore,"Salvage history on disk");
            yield return AtCoast(-12.18f,14.14f,0);
            yield return ActionAt();
            Check(next.wood==s.wood,"Driftwood double loot on reload");
            Debug.Log($"RUNE_WILDS_OK broken={salvage.broken} loot={salvage.looted} ore={h.ore} wood={s.wood} hook={run:F2} disk=1");
        }
    }
}
