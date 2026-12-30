using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        static readonly float[] Taps={.088f,.242f,.787f,1.056f,1.336f,1.628f,1.915f};
        const float Unlock=2.216f;
        readonly Pulse[] echoes={new Pulse(),new Pulse(),new Pulse()};
        int heard,litPins;
        internal int KnockCount=>heard;
        internal int LatchLights=>litPins;
        internal bool ByWell(Hunter h)=>g.State.stage>=6 && h.active && h.hp>0 && !h.AtRest &&
            ((h.pos-Origin-V(-9.53f,0,7.022f)).sqrMagnitude<5.51f ||
             (h.pos-Origin-V(-9.291f,-4,5.164f)).sqrMagnitude<4.49f);

        sealed class Pulse
        {
            public Vector3 at;
            public float start=-1;
            public int cursor;
            public void Begin(float t,Vector3 at)
            {
                start=t;cursor=0;this.at=at;
            }
        }

        internal void RepeatSignal(Hunter h)
        {
            // The audio event goes through the same per-seat counter as bell or glass.
            int j=h==g.State.players[0]?0:1;
            echoes[j].Begin(g.State.time,h.runePoint+Vector3.up*.994f);
        }

        internal void ReturnSignal(int seat)
        {
            var s=g.State;
            var h=s.players[seat];
            ref var u=ref s.keep.under;
            if(!AtLatch(h)){g.Notify(seat,"lock.air");return;}
            if(u.unlatched>0){g.Notify(seat,"lock.known");return;}
            u.unlatched=s.time;
            g.Notify(seat,"lock.opening");
        }

        void SoundKnocks(float t)
        {
            var s=g.State;
            float knock=s.keep.under.knock;
            var bottom=Origin+V(-9.408f,-2.936f,6.594f);
            var top=Origin+V(-9.408f,.956f,7.123f);
            var me=s.players[g.Local];
            if(knock>0 && echoes[2].start!=knock && t-knock<.38f)echoes[2].Begin(knock,top);
            for(int j=0;j<echoes.Length;j++)
            {
                var pulse=echoes[j];
                float elapsed=t-pulse.start;
                if(pulse.start<0 || elapsed<0 || elapsed>2.415f)continue;
                var p=j==2 && me.pos.y<418?bottom:pulse.at;
                while(pulse.cursor<Taps.Length && elapsed>=Taps[pulse.cursor])
                {
                    int n=pulse.cursor++;
                    if(elapsed-Taps[n]>.162f || (p-me.pos).sqrMagnitude>90)continue;
                    LocalSound("wood",p,n<2?1.417f:.716f,n<2?.776f:1,9.514f);
                    heard++;
                }
                if(pulse.cursor==0 || (p-me.pos).sqrMagnitude>136)continue;
                float phase=Clamp01((elapsed-Taps[pulse.cursor-1])*3.247f);
                var fx=g.Combat.Glint;
                var tint=pulse.cursor<=2?Cool:Warm;
                fx.Ring(p,0,360,.042f+phase*.526f,.026f*(1-phase),tint,(1-phase)*.822f,18);
            }
        }

        void KnockDoor(int seat)
        {
            var h=g.State.players[seat];
            h.Act(Chore.Reach);
            h.yaw=0;
            LocalSound("wood",lockFrame.position+Vector3.up,1.05f,.483f);
            g.Notify(seat,g.State.keep.under.unlatched>0?"lock.known":"lock.hint");
        }

        void LiftLantern(int seat)
        {
            var h=g.State.players[seat];
            ref var u=ref g.State.keep.under;
            if(u.door<.98f){g.Notify(seat,"lock.hint");return;}
            h.Act(Chore.Gather);
            h.yaw=-90;
            if((u.finds&8)!=0){g.Notify(seat,"lock.after");return;}
            u.finds|=8;
            u.carrier=seat;
            g.Notify(seat,"lock.found");
            g.Sound("chime",.83f);
        }

        internal bool ReturnParcel(int i,bool rack=false)
        {
            var s=g.State;
            ref var u=ref s.keep.under;
            if(u.finds==0)return false;
            if(u.delivered){g.Notify(i,"lock.restored");return true;}
            if(u.finds<15)
            {
                g.Notify(i,(u.finds&8)==0?"lock.noLamp":"lock.noNotes");
                return true;
            }
            if(s.oreBank>HuntState.MaxStock-3){g.Notify(i,"gear.full");return true;}
            var bearer=s.players[u.carrier];
            if(u.carrier!=i && bearer.active && (bearer.pos-s.players[i].pos).sqrMagnitude>2.75f*2.75f)
            {
                g.Notify(i,"lock.together");
                return true;
            }
            s.oreBank+=3;
            u.delivered=true;
            s.players[i].Act(Chore.Letter);
            g.Notify(i,rack?"lock.left":"lock.reunited");
            g.Sound("chime",1.19f);
            return true;
        }
    }
}
