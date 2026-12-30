using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    internal sealed partial class HuntWilds
    {
        public bool RopeTarget(Vector3 origin,float yaw,float elevation,out Vector3 p)
        {
            var s=sites[(int)Repair.Rigging];
            p=s.At+Vector3.up*3.41f;
            if(S.Gone(s.type) || S.Omitted(s.type))return false;
            var delta=p-origin;
            float dist=delta.Flat().magnitude;
            if(dist>14 || dist<1.45f || Vector2.Dot(Direction(yaw).Flat(),delta.Flat().normalized)<.974f)return false;
            if(Abs(Atan2(delta.y,dist)*Rad2Deg-elevation)>29)return false;
            return !g.Combat.Covered(origin,p,s.cover);
        }

        public void Record(int seat,Voice sound)
        {
            var h=g.State.players[seat];
            h.voice=sound;
            h.Act(Chore.Signal);
            h.recorded=h.echo=true;
            h.runePoint=h.pos;h.effect=3;h.runeId++;
            g.Notify(seat,sound switch
            {
                Voice.Bell=>"recorded",Voice.Anvil=>"wild.anvil",Voice.Well=>"lock.listen",
                Voice.Whistle=>"cays.kept",_=>"wild.glass"
            });
        }

        public bool Capture(int seat,Vector3 bell)
        {
            var h=g.State.players[seat];
            var chimes=sites[(int)Repair.Chimes];
            if(g.Combat.ListenAtLamp(h)){Record(seat,Voice.Bell);return true;}
            if((h.pos-bell).sqrMagnitude<7.84f)Record(seat,Voice.Bell);
            else if(!S.Omitted(chimes.type) && (chimes.At-h.pos).sqrMagnitude<6.25f)Record(seat,Voice.Glass);
            else if(g.Station(h)==GearPlace.Smith)Record(seat,Voice.Anvil);
            else if(g.Keep.ByWell(h))Record(seat,Voice.Well);
            else return false;
            return true;
        }

        public bool Play(int seat)
        {
            var h=g.State.players[seat];
            h.runePoint=h.pos;
            h.Act(Chore.Signal);
            h.recorded=false;
            h.runeId++;h.effect=1;h.cooldown=.65f;
            if(h.voice==Voice.Well)
            {
                if(h.pos.y>100)g.Keep.ReturnSignal(seat);
                else
                {
                    g.Combat.Echo(h.runePoint,seat);
                    g.Notify(seat,"lock.air");
                }
                return true;
            }
            if(h.voice==Voice.Anvil)
            {
                g.Combat.Knock(seat);
                g.Notify(seat,"wild.hammer");
                return true;
            }
            g.Combat.Echo(h.runePoint,seat);
            if(h.voice==Voice.Whistle)
            {
                g.Notify(seat,"cays.lure");
                return true;
            }
            if(h.voice!=Voice.Glass)return false;
            var vault=sites[(int)Repair.Treasury];
            g.Combat.ClearSilk(h.pos,4);
            if((vault.At-h.pos).sqrMagnitude<16 && !S.Gone(vault.type) && !S.Omitted(vault.type) &&
                !g.Combat.Covered(h.pos+Vector3.up,vault.At+Vector3.up,vault.origin))
            {
                Break(vault);
                g.Notify(seat,"wild.open");
            }
            else g.Notify(seat,"wild.air");
            return true;
        }

        public void Sound(Hunter h)
        {
            var me=g.State.players[g.Local];
            if(!h.active || (me.pos-h.runePoint).sqrMagnitude>400)return;
            if(h.effect==2)g.Sound("splash");
            else if(h.voice==Voice.Well)g.Keep.RepeatSignal(h);
            else if(h.voice==Voice.Bell)g.Sound("bell");
            else if(h.voice==Voice.Anvil)g.Sound("forge",.83f);
            else if(h.voice==Voice.Whistle)g.Sound("whistle",h.effect==3?.542f:.557f,.7f);
            else g.Sound("chime",1.17f);
        }
    }

    public sealed partial class HuntCombat
    {
        internal void Knock(int seat)
        {
            var h=Players[seat];
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var e=Fight.enemies[k];
                if(k==1 || e.hp<=0 || !CanMeet(k,h) || (e.pos-h.pos).sqrMagnitude>16 || Blocked(Chest(h.pos),AimPoint(k,e)))continue;
                bool bare=e.armor<=0;
                e.armor=Max(0,e.armor-36);
                e.stun=Max(e.stun,e.armor<=0?1.21f:.55f);
                e.wind=e.rush=0;
                if(!bare && e.armor<=0)e.exposed=e.stun;
                Fight.duel[seat].Cue(e.exposed>0?Impact.Break:Impact.Intercept,AimPoint(k,e));
            }
        }

        internal void Wake(int i,Vector3 from,Vector3 to)
        {
            var h=Players[i];
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var e=Fight.enemies[k];
                if(k==1 || k==2 || e.hp<=0 || !CanMeet(k,h) || (h.waveMask&(1<<k))!=0 ||
                    Separation(from,to,e.pos,out var p)>Range(k)+.74f || Blocked(Chest(p),AimPoint(k,e)))continue;
                h.waveMask|=1<<k;
                var push=(e.pos-from).Flat().normalized.Up(0);
                if(push.sqrMagnitude<.001f)push=Direction(h.yaw);
                float step=Foes[k].kind==Fauna.Jelly?.202f:.119f;
                for(int n=0;n<8;n++)if(!MoveEnemy(e,push*step,k))break;
                e.stun=Max(e.stun,.48f);
                e.impact=push.Flat();
                e.pain=.223f;
                e.wind=e.rush=0;
                Fight.duel[i].Cue(Impact.Water,e.pos+Vector3.up*.24f);
            }
        }
    }
}
