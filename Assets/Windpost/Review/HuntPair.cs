using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator Until(string label,Func<bool> satisfied,float timeout=12f)
        {
            phase=label;
            float limit=Time.realtimeSinceStartup+timeout;
            while(!satisfied())
            {
                if(Time.realtimeSinceStartup>limit)
                {
                    var s=hunt.State;
                    throw new InvalidOperationException($"Timeout {label}, stage={s.stage} link={hunt.Link.Connected} guest={s.players[1].pos} host={s.players[0].pos} wood={s.wood} ore={s.oreBank} loot={s.loot} pilot={s.tide.pilot}");
                }
                yield return Wait(1);
            }
        }

        IEnumerator PairWalk(float x,float z)
        {
            var goal=new Vector2(x,z);
            for(int tick=0;tick<340;tick++)
            {
                Vector2 d=goal-Traveler.pos.Flat();
                if(d.magnitude<.33f)break;
                hunt.Driven=new HuntInput{move=Vector2.ClampMagnitude(d*1.35f,1)};
                yield return Wait(1);
            }
            hunt.Driven=default;
            yield return Wait(12);
            Check(Vector2.Distance(Traveler.pos.Flat(),goal)<.85f,"Pair walk "+Traveler.pos+" to "+goal);
        }

        IEnumerator PairResume(bool guest)
        {
            var s=hunt.State;
            Check(s.stage==4 && s.players[0].pos.y>100 && s.players[1].pos.y<3 &&
                s.players[1].weapon==2 && s.players[0].ore+s.players[1].ore==6 &&
                s.wood==77 && s.oreBank==1 && s.loot==1 && s.tide.works.Count==2 &&
                s.markOwner==1 && hunt.Tides.Sealed,"Disk world mismatch");
            float held=hunt.Tides.PoolLevel;
            if(!guest)
            {
                Application.targetFrameRate=10;
                yield return Wait(55);
                Application.targetFrameRate=60;
                Check(hunt.Link.Connected,"Low FPS disconnected");
                hunt.Driven=new HuntInput{mark=true};
            }
            yield return Until("host low fps",()=>hunt.State.markOwner==0,20);
            Debug.Log($"PAIR_LOW_RATE seat={hunt.Local} echo_ms={hunt.Link.Ping}");
            yield return Still("01-loaded",15);
            if(guest)hunt.Driven=BuildAt(0,6,24,2);
            yield return Until("remote demolition",()=>hunt.State.wood==81 && hunt.State.tide.works.Count==1);
            if(guest)
            {
                yield return Wait(15);
                hunt.Driven=BuildAt(0,6,24);
            }
            yield return Until("remote repair",()=>hunt.Tides.Sealed && hunt.State.wood==77);
            if(!guest){yield return PairWalk(0,7.6f);yield return ActionAt();}
            yield return Until("return from keep",()=>hunt.State.players[0].pos.y<3);
            if(!guest)
            {
                yield return PairWalk(-2.6f,12.25f);
                hunt.State.players[0].hp=0;
            }
            yield return Until("knocked down",()=>hunt.State.players[0].hp<=0);
            if(guest)hunt.Driven=new HuntInput{interact=true};
            yield return Until("rescued",()=>hunt.State.players[0].hp==55);
            yield return Still("02-rescue");
            yield return PairWalk(guest?.65f:-.34f,4.52f);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("both in keep",()=>hunt.State.players[0].pos.y>100 && hunt.State.players[1].pos.y>100);
            yield return PairWalk(guest?-4:4,5.6f);
            yield return PairWalk(guest?-4:4,-5.7f);
            yield return Until("two floors",()=>hunt.State.players[0].pos.y>423.7f && hunt.State.players[1].pos.y<416.3f);
            hunt.CameraYaw=guest?92:0;
            yield return Still("03-floors",22);
            Debug.Log($"PAIR_FLOORS seat={hunt.Local} host_y={hunt.State.players[0].pos.y:F2} guest_y={hunt.State.players[1].pos.y:F2}");
            Debug.Log($"PAIR_RELOAD_OK seat={hunt.Local} held={held:F3} works={hunt.State.tide.works.Count} wood={hunt.State.wood} rescued={hunt.State.players[0].hp} ping_ms={hunt.Link.Ping}");
            if(!guest){hunt.Save();yield return Wait(50);}
        }

        IEnumerator HuntPair()
        {
            Time.captureFramerate=0;
            Application.targetFrameRate=60;
            bool guest=Has("--hunt-guest") || Has("--hunt-guest-reload");
            bool reload=Has("--hunt-host-reload") || Has("--hunt-guest-reload");
            Tap("hunt");
            hunt.Select(reload?4:guest?1:0);
            string path=Path.Combine(proofDir,"..",reload?"hunt-host-reload":"hunt-host","invitation");
            if(guest)yield return ReadRoom(path);
            hunt.Begin(reload && !guest,true,guest);
            if(!guest)PublishRoom(path);
            yield return Until("pair join",()=>hunt.Link.Connected && hunt.State.players[1].active,28);
            Check(hunt.State.players[1].role==1 && hunt.State.players[0].role==0,"Independent roles");
            if(reload)
            {
                yield return PairResume(guest);
                yield break;
            }
            if(!guest)yield return ActionAt(1);
            yield return Until("pair story",()=>hunt.State.stage>=1);
            hunt.Driven=BuildAt(0,6,24);
            yield return Wait(7);
            yield return Until("shared build",()=>hunt.State.tide.works.Count==1);
            Check(hunt.State.wood==76,"Double charge");
            // Wait for both processes to observe the single shared foundation.
            // The first window can be redrawing when its partner is ready to add the gate.
            if(!guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("foundation seen by host",()=>hunt.State.markOwner==0);
            if(guest)hunt.Driven=BuildAt(1,10,24);
            yield return Until("guest gate",()=>hunt.Tides.Sealed);
            yield return Still("01-together",3);
            Check(hunt.State.wood==69,"Materials for both pieces");
            float next=0;
            for(int tick=0;tick<500 && !hunt.Combat.Cleared;tick++)
            {
                var e=hunt.State.fight.enemies[0];
                var dir=(e.pos-Traveler.pos).Flat();
                var input=new HuntInput{yaw=Mathf.Atan2(dir.x,dir.y)*Mathf.Rad2Deg};
                if(dir.magnitude>(guest?3:1.4f))input.move=dir.normalized;
                if(hunt.State.time>=next)
                {
                    input.attack=true;
                    next=hunt.State.time+.53f;
                }
                hunt.Driven=input;
                yield return Wait(1);
            }
            hunt.Driven=default;
            yield return Until("pair kill",()=>hunt.State.stage==2);
            Check(hunt.State.fight.duel[0].series>0 && hunt.State.fight.duel[1].series>0,"Missing attacks");
            Debug.Log($"PAIR_BATTLE seat={hunt.Local} hp={hunt.State.fight.enemies[0].hp} actions={hunt.State.fight.duel[0].series}/{hunt.State.fight.duel[1].series}");
            yield return Wait(24);
            yield return PairWalk(guest?-3.25f:-2.24f,guest?13.03f:11.85f);
            if(guest)hunt.Driven=new HuntInput{switchWeapon=true,mark=true};
            yield return Until("guest weapon",()=>hunt.State.players[1].weapon==2);
            yield return Until("both at chest",()=>Vector2.Distance(hunt.State.players[0].pos.Flat(),new Vector2(-3,12))<1.81f);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("shared chest",()=>hunt.State.loot==1);
            yield return Wait(15);
            Check(hunt.State.wood==77 && hunt.State.players[0].ore+hunt.State.players[1].ore==7,"Duplicate reward");
            if(guest)hunt.Driven=BuildAt(1,10,24,3);
            yield return Until("open",()=>hunt.State.tide.works[1].aperture>.92f);
            if(guest)hunt.Driven=new HuntInput{share=true};
            yield return Until("ore delivered",()=>hunt.State.oreBank==1);
            if(!guest)hunt.Driven=BuildAt(1,10,24,3);
            yield return Until("close",()=>!hunt.Tides.GateOpen && hunt.Tides.Sealed);
            int ore=hunt.State.players[1].ore;
            Debug.Log($"PAIR_BEFORE seat={hunt.Local} ore={ore} gate={hunt.Tides.GateOpen} wood={hunt.State.wood} net={hunt.Link.Packets} ping={hunt.Link.Ping}");
            yield return Still("02-supplies");
            if(guest)
            {
                hunt.Link.Disconnect();
                yield return Until("rejoin",()=>hunt.Link.Connected && hunt.State.stage>=3);
            }
            else
            {
                yield return Until("left",()=>!hunt.State.players[1].active);
                yield return PairWalk(1.22f,10.72f);
                yield return ActionAt(3);
                Check(!hunt.State.players[1].active,"Story must progress in absence");
                yield return Until("reconnected",()=>hunt.Link.Connected && hunt.State.players[1].active);
                yield return PairWalk(0,4.53f);
                yield return ActionAt(4);
            }
            yield return Until("separate spaces",()=>hunt.State.players[0].pos.y>100 && hunt.State.stage==4);
            var s=hunt.State;
            Check(s.players[1].pos.y<3 && s.players[1].ore==ore && s.players[1].weapon==2 &&
                s.wood==77 && s.loot==1 && s.tide.works.Count==2 && s.oreBank==1 && hunt.Tides.Sealed,"Rejoin consistency");
            yield return Still("03-rejoin");
            Debug.Log($"PAIR_OK seat={hunt.Local} chapter={s.stage} weapon={s.players[1].weapon} ore={ore} bank={s.oreBank} loot={s.loot} wood={s.wood} area={hunt.Tides.PoolArea} water={hunt.Tides.PoolLevel:F3} packets={hunt.Link.Packets} echo_ms={hunt.Link.Ping} bytes={hunt.Link.LastBytes}");
            if(!guest){hunt.Save();yield return Wait(50);}
        }
    }
}
