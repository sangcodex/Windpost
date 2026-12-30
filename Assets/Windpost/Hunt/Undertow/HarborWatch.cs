using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.NightWatch;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        bool ByLamp(Hunter h)=>Watch.open && (h.pos-Plinth).sqrMagnitude<2.06f && CanKeep(h) &&
            !Blocked(Chest(h.pos),Chest(Plinth));

        internal bool ListenAtLamp(Hunter h)=>ByLamp(h) && !h.recorded;

        internal bool RingIn(int i)
        {
            var h=Players[i];
            if(!game.Host || game.State.stage<7 || !Watch.open || !ChartClear() || !ByLamp(h))return false;
            var w=Watch;
            var stamp=w.stamps[i];
            if(!w.Awake && stamp.credit>0)
            {
                if(h.ore>HuntState.MaxStock-2)
                {
                    game.Notify(i,"watch.full");
                    return true;
                }
                if(stamp.Signed(h.weapon) && stamp.tools!=(1<<Length.Length)-1)
                {
                    game.Notify(i,"watch.swap");
                    return true;
                }
                stamp.credit--;
                stamp.tools|=1<<h.weapon;
                h.ore+=2;
                h.Act(Chore.Hammer);
                game.Notify(i,"watch.signed");
                return true;
            }
            if(w.Awake)
            {
                if(w.Joined(i)){game.Notify(i,"watch.how");return true;}
                w.keepers|=1<<i;
                game.Notify(i,"watch.joined");
            }
            else
            {
                if(w.pause>0){game.Notify(i,"watch.wait");return true;}
                if(i!=0){game.Notify(i,"watch.host");return true;}
                w.keepers=1;
                w.lead=(w.tours+(game.Tides.Ocean>.32f?2:game.Tides.Ocean<-.15f?1:0))%3;
                w.pause=1.04f;
                game.Notify(i,"watch.begin");
                if(Players[1].active)game.Notify(1,"watch.called");
            }
            h.Act(Chore.Signal);
            return true;
        }

        void Hush(bool victory,string notice="watch.hush")
        {
            var w=Watch;
            if(victory)
            {
                w.tours=Min(w.tours+1,1000000);
                for(int seat=0;seat<2;seat++)
                {
                    if((w.crew&(1<<seat))==0)continue;
                    var stamp=w.stamps[seat];
                    stamp.credit=Min(7,stamp.credit+1);
                    if(Players[seat].active)game.Notify(seat,"watch.home");
                }
            }
            else
            {
                for(int seat=0;seat<2;seat++)
                    if(w.Joined(seat) && Players[seat].active)game.Notify(seat,notice);
            }
            w.leave=0;
            w.pause=victory?18:6;
            w.keepers=w.crew=w.verse=0;
            for(int k=First;k<=Last;k++)
            {
                var e=Fight.enemies[k];
                e.wind=e.rush=e.hp=e.burning=e.rooted=e.rebirth=e.hear=0;
            }
        }

        void EndVerse()
        {
            var w=Watch;
            if(w.verse==2){Hush(true);return;}
            w.verse++;
            w.pause=1.47f;
            for(int seat=0;seat<2;seat++)
                if(w.Joined(seat) && Players[seat].active)game.Notify(seat,"watch.step."+w.verse);
        }

        void SetWatch(int k,bool awake)
        {
            var spec=Foes[k];
            var e=Fight.enemies[k]=new QuayEnemy(k);
            routes[k]=default;
            PatrolGround(k,spec.home.Flat(),out e.pos);
            e.yaw=Angle((Plinth-e.pos).Flat().Up(0));
            if(awake)
            {
                e.hp=spec.life;
                e.recovery=.77f;
                blockedFor=0;
            }
            // Leave space for spectators as well as the keeper ringing in.
            for(int seat=0;seat<2;seat++)
            {
                var h=Players[seat];
                if(!h.active || (h.pos-e.pos).sqrMagnitude>1.69f)continue;
                for(int j=0;j<8;j++)
                {
                    if(!PatrolGround(k,spec.home.Flat()+Direction(j*45).Flat()*1.42f,out var spot) ||
                       (spot-h.pos).sqrMagnitude<1.36f || !Lane(k,e.pos,spot,out _))continue;
                    var other=Players[1-seat];
                    if(other.active && (spot-other.pos).sqrMagnitude<1.36f)continue;
                    e.pos=spot;
                    break;
                }
            }
            if(awake)lastOpening=e.pos;
        }

        // Once per host update. Inactive areas do no physics or per-stride work.
        void WatchStep(float dt)
        {
            var w=Watch;
            for(int i=0;i<2;i++)
            {
                var stamp=w.stamps[i];
                if(stamp.left<=0)continue;
                stamp.left=Advance(stamp.left,dt);
                if(stamp.left<=0)stamp.beats=0;
            }
            bool ready=w.pause>0;
            w.pause=Advance(w.pause,dt);
            bool nearby=false;
            if(game.State.stage>=7)
                foreach(var h in Players)
                    if(h.active && h.pos.y<12 && (h.pos.Flat()-Lamp).sqrMagnitude<361)nearby=true;
            if((!nearby && !w.Awake) || game.State.stage<7 || !ChartClear())
            {
                if(w.Awake)Hush(false,"watch.blocked");
                w.open=false;
                return;
            }
            bool prepare=!w.open || ready && w.pause==0;
            w.open=true;
            if(w.Awake)
            {
                int here=0;
                for(int i=0;i<2;i++)if(w.Joined(i) && CanKeep(Players[i]))here|=1<<i;
                if(here==0)
                {
                    w.leave+=dt;
                    if(w.leave>=4.5f){Hush(false);return;}
                }
                else
                {
                    w.leave=0;
                    if(w.Playing)w.crew|=here;
                }
                if(prepare && w.Playing)SetWatch(w.Singer,true);
            }
            else if(prepare && w.pause<=0)
                for(int k=First;k<=Last;k++)SetWatch(k,false);
        }

        void StrikeStamp(int i,int weapon,bool projectile)
        {
            var d=Fight.duel[i];
            var stamp=Watch.stamps[i];
            // A dart is consumed at its first impact. Its owner may be mid-swing
            // on another weapon by then, so never spend that later swing's serial.
            if(!stamp.Signed(weapon) || !projectile && stamp.series==d.series || !Able(Players[i]))return;
            if(stamp.weapon!=weapon)stamp.beats=0;
            if(!projectile)stamp.series=d.series;
            stamp.weapon=weapon;
            stamp.left=3.6f;
            if(++stamp.beats<3)return;
            stamp.beats=0;
            for(int j=0;j<2;j++)
            {
                if(!Able(Players[j]) || (Players[i].pos-Players[j].pos).sqrMagnitude>25 ||
                    i!=j && Blocked(Chest(Players[i].pos),Chest(Players[j].pos)))continue;
                var other=Fight.duel[j];
                other.ward=Max(other.ward,1.64f);
            }
        }
    }
}
