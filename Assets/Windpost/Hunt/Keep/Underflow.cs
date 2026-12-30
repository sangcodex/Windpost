using System;
using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    [Serializable]
    public struct Underflow
    {
        public bool primed,inlet,delivered;
        public float opening,turned,selected;
        public float knock,unlatched,book,door;
        public int finds,carrier;
        public float keyCut,salvaged;

        public bool Valid=>opening>=0 && opening<=1 && Time(turned) && Time(selected) &&
            Time(knock) && Time(unlatched) && Time(book) && (uint)finds<=15 && (!delivered || finds==15) &&
            door>=0 && door<=1 && (door==0 || unlatched>0) && (uint)carrier<=1 &&
            Time(keyCut) && Time(salvaged) && (salvaged==0 || keyCut>0 && salvaged>=keyCut);
        static bool Time(float x)=>x>=0 && x<1e9f;

        // A stepped sump, separate from the player's coast. As the street and
        // raised catwalk emerge, less horizontal area remains flooded.
        internal const float Street=-4.446f,Dry=-4.57f,Full=-2.425f;
        const float Drains=31,Shops=185,Arcade=224;
        const float Toe=(Street-Dry)*Drains,Apron=Toe+(-4-Street)*Shops;
        internal const float Capacity=Apron+(Full+4)*Arcade;
        internal static float Level(float drained)
        {
            float v=(1-drained)*Capacity;
            if(v<=Toe)return Dry+v/Drains;
            if(v<=Apron)return Street+(v-Toe)/Shops;
            return -4+(v-Apron)/Arcade;
        }

        internal static bool Downstream(Vector3 p)
        {
            if(p.y>419.661f || p.y<413)return false;
            if(Abs(p.x)<2.773f && p.z> -3.684f && p.z<9.03f)return true;
            if(p.z<=8.7f || p.z>20.59f || Abs(p.x)>11.22f)return false;
            // The street continues UNDER the timber gallery, including beneath
            // the second pump. Only exempt feet on the dry side of its railing.
            bool spur=p.z>11.296f && p.z<14.004f;
            return p.x<(spur?8.845f:8.038f) || p.y<420+Full+.11f;
        }

        internal static bool Occupied(HuntState s)
        {
            foreach(var h in s.players)if(h.active && Downstream(h.pos))return true;
            return false;
        }

        internal void Advance(HuntState s,float dt,float seconds,float sea)
        {
            var k=s.keep;
            bool open=s.stage>=9;
            if(!primed){opening=open && k.drain>=1?1:0;primed=true;}
            if(!open)return;
            if(inlet && Occupied(s))inlet=false;
            if(inlet)
            {
                opening=MoveTowards(opening,0,dt/.873f);
                if(opening>0)return;
                // The supply pipe taps the outer sea, above the overflow lip.
                float head=sea-1.2f-Level(k.drain);
                k.drain=MoveTowards(k.drain,0,Sqrt(Max(0,head/2.16f))*dt/6.28f);
            }
            else
            {
                k.drain=MoveTowards(k.drain,1,dt/seconds);
                if(Level(k.drain)<-4.028f)opening=MoveTowards(opening,1,dt/.669f);
            }
        }
    }

    sealed partial class HuntKeep
    {
        internal float Waterline=>Underflow.Level(g.State.keep.drain);
        internal float GateRise=>g.State.keep.under.opening*Opening;
        internal float Headroom=>bars.center.y-bars.size.y*.5f+4;
        internal float GearAngle=>wheel.localEulerAngles.z;
        internal float DriveAngle=>pinion.localEulerAngles.z;

        internal void Recover(int seat)
        {
            var s=g.State;
            var h=s.players[seat];
            if(!h.active)return;
            RecoverGuest(seat);
            ClearFurniture(seat,h);
            if(TouchesLeaf(h,s.keep.under.door))
            {
                g.Warp(seat,Origin+V(LockX+seat*.63f,-3.954f,-2.331f));
                return;
            }
            if(!Underflow.Downstream(h.pos))return;
            if(s.keep.drain<1 || s.keep.under.inlet || s.keep.under.opening<.98f || s.stage<9)
            {
                g.Warp(seat,Origin+V(.64f*seat,-3.954f,-4.486f));
                g.Notify(seat,"lock.return");
            }
        }

        void Pump(int i)
        {
            var s=g.State;
            ref var u=ref s.keep.under;
            if(s.stage<9){g.Notify(i,"keep.turn");return;}
            if(s.time-u.turned<.565f && u.turned>0){g.Notify(i,"keep.busy");return;}
            if(!u.inlet && Underflow.Occupied(s)){g.Notify(i,"lock.occupied");return;}
            u.inlet=!u.inlet;
            u.turned=s.time;
            s.players[i].Act(Chore.Lever);
            s.players[i].yaw=s.players[i].pos.z>11?90:180;
            g.Sound("build",.659f);
            g.Notify(i,u.inlet?"lock.fill":"lock.empty");
        }

        void SelectGate(int seat)
        {
            var s=g.State;
            if(s.stage<9){g.Notify(seat,"lock.first");return;}
            ref var u=ref s.keep.under;
            if(s.time-u.selected<.28f && u.selected>0){g.Notify(seat,"keep.busy");return;}
            if(!g.Tides.CycleWinch(seat)){g.Notify(seat,"keep.repair");return;}
            u.selected=s.time;
            s.players[seat].Act(Chore.Lever);
            s.players[seat].yaw=180;
            g.Sound("wood",1.24f,.61f);
        }

        void Winch(int seat)
        {
            var s=g.State;
            var k=s.keep;
            var h=s.players[seat];
            h.Act(Chore.Lever);h.yaw=180;
            if(s.stage<8){g.Notify(seat,"keep.reservoir");return;}
            if(s.stage==8)
            {
                if(!g.Tides.OpenGate(seat)){g.Notify(seat,"keep.repair");return;}
                g.Story(9);
                k.under.turned=s.time;
                g.Sound("splash",.67f);
            }
            else if(g.Tides.RemoteGate(seat))
            {
                k.crank=Repeat(k.crank+1,360);
                g.Notify(seat,g.Tides.GateOpen?"keep.open":"keep.closed");
                g.Sound("build",.69f);
            }
            else if(s.tide.works.TrueForAll(w=>!w.Sluice))g.Notify(seat,"keep.repair");
        }

        int lastWinch=-1,lastSetting,lastMark;
        string caption;
        string GatePrompt()
        {
            var gate=g.Tides.Linked;
            if(gate==null)return g.T("keep.repair");
            int mark=RoundToInt(gate.aperture*100);
            if(gate.id!=lastWinch || mark!=lastMark || lastSetting!=gate.Setting)
            {
                lastWinch=gate.id;lastMark=mark;lastSetting=gate.Setting;
                caption=g.T("lock.current",gate.id,gate.at.x,gate.at.y,mark);
            }
            return caption;
        }
    }

    public sealed partial class HuntTides
    {
        internal Wharf Linked=>State.winch>0?ById(State.winch):null;

        internal bool CycleWinch(int seat)
        {
            if(!game.Host)return false;
            Wharf following=null,first=null;
            foreach(var w in State.works)
            {
                if(!w.Sluice)continue;
                if(first==null || first.id>w.id)first=w;
                if(w.id>State.winch && (following==null || following.id>w.id))following=w;
            }
            var next=following??first;
            if(next==null)return false;
            State.winch=next.id;
            State.Changed();
            game.State.marker=next.at.Up(Max(next.Crest,Level(next.at)));
            game.State.markOwner=seat;
            game.Notify(seat,"lock.select");
            return true;
        }
    }
}
