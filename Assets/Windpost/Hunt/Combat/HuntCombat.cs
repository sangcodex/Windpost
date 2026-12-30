using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        readonly HuntGame game;
        readonly RaycastHit[] obstacles=new RaycastHit[16];
        FightState Fight=>game.State.fight;
        Hunter[] Players=>game.State.players;
        public bool Cleared=>Fight.enemies[0].hp<=0;
        public string Weapon(int i)=>game.T(Labels[Players[i].weapon]);
        public string Skill(int i)=>game.T(Spells[Players[i].role]);
        static bool Able(Hunter hero)=>hero.active && !hero.boat && !hero.AtRest && !hero.swimming && !hero.scrambling && hero.pos.y<Limit && hero.hp>0;
        static float Power(Hunter hero)=>(1+.15f*Max(0,hero.level-1))*hero.gear.Sharpness(hero.weapon);
        static float Angle(Vector3 v)=>Atan2(v.x,v.z)*Rad2Deg;
        static float Advance(float t,float dt)=>Max(t-dt,0);
        static float Range(int i)=>Foes[i].radius;
        static Vector3 Chest(Vector3 pos)=>pos+Vector3.up*.79f;

        public float Mobility(int i)
        {
            var d=Fight.duel[i];
            if(!Able(Players[i]))return 1;
            if(d.stop>0)return 0;
            float web=d.silk>0?.42f:1;
            switch(d.cut)
            {
                case Cut.Idle:return web;
                case Cut.Guard:return .52f*web;
                case Cut.Draw:return .37f*web;
                case Cut.Roll:case Cut.Step:case Cut.Hurt:return 0;
                default:return (d.age<Timing(d.cut,Players[i].weapon).end?.19f:.6f)*web;
            }
        }

        public void Step(float dt,HuntInput[] inputs)
        {
            if(!game.Host || dt<=0)return;
            WatchStep(dt);
            int n=Max(1,CeilToInt(dt*45));
            float tick=dt/n;
            for(int s=0;s<n;s++)
            {
                // A ward can be bestowed during either seat's action. Age them together.
                foreach(var hand in Fight.duel)hand.ward=Advance(hand.ward,tick);
                for(int i=0;i<Players.Length;i++)PlayerStep(i,tick,inputs[i],s==0);
                foreach(var bolt in Fight.bolts)Fly(bolt,tick);
                for(int k=0;k<Fight.enemies.Length;k++)EnemyStep(k,tick);
            }
        }

        public void Echo(Vector3 at,int owner=-1)
        {
            if(!game.Host || at.y>Limit)return;
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var e=Fight.enemies[k];
                if(e.hp<=0 || (e.pos-at).sqrMagnitude>121)continue;
                if(NightWatch.Visitor(k) && ((uint)owner>1 || !CanMeet(k,Players[owner]) || e.rush>0 || e.hear>0))continue;
                e.hear=3.65f;
                e.lure=at;
                e.wind=0;
            }
        }

        int Target(Hunter hero,float radius,float yaw)
        {
            var forward=Direction(yaw);
            int best=-1;
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var e=Fight.enemies[k];
                var diff=e.pos-hero.pos;
                float cone=Missile(hero.weapon)?(diff.sqrMagnitude<7?.76f:.954f):.544f;
                if(e.hp<=0 || !CanMeet(k,hero) || diff.magnitude>=radius)continue;
                var bearing=NightWatch.Visitor(k)?diff.Flat().Up(0):diff;
                if(Vector3.Dot(forward,bearing.normalized)<cone)continue;
                if(Blocked(Chest(hero.pos),AimPoint(k,e)))continue;
                radius=diff.magnitude;
                best=k;
            }
            return best;
        }

        internal bool Sight(int i,float yaw,out Vector3 point)
        {
            var hero=Players[i];
            var d=Fight.duel[i];
            if(Missile(hero.weapon) && Swing(d.cut) && !d.sent && !d.winding)yaw=d.aim;
            int index=Focus(hero,d,16,yaw,out point);
            if(index!=-1)return true;
            point=LaunchSight(hero,d,yaw);
            return false;
        }

        // Prefer an overhead knot only when the bow is raised or the lower lane is empty.
        int Focus(Hunter hero,Duel d,float range,float yaw,out Vector3 point)
        {
            point=default;
            if(d.freeAim)return -1;
            var k=Target(hero,range,yaw);
            if(hero.weapon==Bow && (d.elevation>8 || k<0) &&
                game.Wilds.RopeTarget(Chest(hero.pos),yaw,d.elevation,out point))return -2;
            if(k>=0)
            {
                var target=Fight.enemies[k];
                var toArcher=(hero.pos-target.pos).Flat().normalized;
                bool shield=k==1 && Vector2.Dot(toArcher,Direction(target.yaw).Flat())>.48f;
                point=shield?Fight.post.Bullseye(target):AimPoint(k,target);
            }
            return k;
        }

        static Vector3 LaunchSight(Hunter hero,Duel d,float yaw)
        {
            var cut=d.cut==Cut.Draw?Cut.Crush:Swing(d.cut)?d.cut:Cut.Slash;
            Vector3 point=hero.pos+Quaternion.Euler(0,yaw,0)*HuntGrip.Launch(cut,hero.weapon,d.charge,d.elevation);
            float t=8/(19+10*d.charge);
            point+=Quaternion.Euler(-d.elevation,yaw,0)*Vector3.forward*8;
            if(hero.weapon==Bow)point.y-=2.15f*t*t;
            return point;
        }

        // Sweep intervals, not a single frame at an assumed playback rate.
        internal static float Separation(Vector3 a,Vector3 b,Vector3 p,out Vector3 closest)
        {
            var line=b-a;
            closest=a+line*Clamp01(Vector3.Dot(p-a,line)/Max(.000001f,line.sqrMagnitude));
            return Vector3.Distance(closest,p);
        }

        bool Wall(Vector3 a,Vector3 b,out RaycastHit hit)
        {
            var delta=b-a;
            float length=delta.magnitude;
            hit=default;
            if(length<=.001f)return false;
            int n=Physics.RaycastNonAlloc(a,delta/length,obstacles,length,Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore);
            bool found=false;
            for(int j=0;j<n;j++)
            {
                var h=obstacles[j];
                if(h.collider is CharacterController || h.distance>length)continue;
                hit=h;
                found=true;
                length=h.distance;
            }
            return found;
        }
        bool Blocked(Vector3 a,Vector3 b)=>Wall(a,b,out _);
        internal bool Covered(Vector3 from,Vector3 to,Transform allow=null)=>
            Wall(from,to,out var hit) && (!allow || !hit.collider.transform.IsChildOf(allow));

        bool Shore(Vector3 foot,out Impact kind,out Vector3 point)
        {
            var at=foot.Flat();
            float bed=game.World.field.Ground(at);
            float level=game.Tides.Level(at);
            bool wet=level>bed+.035f;
            kind=wet?Impact.Water:Impact.Sand;
            point=at.Up(Max(bed,level)+.045f);
            return Abs(foot.y-bed)<.24f && (wet?level-bed<1.15f:
                   bed<.85f && !game.World.field.OnPath(at) && !game.World.field.OnBridge(at));
        }

        void Sweep(int i,float from,float to,float raw,StrokeTime span)
        {
            var hero=Players[i];
            var d=Fight.duel[i];
            var rotation=Quaternion.Euler(0,d.aim,0);
            if(!d.groundCue && from<=0 && hero.ground && Shore(hero.pos,out var kind,out var step))
            {
                d.groundCue=true;
                d.Cue(kind,step);
            }
            bool pair=d.strike==Twins;
            if(pair && d.cut!=Cut.Finish)raw*=.64f;
            bool turn=d.cut==Cut.Counter || d.cut==Cut.Turn;
            int n=Max(1,CeilToInt((to-from)*(turn?64:36)));
            Vector3 shift=Direction(d.aim)*span.step;
            if(pair && d.cut!=Cut.Finish)shift+=Direction(d.aim+90)*(d.combo%2==0?.34f:-.34f);
            float travel=SmoothStep(0,1,from);
            for(int j=0;j<=n;j++)
            {
                float phase=Lerp(from,to,j/(float)n);
                if(j>0)
                {
                    float progress=SmoothStep(0,1,phase);
                    game.Move(i,shift*(progress-travel));
                    travel=progress;
                }
                if(!pair || phase<=.78f)BladeTouch(i,false,phase,rotation,d,hero,raw);
                if(pair && phase>=.22f)BladeTouch(i,true,phase,rotation,d,hero,raw);
                // Preserve the sampled wrist and blade for the entire personal hit-stop.
                if(d.stop>0)
                {
                    d.age=Lerp(span.start,span.end,phase);
                    return;
                }
            }
        }

        void BladeTouch(int i,bool second,float phase,Quaternion rotation,Duel d,Hunter hero,float raw)
        {
            Blade(d.cut,d.strike,phase,out var hand,out var tip,second,d.tilt);
            tip=hero.pos+rotation*tip;hand=hero.pos+rotation*hand;
            if(Wall(hand,tip,out var h))
            {
                tip=h.point;
                game.Wilds.Touch(h.collider,i,d.strike,d.cut,hero.gear.Mark(d.strike));
                if(!d.wallCue)
                {
                    d.wallCue=true;
                    if(h.collider is MeshCollider && Shore(tip,out var bank,out var at))
                    {
                        if(!d.groundCue)d.Cue(bank,at);
                        d.groundCue=true;
                    }
                    else if(!d.groundCue || !(h.collider is MeshCollider) ||
                        Abs(tip.y-game.World.field.Ground(tip.Flat()))>.021f)
                        d.Cue(Wood(h.collider)?Impact.Splinter:Impact.Stone,tip);
                }
            }
            else if(!d.groundCue && tip.y<1.2f)
            {
                float surface=game.Tides.Level(tip.Flat());
                if(tip.y<=surface && surface>game.World.field.Ground(tip.Flat())+.025f)
                {
                    d.groundCue=true;
                    d.Cue(Impact.Water,tip.Flat().Up(surface));
                }
            }
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var e=Fight.enemies[k];
                int bit=1<<k;
                if(((second?d.offMask:d.mask)&bit)!=0 || e.hp<=0 || !CanMeet(k,hero) || (e.pos-hero.pos).sqrMagnitude>19 ||
                   d.cut==Cut.Finish && (d.finishing!=k+1 || e.exposed<=0))continue;
                if(!TouchBeast(k,e,hand,tip,out var point,Fight.post) || Blocked(Chest(hero.pos),point))continue;
                if(second)d.offMask|=bit;
                else d.mask|=bit;
                Hit(i,k,point,raw,d.strike,d.cut);
            }
        }
        bool Wood(Collider surface)
        {
            if(game.Tides.Timber(surface))return true;
            if(game.Wilds.Wood(surface))return true;
            var item=surface.GetComponentInParent<LotId>();
            if(item)
            {
                var lot=game.World.town.map.Find(item.number);
                if(lot!=null)return lot.kind.Tree() || lot.kind.House() || lot.kind==Kind.Bench ||
                    lot.kind==Kind.Dock || lot.kind==Kind.Fence || lot.kind==Kind.Postbox;
            }
            string key=surface.name;
            return key=="Sluice leaf" || key=="Walk" || key=="Rail" || key=="Pier" || key=="Landing ramp" ||
                   key=="Market" || key=="Fish" || key=="Gantry";
        }

        void Cast(int i,float raw)
        {
            var h=Players[i];
            var d=Fight.duel[i];
            d.cool=Max(0,Cooldown-d.age);
            d.casts++;
            int target=Target(h,10,d.aim);
            bool aimed=h.role==1 || h.role==2;
            var at=aimed && target>=0?Fight.enemies[target].pos:h.pos;
            d.launchedAt=at;
            d.Cue(Impact.Magic,Chest(at));
            float range=aimed?2.65f:3.35f;
            if(h.role==4 || h.role==1)ClearSilk(at,range);
            if(h.role==4)game.Wilds.Ignite(i,at,range);
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var e=Fight.enemies[k];
                if(e.hp<=0 || !CanMeet(k,h) || (at-e.pos).magnitude>range+Range(k) || Blocked(Chest(h.pos),Chest(e.pos)))continue;
                Hit(i,k,AimPoint(k,e),raw*(h.role==4?1.12f:1),d.strike,Cut.Cast);
                if(k==1 || e.hp<=0)continue;
                if(h.role==2){e.stun=Max(1.6f,e.stun);e.wind=0;e.rooted=Max(e.rooted,2.1f);}
                if(h.role==3)
                {
                    e.stun=Max(.94f,e.stun);e.wind=0;
                    var direction=(e.pos-at).Flat().normalized.Up(0);
                    for(int n=0;n<5;n++)if(!MoveEnemy(e,direction*.23f,k))break;
                }
                if(h.role==4){e.burning=2.5f;e.cinderOwner=i;}
                if(h.role==1 && k==target)Infuse(i,k,Engraving.Storm,default);
            }
            if(h.role!=0)return;
            for(int j=0;j<Players.Length;j++)
            {
                var ally=Players[j];
                if(!Able(ally) || (h.pos-ally.pos).sqrMagnitude>range*range ||
                   Blocked(Chest(h.pos),Chest(ally.pos)))continue;
                ally.hp=Min(100,ally.hp+12);
                Fight.duel[j].ward=2.8f;
            }
        }

        void Loose(int i,float raw)
        {
            var hero=Players[i];
            var d=Fight.duel[i];
            for(int pass=0;pass<2;pass++)
            foreach(var b in Fight.bolts)
            {
                if(b.time>0 || (pass==0 && b.stuck>0))continue;
                b.bouncing=false;
                b.riposte=d.cut==Cut.Counter;
                b.fullDraw=d.cut==Cut.Crush && d.charge>=.9f;
                b.mounting=b.joint=0;
                b.time=1.42f;
                b.stuck=0;
                b.weapon=hero.weapon;
                b.mark=hero.gear.Mark(hero.weapon);
                b.owner=i;
                b.damage=raw;
                var tip=HuntGrip.Launch(d.cut,b.weapon,d.charge,d.elevation);
                b.pos=hero.pos+Quaternion.Euler(0,d.aim,0)*tip;
                float speed=hero.weapon==Bow?19+10*d.charge:13;
                b.velocity=Quaternion.Euler(-d.elevation,d.aim,0)*Vector3.forward*speed;
                if(Focus(hero,d,16,d.aim,out var aim)!=-1)
                {
                    var delta=aim-b.pos;
                    float seconds=Max(delta.Flat().magnitude/speed,.08f);
                    b.velocity=delta.Flat().normalized.Up(0)*speed;
                    b.velocity.y=Clamp(delta.y/seconds+(hero.weapon==Bow?2.15f*seconds:0),-38,38);
                }
                Travel(b,Chest(hero.pos),b.pos);
                return;
            }
        }

        void Fly(Dart b,float dt)
        {
            b.stuck=Advance(b.stuck,dt);
            if(b.stuck<=0)b.mounting=b.joint=0;
            if(b.time<=0)return;
            b.time=Advance(b.time,dt);
            if(b.weapon==Bow)b.velocity.y-=(b.bouncing?14f:4.3f)*dt;
            Travel(b,b.pos,b.pos+b.velocity*dt);
        }

        void Travel(Dart b,Vector3 a,Vector3 next)
        {
            bool cut=Wall(a,next,out var h);
            if(cut)next=h.point;
            bool water=false;
            if(next.y<1.2f && b.velocity.y<0)
            {
                var at=next.Flat();
                float level=game.Tides.Level(at);
                if(a.y>level && next.y<=level && level>game.World.field.Ground(at)+.035f)
                {
                    next=Vector3.Lerp(a,next,InverseLerp(a.y,next.y,level));
                    water=true;
                }
            }
            if(b.bouncing)
            {
                // A spent shaft can settle on scenery but cannot inflict another hit.
                b.pos=next;
                if(water){b.time=0;return;}
                if(cut)
                {
                    b.pos+=h.normal*.042f;
                    var tangent=Vector3.ProjectOnPlane(b.velocity,h.normal);
                    if(tangent.sqrMagnitude>.001f)b.velocity=tangent.normalized;
                    b.time=0;
                    b.stuck=.83f;
                }
                return;
            }
            var pos=next;
            float closest=float.PositiveInfinity;
            int target=-1;
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var e=Fight.enemies[k];
                if(e.hp<=0 || !CanMeet(k,Players[b.owner]) || (a-e.pos).sqrMagnitude>25 || !TouchBeast(k,e,a,next,out var point,Fight.post) ||
                   Blocked(a,point))continue;
                float dist=(point-a).sqrMagnitude;
                if(dist>=closest)continue;
                closest=dist;target=k;pos=point;
            }
            b.pos=pos;
            if(target>=0)
            {
                b.time=0;
                Hit(b.owner,target,pos,b.damage,b.weapon,b.riposte?Cut.Counter:Cut.Slash,b);
                if(target==1 && b.weapon==Bow)Fight.post.Lodge(Fight.enemies[1],b);
            }
            else if(water)
            {
                b.time=0;
                Fight.duel[b.owner].Cue(Impact.Water,pos+Vector3.up*.045f);
            }
            else if(cut)
            {
                b.time=0;
                if(h.collider is MeshCollider && Shore(pos,out var bank,out var at))
                {
                    Fight.duel[b.owner].Cue(bank,at);
                    if(bank==Impact.Sand && b.weapon==Bow)b.stuck=.85f;
                    return;
                }
                bool wood=Wood(h.collider);
                game.Wilds.Touch(h.collider,b.owner,b.weapon,Cut.Slash,b.mark);
                if(b.weapon==Bow)
                {
                    if(!h.collider.gameObject.activeInHierarchy)b.stuck=0;
                    else if(wood)
                    {
                        b.stuck=1.3f;
                        b.pos+=b.velocity.normalized*.06f;
                        game.Tides.Attach(b,h.collider);
                    }
                    else
                    {
                        b.bouncing=true;
                        b.damage=0;
                        b.pos+=h.normal*.045f;
                        b.velocity=Vector3.Reflect(b.velocity,h.normal)*.18f+Vector3.up*1.15f;
                        b.time=.72f;
                    }
                }
                Fight.duel[b.owner].Cue(wood?Impact.Splinter:Impact.Stone,pos);
            }
        }

        void Hit(int i,int k,Vector3 point,float raw,int w,Cut cut,Dart shot=null)
        {
            var e=Fight.enemies[k];
            if(e.hp<=0)return;
            var d=Fight.duel[i];
            var h=Players[i];
            var brand=cut==Cut.Cast?Engraving.Plain:shot?.mark??h.gear.Mark(w);
            // An arrow keeps its incident direction and engraving even if
            // the archer sidesteps or changes weapons during its flight.
            var away=(shot!=null?shot.velocity:e.pos-h.pos).Flat().normalized.Up(0);
            bool full=shot!=null && shot.fullDraw;
            bool rear=Vector3.Dot(away,Direction(e.yaw))>.55f;
            bool execute=cut==Cut.Finish && e.exposed>0;
            bool interrupt=w==Spear && cut!=Cut.Cast && (e.wind>0 || e.rush>0);
            bool weak=(k!=1 && (rear || e.stun>0)) || cut==Cut.Counter || execute ||
                NightWatch.Visitor(k) && cut!=Cut.Cast && WatchPose.Weak(k,e,point);
            bool strong=w==Heavy && cut!=Cut.Cast || cut==Cut.Crush || cut==Cut.Counter || cut==Cut.Plunge || execute;
            bool armored=e.armor>0 && !rear;
            bool broken=false;
            if(armored)
            {
                float pressure=strong?1.6f:full && w==Bow?1.02f:.72f;
                e.armor=Max(0,e.armor-raw*pressure*(brand==Engraving.Star?1.63f:1));
                broken=e.armor<=0;
                if(!broken && brand!=Engraving.Star)raw*=.69f;
            }
            if(weak)raw*=rear && w==Twins && cut!=Cut.Cast?1.95f:1.42f;
            if(weak && brand==Engraving.Star)raw*=1.22f;
            if(k!=1 && (broken || strong || interrupt))
            {
                e.wind=e.rush=0;
                e.stun=Max(e.stun,broken?1.46f:interrupt?.88f:.45f);
                if(broken)e.exposed=e.stun;
            }
            if(execute)
            {
                if(e.hp<=Foes[k].life*.28f)raw=Max(e.hp,raw);
                e.exposed=0;
            }
            var effect=k==1?Impact.Splinter:execute?Impact.Finish:broken?Impact.Break:interrupt?Impact.Intercept:
                       weak?Impact.Weak:armored?Impact.Shell:k==9?Impact.Magic:
                       k==8 && game.Tides.Level(e.pos.Flat())>game.World.field.Ground(e.pos.Flat())+.02f?
                       Impact.Water:Impact.Steel;
            float pause=execute?.092f:strong || broken?.071f:w==Twins && cut!=Cut.Cast?.025f:.041f;
            if(cut!=Cut.Cast && shot==null)d.stop=Max(d.stop,Stop(d,pause));
            e.stop=Max(e.stop,pause);
            e.impact=Vector2.Lerp(away.Flat(),(e.pos-point).Flat().normalized,.41f);
            e.hits++;
            e.pain=.244f;
            d.Cue(effect,point,raw);
            d.mark=brand;
            if(k==1)
            {
                Fight.post.Strike(e.impact.Turn(-e.yaw),raw);
                if(d.trainingTime<=0 || d.trainingWeapon!=w){d.trainingTotal=0;d.trainingHits=0;}
                d.trainingWeapon=w;
                d.trainingTotal=Min(d.trainingTotal+raw,1e8f);
                d.trainingHits++;
                d.trainingTime=1.88f;
                return;
            }
            if(cut!=Cut.Cast)
            {
                StrikeStamp(i,w,shot!=null);
                if(h.gear.edge[w]==20 || h.gear.edge[w]==1)game.Notify(i,"gear.worn");
                h.gear.Wear(w,1);
            }
            Injure(i,k,raw);
            float impulse=strong?.46f:cut==Cut.Cast?.63f:full && w==Staff?.39f:.084f;
            if(e.hp>0)MoveEnemy(e,away*impulse,k);
            Infuse(i,k,brand,away);
        }
    }
}
