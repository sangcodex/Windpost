using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public enum Cut { Idle, Slash, Back, Point, Crush, Counter, Plunge, Cast, Step, Guard, Draw, Hurt, Roll,
                      Rush, Return, Turn, Finish }
    public enum Impact { Steel, Splinter, Parry, Break, Weak, Hurt, Block, Stone, Water, Magic, Sand,
                         Finish, Intercept, Shell, Dodge }
    public enum Intent { None, Attack, Evade, Rune, Change, Guard, Finish }
    internal enum Fauna { Crab, Dummy, Tortoise, Boar, Weaver, Jelly, Warden, Claw, Veil }

    [Serializable]
    public struct StrikeTrace
    {
        public Vector3 point,arc;
        public Engraving mark;
        public Impact effect;
        public float damage;
        public bool Valid=>(uint)mark<=5 && (uint)effect<=(uint)Impact.Dodge &&
            point.sqrMagnitude<250000 && arc.sqrMagnitude<250000 && Abs(damage)<1e6f;
    }

    [Serializable]
    public sealed class Duel
    {
        public Cut cut;
        public Cut preparation;
        public Intent queued;
        public Vector2 queuedMove;
        public float queuedYaw,elevation,hover,guardRest,guardPress,tilt;
        public bool running,winding,freeAim;
        public int offMask,finishing,suspension;
        public float silk,immunity;
        public bool groundCue,wallCue;
        public float trainingTime,trainingTotal,ward;
        public int trainingWeapon;
        public Vector3 launchedAt;
        public int trainingHits;
        public Vector3 recoil;
        public StrikeTrace[] previous=new StrikeTrace[4];
        public StrikeTrace Trace=>new StrikeTrace{point=point,arc=arc,mark=mark,effect=effect,damage=damage};
        public float age, cool, grace, guard, stop, retry, stored, chain, aim, charge, lasso;
        public int combo, series, parries, dodges, casts, mask, contacts, strike;
        public int catchId;
        public bool wasBlock, sent;
        public Vector3 point;
        public Vector3 arc;
        public Engraving mark;
        public Impact effect;
        public float damage;
        public void Cue(Impact kind, Vector3 at, float amount=0)
        {
            previous[contacts%previous.Length]=Trace;
            contacts++;
            point=at;
            effect=kind;
            mark=Engraving.Plain;
            arc=default;
            damage=amount;
        }

        public void ClearInput()
        {
            queued=Intent.None;
            stored=0;
            running=false;
        }

        internal void Resume()
        {
            DiscardPending();
            // Older archives counted casts at wind-up. A restored spell
            // should pay once, and only if it actually reaches release.
            if(cut!=Cut.Cast || sent || cool<=0)return;
            cool=0;
            casts=Max(0,casts-1);
        }

        // Keep already dispatched projectiles, hit masks and recovery clocks.
        // Only a draw still under the player's control can be abandoned.
        internal void DiscardPending()
        {
            ClearInput();
            guardPress=0;
            if(cut==Cut.Draw || winding && !sent)Interrupt();
        }

        public void Interrupt()
        {
            ClearInput();
            cut=Cut.Idle;
            age=charge=guard=chain=grace=guardPress=hover=stop=0;
            combo=mask=offMask=finishing=0;
            wasBlock=winding=sent=false;
        }
    }

    [Serializable]
    public sealed class QuayEnemy
    {
        public Vector3 pos, lure;
        public Vector3 memory,web;
        public float track,rush,entangle,rebirth;
        public int collisions;
        public bool biting;
        public float yaw, hp, armor, wind, stun, recovery, hear, pain, stop, gait;
        public float burning,rooted,exposed;
        public Vector2 impact,repel;
        public int hits,cinderOwner;
        public QuayEnemy(int id)
        {
            var profile=HuntMoves.Foes[id];
            pos=profile.home;
            hp=NightWatch.Visitor(id)?0:profile.life;
            armor=profile.armor;
        }
    }

    [Serializable]
    public sealed class Dart
    {
        public int owner, weapon;
        public int mounting,joint;
        public Vector3 stud,shaft;
        public Vector3 pos, velocity;
        public float time, damage, stuck;
        public Engraving mark;
        public bool bouncing,riposte,fullDraw;
    }

    [Serializable]
    public sealed class FightState
    {
        public PracticeSpring post;
        public NightWatch watch=new NightWatch();

        // Preserve the original indices, queued hits, lodged shafts and partner.
        // Only call from a trusted archive migration, never to repair a live packet.
        public bool UpgradeQuay()
        {
            if(enemies?.Length==HuntMoves.Foes.Length)return Valid();
            if(enemies?.Length!=NightWatch.First)return false;
            foreach(var d in duel??Array.Empty<Duel>())
                if(d==null || (uint)d.catchId>=enemies.Length || (uint)d.finishing>enemies.Length)return false;
            var old=enemies;
            var oldWatch=watch;
            var next=Spawn();
            Array.Copy(old,next,old.Length);
            enemies=next;
            watch=new NightWatch();
            if(Valid())return true;
            enemies=old;
            watch=oldWatch;
            return false;
        }
        public Duel[] duel={new Duel(),new Duel()};
        public QuayEnemy[] enemies=Spawn();
        public Dart[] bolts={new Dart(),new Dart(),new Dart(),new Dart(),new Dart(),new Dart(),new Dart(),new Dart()};

        internal static QuayEnemy[] Spawn()
        {
            var result=new QuayEnemy[HuntMoves.Foes.Length];
            for(int j=0;j<result.Length;j++)result[j]=new QuayEnemy(j);
            return result;
        }

        public bool Valid()
        {
            if(watch==null || !watch.Valid || !post.Valid || duel?.Length!=2 || enemies?.Length!=HuntMoves.Foes.Length || bolts?.Length!=8)return false;
            foreach(var d in duel)
            {
                if(d==null || d.cut<Cut.Idle || d.cut>Cut.Finish || d.combo<0 || d.combo>4 ||
                   (uint)d.preparation>(uint)Cut.Finish || (uint)d.finishing>enemies.Length ||
                   (uint)d.suspension>2 || d.contacts<0 || d.contacts==int.MaxValue || d.previous?.Length!=4 ||
                   !(d.queuedMove.sqrMagnitude<=1.01f && Abs(d.queuedYaw)<1e8f && Abs(d.elevation)<=70 && Abs(d.tilt)<=39 &&
                     d.hover>=0 && d.hover<2 && d.guardRest>=0 && d.guardRest<2 &&
                     d.guardPress>=0 && d.guardPress<2 && d.trainingTime>=0 && d.trainingTime<5 &&
                     d.trainingTotal>=0 && d.trainingTotal<=1e8f && d.recoil.sqrMagnitude<=8 &&
                     d.ward>=0 && d.ward<=4 && d.launchedAt.sqrMagnitude<250000 && (uint)d.trainingWeapon<6 &&
                     d.silk>=0 && d.silk<4 && d.immunity>=0 && d.immunity<5) ||
                   d.catchId<0 || d.catchId>=enemies.Length || d.strike<0 || d.strike>=HuntMoves.Length.Length ||
                   (uint)d.queued>(uint)Intent.Finish || (uint)d.effect>(uint)Impact.Dodge ||
                   (uint)d.mark>5 || !(d.arc.sqrMagnitude<250000) ||
                   !(Abs(d.aim)<1e8f && d.age>=0 && d.age<1e8f && d.stored>=0 && d.stored<=1 &&
                     d.point.sqrMagnitude<250000 && Abs(d.damage)<1e6f && d.cool>=0 && d.cool<60 &&
                     d.guard>=0 && d.guard<=1 && d.charge>=0 && d.charge<=1 && d.stop>=0 && d.stop<2 &&
                     d.retry>=0 && d.retry<20 && d.chain>=0 && d.chain<10 && d.lasso>=0 && d.lasso<30 &&
                     d.grace>=0 && d.grace<6))return false;
                foreach(var contact in d.previous)if(!contact.Valid)return false;
            }
            foreach(var e in enemies)
                if(e==null || (uint)e.cinderOwner>1 || !(e.burning>=0 && e.burning<=3 && e.rooted>=0 && e.rooted<=4 &&
                   e.exposed>=0 && e.exposed<3 && e.impact.sqrMagnitude<=5 && e.repel.sqrMagnitude<=16 &&
                   e.hp>=0 && e.hp<1e6f && e.armor>=0 && e.armor<1e6f &&
                   e.pos.sqrMagnitude<250000 && e.lure.sqrMagnitude<250000 && Abs(e.yaw)<1e8f &&
                   e.memory.sqrMagnitude<250000 && e.web.sqrMagnitude<250000 &&
                   e.track>=0 && e.track<15 && e.rush>=0 && e.rush<=1 && e.entangle>=0 && e.entangle<5 &&
                   e.rebirth>=0 && e.rebirth<=600 && (uint)e.collisions<=3 &&
                   e.wind>=0 && e.wind<=60 && e.stun>=0 && e.stun<=60 && e.recovery>=0 && e.recovery<=60 &&
                   e.hear>=0 && e.hear<=60 && e.pain>=0 && e.pain<=60 && e.stop>=0 && e.stop<2 &&
                   Abs(e.gait)<1e9f))return false;
            for(int k=NightWatch.First;k<=NightWatch.Last;k++)
                if((enemies[k].hp>0)!=(watch.Playing && watch.Singer==k))return false;
            foreach(var b in bolts)
                if(b==null || b.owner<0 || b.owner>=2 || (uint)b.mark>5 || !(b.pos.sqrMagnitude<1000000) ||
                   b.mounting<0 || (uint)b.joint>2 || !(b.stud.sqrMagnitude<500 && b.shaft.sqrMagnitude<2) ||
                   (uint)b.weapon>=HuntMoves.Length.Length || !(b.velocity.sqrMagnitude<1e6f) ||
                   !(b.time>=0 && b.time<20 && b.stuck>=0 && b.stuck<20 && b.damage>=0 && b.damage<1e6f))return false;
            return true;
        }
    }

    internal readonly struct EnemyProfile
    {
        public readonly string name, model;
        public readonly Fauna kind;
        public readonly Vector3 home;
        public readonly float life, armor, scale, radius, reach, alert, power, prepare;
        public EnemyProfile(Fauna kind,string name,string model,float x,float z,float life,float armor,float scale,
                            float radius,float reach,float alert,float power,float prepare)
        {
            this.kind=kind;
            this.name=name;
            this.model=model;
            home=new Vector3(x,1.2f,z);
            this.life=life; this.armor=armor; this.scale=scale;
            this.radius=radius; this.reach=reach; this.alert=alert; this.power=power; this.prepare=prepare;
        }
        public float AimHeight=>kind switch
        {
            Fauna.Crab=>.59f,Fauna.Tortoise=>.85f,Fauna.Boar=>.71f,
            Fauna.Weaver=>.61f,Fauna.Jelly=>.49f,Fauna.Dummy=>.953f,
            Fauna.Warden=>1.088f,Fauna.Claw=>.343f,Fauna.Veil=>.91f,_=>.79f
        };
        public float Pace=>kind switch
        {
            Fauna.Tortoise=>1.23f,Fauna.Boar=>2.26f,Fauna.Jelly=>1.98f,Fauna.Weaver=>2.4f,
            Fauna.Warden=>1.75f,Fauna.Claw=>2.67f,Fauna.Veil=>1.91f,_=>1.71f
        };
    }

    internal readonly struct StrokeTime
    {
        public readonly float start, end, total, force, step;
        public StrokeTime(float start,float active,float recover,float force,float step)
        {
            this.start=start; end=start+active; total=end+recover; this.force=force; this.step=step;
        }
        public float Flow(float t)=>InverseLerp(start,end,t);
        public float Weight(float t)=>SmoothStep(0,1,InverseLerp(0,start,t))*SmoothStep(0,1,InverseLerp(total,end,t));
        public bool Cross(float a,float b)=>a<end && b>=start;
    }

    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    internal static class HuntMoves
    {
        public const int Bow=1, Staff=2, Twins=3, Heavy=4, Spear=5;
        public const float Buffer=.23f, Charge=.225f, Counter=.9f, Limit=100, Cooldown=4.2f;
        public const float DrawBlend=.114f,ReleaseLead=.034f;
        public static float HoldDelay(Cut preparation,int w)=>Max(0,Charge-Timing(preparation,w).start);
        public static float DrawProgress(Duel d,int w)=>Clamp01((d.age-HoldDelay(d.preparation,w))/DrawBlend);

        // The release starts exactly where the hands and torso left off.
        public static float Transition(Duel d,int w)
        {
            float fraction=d.cut==Cut.Draw?DrawProgress(d,w):
                InverseLerp(0,Timing(Cut.Crush,w).start-ReleaseLead,d.age);
            return SmoothStep(0,1,fraction);
        }

        public static readonly EnemyProfile[] Foes={
            new EnemyProfile(Fauna.Crab,"fight.crab","Wilds/CrystalCrab",0,10,148,41,.51f,.74f,1.89f,5,14,.74f),
            new EnemyProfile(Fauna.Dummy,"fight.straw","Counterworks/PracticePost",-9,10,500,0,1,.395f,0,0,0,1),
            new EnemyProfile(Fauna.Tortoise,"fight.turtle","Wilds/TideTortoise",16,8,355,116,.59f,1.43f,3.06f,6.4f,25,1.06f),
            new EnemyProfile(Fauna.Boar,"fight.boar","Wilds/Boar",-15,-10,196,0,1.14f,.59f,6.86f,8,24,.91f),
            new EnemyProfile(Fauna.Weaver,"fight.spider","Wilds/SilkSpider",14,-12,121,22,1.64f,.77f,5.64f,8.3f,16,.82f),
            new EnemyProfile(Fauna.Jelly,"fight.slime","Wilds/Slime",-19,3.5f,63,0,1.68f,.52f,1.55f,4.71f,10,.67f),
            new EnemyProfile(Fauna.Jelly,"fight.slime","Wilds/Slime",-19,-.12f,55,0,1.53f,.48f,1.4f,4.6f,9,.68f),
            new EnemyProfile(Fauna.Warden,"watch.lock","Undertow/Lockwarden",-8.41f,-20.91f,227,54,1,.52f,1.48f,12,26,.91f),
            new EnemyProfile(Fauna.Claw,"watch.claw","Undertow/Chainclaw",-5.14f,-21.43f,148,36,1,.39f,1.24f,12,17,.62f),
            new EnemyProfile(Fauna.Veil,"watch.veil","Undertow/Wickveil",-8.78f,-23.8f,117,0,1,.345f,4.5f,12,20,1.07f)
        };
        public static readonly string[] Labels={"fight.sword","fight.bow","fight.staff","fight.twins","fight.heavy","fight.spear"};
        public static readonly string[] Spells={"fight.ripple","fight.storm","fight.star","fight.swell","fight.fire"};
        public static readonly float[] Length={1.21f,.61f,1.01f,.82f,1.53f,1.92f};
        public static readonly Color[] Tints={new Color(.21f,.9f,1),new Color(.84f,1,.52f),new Color(.82f,.61f,1),
                                             new Color(.18f,.79f,.98f),new Color(1,.45f,.15f),new Color(.93f,.77f,.27f)};
        public static bool Swing(Cut cut)=>cut>=Cut.Slash && cut<=Cut.Cast || cut>=Cut.Rush && cut<=Cut.Finish;
        public static bool Missile(int w)=>w==Bow || w==Staff;
        public static bool Point(int w,Cut cut)=>cut==Cut.Point || cut==Cut.Rush && (w==0 || w==Spear) ||
            w==Spear && cut!=Cut.Back && cut!=Cut.Turn;
        public static StrokeTime Timing(Cut cut,int w)
        {
            if(cut==Cut.Cast)return new StrokeTime(.245f,.23f,.26f,36,.14f);
            if(cut==Cut.Step)return new StrokeTime(.02f,.222f,.155f,0,2.31f);
            if(cut==Cut.Roll)return new StrokeTime(.052f,.315f,.226f,0,3.12f);
            if(cut==Cut.Hurt)return new StrokeTime(.055f,.04f,.16f,0,0);
            if(cut==Cut.Counter)return new StrokeTime(.07f,.161f,.21f,45,Missile(w)?0:.48f);
            if(cut==Cut.Crush)return new StrokeTime(.11f,.208f,.388f,w==Heavy?71:50,Missile(w)?0:.46f);
            if(cut==Cut.Plunge)return new StrokeTime(.126f,.19f,.3f,40,.38f);
            if(cut==Cut.Rush)return w==Twins?new StrokeTime(.084f,.16f,.176f,19,1.04f):
                w==Heavy?new StrokeTime(.208f,.258f,.42f,49,.96f):new StrokeTime(.121f,.164f,.26f,29,.85f);
            if(cut==Cut.Return)return w==Twins?new StrokeTime(.061f,.117f,.12f,21,.62f):
                w==Heavy?new StrokeTime(.174f,.22f,.324f,43,.49f):new StrokeTime(.089f,.154f,.174f,26,.51f);
            if(cut==Cut.Turn)return w==Heavy?new StrokeTime(.269f,.318f,.412f,55,.2f):
                w==Twins?new StrokeTime(.111f,.199f,.198f,23,.29f):new StrokeTime(.165f,.227f,.287f,34,.28f);
            if(cut==Cut.Finish)return new StrokeTime(.195f,.205f,.313f,72,.26f);
            if(w==Bow)return new StrokeTime(.18f,.06f,.24f,22,0);
            if(w==Staff)return new StrokeTime(.225f,.11f,.19f,24,0);
            if(w==Twins)return new StrokeTime(.074f,.104f,.132f,15,.28f);
            if(w==Heavy)return new StrokeTime(.258f,.236f,.328f,39,.228f);
            if(w==Spear)return new StrokeTime(.14f,.13f,.236f,22,.18f);
            if(cut==Cut.Back)return new StrokeTime(.122f,.164f,.21f,23,.22f);
            if(cut==Cut.Point)return new StrokeTime(.152f,.15f,.278f,31,.37f);
            return new StrokeTime(.117f,.16f,.199f,21,.2f);
        }
        public static Vector3 Direction(float yaw)=>Vector2.up.Turn(yaw).Up(0);

        // Simulation and presentation sample the same analytical local-space grip and tip.
        public static void Blade(Cut cut,int w,float u,out Vector3 grip,out Vector3 tip,bool other=false,float tilt=0)=>
            HuntGrip.Strike(cut,w,u,other,out grip,out tip,tilt);
    }
}
