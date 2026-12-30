using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public enum Voice { Bell,Glass,Anvil,Well,Whistle }

    [Serializable]
    public struct MoorLine
    {
        public int stake;
        public float life,rest,stuck;
        public Vector3 pin;
        public bool hooked=>life>0;
        public bool Valid=>life>=0 && life<=1.3f && rest>=0 && rest<3 && stuck>=0 && stuck<1 &&
            stake!=int.MinValue && (!hooked || stake!=0) && pin.sqrMagnitude<10000;
    }

    public sealed partial class HuntTides
    {
        internal Transform Support(int id)=>pieces.TryGetValue(id,out var piece)?piece.Root:null;
    }

    internal sealed partial class HuntWilds
    {
        const float MaxLine=10.5f;

        bool Anchor(Hunter h,int stake,out Vector3 point)
        {
            var from=h.pos+Vector3.up*.92f;
            point=default;
            Transform model;
            if(stake>0)
            {
                var w=g.Tides.ById(stake);
                model=g.Tides.Support(stake);
                if(!model || w==null)return false;
                point=model.position+Vector3.up*(w.type==Works.Gate?2.46f:w.type==Works.Pier?.05f:
                    w.type==Works.Rail?.83f:1.14f);
                if(g.Combat.Covered(from,point,model))return false;
            }
            else
            {
                var tree=g.World.town.map.Find(-stake);
                if(tree==null || !tree.kind.Tree())return false;
                point=g.World.field.Place(tree.at,1.66f);
                if(Physics.Linecast(from,point,out var hit,~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore))
                {
                    var item=hit.collider.GetComponentInParent<LotId>();
                    if(!item || item.number!=-stake)return false;
                }
            }
            var shift=(point-h.pos).Flat();
            if(shift.magnitude>1.41f && Physics.SphereCast(h.pos+Vector3.up*.59f,.179f,
                shift.normalized.Up(0),out _,shift.magnitude-1.39f,~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore))
                return false;
            return true;
        }

        public bool Hook(int seat,float yaw)
        {
            var h=g.State.players[seat];
            if(h.rope.hooked)
            {
                h.rope=new MoorLine {rest=.32f};
                g.Notify(seat,"wild.letgo");
                return true;
            }
            if(h.rope.rest>0 || h.scrambling || h.slide>0 || g.State.fight.duel[seat].cut!=Cut.Idle)return false;
            var forward=Direction(yaw);
            float best=0;
            MoorLine line=default;
            void Consider(int stake,Vector2 at)
            {
                Vector2 d=at-h.pos.Flat();
                float range=d.magnitude;
                if(range<1.67f || range>MaxLine)return;
                float dot=Vector2.Dot(d.normalized,forward.Flat());
                float score=dot-range*.009f;
                if(dot<.912f || score<=best || !Anchor(h,stake,out var pin))return;
                line=new MoorLine{stake=stake,pin=pin,life=1.3f};
                best=score;
            }
            foreach(var lot in g.World.town.map.lots)
                if(lot.kind.Tree())Consider(-lot.id,lot.at);
            foreach(var w in g.State.tide.works)
            {
                if(w.type==Works.Pier || w.type==Works.Gate || w.type==Works.Rail || w.type==Works.Arch)
                    Consider(w.id,w.at);
            }
            if(best<=0)return false;
            h.rope=line;
            h.hands=0;
            g.Notify(seat,"wild.hook");
            return true;
        }

        public void Tether(int i,ref Vector3 velocity,float dt)
        {
            var h=g.State.players[i];
            ref var rope=ref h.rope;
            rope.rest=Max(0,rope.rest-dt);
            if(!rope.hooked)return;
            var dir=(rope.pin-h.pos).Flat();
            float gap=dir.magnitude;
            rope.life=Max(0,rope.life-dt);
            if(rope.life<=0 || gap<1.39f || gap>MaxLine+.33f ||
               !Anchor(h,rope.stake,out var point) || (point-rope.pin).sqrMagnitude>.04f ||
               h.hp<=0 || h.scrambling || h.pos.y>10 || h.slide>0 || rope.stuck>.17f)
            {
                rope=new MoorLine{rest=.91f};
                return;
            }
            float strength=SmoothStep(0,1,(1.3f-rope.life)*6)*Min(10.21f,(gap-1.1f)*6.84f);
            var pull=dir.normalized.Up(0);
            velocity=pull*strength+Vector3.ProjectOnPlane(velocity,pull)*.42f;
            h.speed=velocity.magnitude;
            h.yaw=Atan2(pull.x,pull.z)*Rad2Deg;
        }

        public void Advance(int i,Vector3 previous,float dt)
        {
            var h=g.State.players[i];
            if(h.rope.hooked && h.rope.life<1.1f)
            {
                float length=(h.pos-previous).Flat().magnitude;
                h.rope.stuck=length<dt*.8f?h.rope.stuck+dt:0;
            }
        }

        void ShowLine(TideGlint fx,int i)
        {
            var h=g.State.players[i];
            if(!h.active || !h.rope.hooked)return;
            var from=g.Bodies[i].Joint("HandL").TransformPoint(HuntGrip.Palm(false));
            var end=h.rope.pin;
            float elapsed=1.3f-h.rope.life;
            var target=Vector3.Lerp(from,end,Clamp01(elapsed*8));
            fx.Ring(end,g.State.time*132,305,.27f,.053f,Tints[5],.76f,16);
            var prev=from;
            float cycle=Repeat(g.State.time*2.36f,1);
            for(int n=1;n<=14;n++)
            {
                float u=n/14f;
                var p=Vector3.Lerp(from,target,u)-Vector3.up*(Sin(PI*u)*(.24f+.13f*Sin(34*elapsed)));
                fx.Line(prev,p,.038f,Tints[5],1);
                if(Abs(u-cycle)<.09f)fx.Glow(p,.095f,Tints[0],.74f);
                prev=p;
            }
        }
    }
}
