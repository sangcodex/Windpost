using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        sealed partial class Beast
        {
            readonly Pose rig;
            readonly Transform root,armor,shield;
            readonly Shadow shadow;
            readonly int id;
            float life,previousWind;
            readonly Transform[] legs=new Transform[8];
            internal Transform Target=>shield;
            public Beast(int k,Transform parent)
            {
                id=k;
                var spec=Foes[k];
                root=Art.Model(spec.model,parent);
                shadow=new Shadow(parent,spec.radius*1.36f,spec.radius*1.19f);
                rig=new Pose(root,spec.model,0,false);
                body=rig.Joint("Body");
                if(k==1){shield=rig.Joint("Shield");return;}
                if(NightWatch.Visitor(k))
                {
                    armor=rig.Joint(spec.kind==Fauna.Warden?"Shield":"Carapace");
                    if(armor)shellBind=armor.localPosition;
                    rig.Dress(spec.model);
                    return;
                }
                armor=rig.Joint("Armor");
                origin=body.localPosition;
                for(int i=0;i<legs.Length;i++)
                    legs[i]=rig.Joint("Leg"+(1+i/2)+(i%2==0?"L":"R"));
            }

            public void Render(QuayEnemy enemy,HuntGame game,TideGlint fx,float dt)
            {
                var spec=Foes[id];
                if(NightWatch.Visitor(id)){ShowVisitor(enemy,game,fx,dt);return;}
                if(game.Running && spec.kind==Fauna.Weaver)fx.Silk(enemy,spec);
                if(enemy.hp>0)life=1;
                life=enemy.hp<=0?Max(0,life-dt*1.94f):1;
                // Lobby dolly shots can pass through spawn points, especially in portrait capture.
                bool alive=game.Running && life>0;
                if(root.gameObject.activeSelf!=alive)
                {
                    root.gameObject.SetActive(alive);
                    shadow.plane.gameObject.SetActive(alive);
                }
                if(!alive)return;
                float pain=enemy.pain/.244f;
                float wind=enemy.wind>0?1-enemy.wind/spec.prepare:0;
                if(previousWind<=0 && enemy.wind>0 && (game.Eye.transform.position-enemy.pos).sqrMagnitude<225)
                    game.Sound(id==0?"guard":"howl",.77f,.5f);
                previousWind=enemy.wind;
                float slam=InverseLerp(.88f,1.05f,enemy.recovery-(id==2?.24f:0));
                float weakness=enemy.stun>0?Clamp01(enemy.stun*4):0;
                float gait=enemy.gait, time=game.State.time;
                var direction=enemy.impact.Turn(-enemy.yaw);
                var shove=Quaternion.Euler(pain*15*direction.y,0,pain*(-13*direction.x+Sin(pain*8)*3));
                root.position=enemy.pos;
                root.rotation=Quaternion.Euler(0,enemy.yaw,0);
                if(id!=1)root.rotation*=shove*Quaternion.Euler(0,0,76*(1-life));
                root.localScale=Vector3.one*(spec.scale*SmoothStep(0,1,life));
                shadow.Follow(enemy.pos,game.World.field,enemy.yaw);
                if(id==1)
                {
                    var spring=game.State.fight.post;
                    body.localRotation=spring.Body;
                    shield.localRotation=spring.Shield;
                    return;
                }
                if(armor && armor.gameObject.activeSelf!=(enemy.armor>0))armor.gameObject.SetActive(enemy.armor>0);
                if(id>2)LocalPose(enemy,fx,dt,time,wind,slam,weakness);
                else
                {
                    rig.Turn("Head",Sin(time*2)*3-wind*18+12*slam+weakness*16,4*Sin(time));
                    rig.Turn("Body",-wind*7+slam*10,Sin(gait)*2,Sin(time*2.6f)*1.6f+weakness*5);
                }
                if(id==0)
                {
                    float lift=32f*SmoothStep(0,1,wind);
                    rig.Turn("ArmL",-lift+22*slam,slam*24,wind*4);
                    rig.Turn("ArmR",-lift+22*slam,-slam*24,-wind*4);
                    rig.Turn("PincerL",-17*wind+11*slam);
                    rig.Turn("PincerR",-17*wind+11*slam);
                    Creep(gait);
                }
                else if(id==2)
                {
                    rig.Turn("Jaw",18*wind);
                    rig.Turn("ForeL",18*Sin(gait));rig.Turn("ForeR",-18*Sin(gait));
                    rig.Turn("HindL",-18*Sin(gait));rig.Turn("HindR",18*Sin(gait));
                    rig.Turn("Tail",0,13*Sin(time*1.94f));
                    rig.Turn("Banner",6*Sin(time*3),7*Cos(time*2.5f));
                }
                if(enemy.wind>0 && enemy.hp>0)
                {
                    if(spec.kind==Fauna.Boar)fx.Charge(enemy,spec);
                    else if(spec.kind!=Fauna.Weaver || enemy.biting)fx.Danger(enemy,spec);
                }
                if(weakness>0)fx.Ring(enemy.pos+Vector3.up*(id==2?2.23f:1.36f),time*154,267,.31f,.039f,Tints[5],weakness,10);
            }
        }

        struct Ripple
        {
            public StrikeTrace hit;
            public float time,lateral;
            public string label;
            public Color hue;
        }

        sealed class FeedbackView
        {
            public int previous,series,steps,head;
            public Vector3 spell;
            public float glyph;
            public Ripple[] echoes=new Ripple[8];
        }

        // A restored voyage should not replay yesterday's impacts and sounds.
        internal void Prime()
        {
            for(int i=0;i<2;i++)
            {
                var duel=Fight.duel[i];
                cues[i]=new FeedbackView{previous=duel.contacts,series=duel.series,steps=duel.dodges};
            }
        }
        readonly QuayStance[] stances=new QuayStance[2];
        internal QuayStance Stance(int i)=>stances[i];
        readonly FeedbackView[] cues={new FeedbackView(),new FeedbackView()};
        readonly Beast[] beasts=new Beast[Foes.Length];
        readonly Transform[] arrows=new Transform[8];
        readonly TideGlint fx;
        internal TideGlint Glint=>fx;
        internal Transform TrainingShield=>beasts[1].Target;
        readonly Transform scene;
        float impulse;
        public Vector3 Kick {get;private set;}

        public HuntCombat(HuntGame game)
        {
            this.game=game;
            scene=Art.Node("Tidebound",game.Root);
            fx=new TideGlint(scene,game.Eye.transform);
            for(int i=0;i<stances.Length;i++)stances[i]=new QuayStance(game.Bodies[i],scene);
            for(int j=0;j<beasts.Length;j++)if(!NightWatch.Visitor(j))beasts[j]=new Beast(j,scene);
            for(int j=0;j<arrows.Length;j++)arrows[j]=QuayForge.Arrow(scene);
        }

        public void Dispose()
        {
            fx.Dispose();
            Art.Remove(scene);
        }

        public void Render(float dt)
        {
            for(int k=0;k<beasts.Length;k++)
            {
                var target=Fight.enemies[k];
                if(beasts[k]==null)
                {
                    if(!game.Running || !Watch.Visible(k))continue;
                    beasts[k]=new Beast(k,scene);
                }
                beasts[k].Render(target,game,fx,dt);
                if((target.burning>0 || target.rooted>0) && (target.pos-game.Eye.transform.position).sqrMagnitude<625)
                    fx.Affliction(target,Range(k),game.State.time);
            }
            for(int i=0;i<2;i++)
            {
                var h=Players[i];
                var d=Fight.duel[i];
                stances[i].Animate(h,d,fx,game.Running?game.State.time:Time.unscaledTime,
                    game.Running?game.Motion[i].CounterSwing:0,game.VisibleAppearance(i));
                if(game.Running && h.active)game.Motion[i].Plant(game,i,fx);
                if(h.active && game.Bodies[i].expedition.Kit)
                {
                    var actor=game.Bodies[i].expedition;
                    actor.NearWater=h.weapon==Twins && (h.wet>0 || Shore(h.pos,out _,out _));
                    actor.Play(h,d,fx,game.Eye,game.Running?game.State.time:Time.unscaledTime,dt);
                }
                if(!Able(h))continue;
                if(d.silk>0)fx.Web(h.pos,.49f,Clamp01(d.silk*4));
                if(d.cut==Cut.Cast && !d.sent)
                {
                    var tool=stances[i].Held(h.weapon,false);
                    var power=tool.position+tool.up*(h.weapon==Bow?.22f:h.weapon==Staff?.872f:Length[h.weapon]*.75f);
                    fx.Prime(power,h.role,h.yaw,Clamp01(d.age/Timing(Cut.Cast,h.weapon).start),game.Feedback);
                }
                var v=cues[i];
                if(d.series!=v.series && d.sent && Swing(d.cut))
                {
                    v.series=d.series;
                    bool cast=d.cut==Cut.Cast;
                    if(cast)
                    {
                        v.glyph=.766f;
                        v.spell=d.launchedAt;
                    }
                    if((h.pos-Players[game.Local].pos).sqrMagnitude<400)
                        game.Sound(cast?h.role==1?"thunder":"zap":d.strike==Bow?"bow":d.strike==Staff?"zap":"swords",
                                   d.cut==Cut.Crush?.68f:1.03f+d.combo*.07f,.46f);
                }
                if(d.dodges!=v.steps)
                {
                    v.steps=d.dodges;
                    if(d.cut==Cut.Step || d.cut==Cut.Roll)
                    {
                        fx.Burst(h.pos,Tints[0],7,.68f);
                        if(i==game.Local)game.Sound("gravel",1.24f,.32f);
                    }
                }
                if(d.lasso>2.37f && beasts[d.catchId]!=null)
                {
                    var source=game.Bodies[i].Joint("HandL").position;
                    var anchor=NightWatch.Visitor(d.catchId) && d.catchId!=9?
                        beasts[d.catchId].Marker(d.catchId==7?"Shield":"Carapace").position:Chest(Fight.enemies[d.catchId].pos);
                    float phase=(2.8f-d.lasso)/.43f;
                    var mid=(source+anchor)*.5f+Vector3.up*(.27f*Cos(phase*PI*3));
                    fx.Line(source,mid,.037f,Tints[5],1-phase);
                    fx.Line(mid,anchor,.037f,Tints[5],1-phase);
                }
                int start=Max(v.previous+1,d.contacts-d.previous.Length);
                for(int n=start;n<=d.contacts;n++)
                {
                    var trace=n==d.contacts?d.Trace:d.previous[n%d.previous.Length];
                    if((trace.point-Players[game.Local].pos).sqrMagnitude<400)
                        Contact(trace,v,i==game.Local,n-start);
                }
                v.previous=d.contacts;
                for(int j=0;j<v.echoes.Length;j++)
                {
                    ref var echo=ref v.echoes[j];
                    if(echo.time<=0)continue;
                    echo.time=Advance(echo.time,dt);
                    var trace=echo.hit;
                    float u=1-echo.time/.61f;
                    if(trace.mark!=Engraving.Plain)fx.Flourish(trace.mark,trace.point,trace.arc,u,game.Feedback);
                    fx.Touch(trace.point,trace.effect,echo.hue,u,game.Feedback);
                }
                v.glyph=Advance(v.glyph,dt);
                ShowStamp(i);
                if(d.ward>0)fx.Protection(h.pos,game.State.time,Clamp01(d.ward));
                if(v.glyph>0)fx.Glyph(v.spell+Vector3.up*.09f,h.role,1-v.glyph/.766f,
                                     h.role==1 || h.role==2?2.65f:3.35f,game.Feedback,d.aim);
            }
            for(int j=0;j<arrows.Length;j++)
            {
                var b=Fight.bolts[j];
                bool visible=(b.time>0 || b.stuck>0) && b.weapon==Bow;
                var arrow=arrows[j];
                if(arrow.gameObject.activeSelf!=visible)arrow.gameObject.SetActive(visible);
                if(visible)
                    arrow.SetPositionAndRotation(b.pos,Quaternion.FromToRotation(Vector3.up,b.velocity.normalized));
                if(b.time<=0)continue;
                if(b.weapon==Staff)
                {
                    fx.Glow(b.pos,.38f,Tints[Staff],.65f*game.Feedback);
                    fx.Ring(b.pos,game.State.time*90,360,.17f,.063f,Tints[Staff],1,6);
                    fx.Line(b.pos,b.pos-b.velocity*.048f,.115f,Tints[Staff],.93f);
                }
                else if(!b.bouncing)fx.Line(b.pos,b.pos-b.velocity*.059f,.023f,
                        b.mark==Engraving.Plain?Tints[Bow]:TideGlint.Tone(b.mark),.66f);
            }
            game.Wilds.Render(fx,dt);
            ShowWatch(dt);
            fx.Render(dt);
            impulse=Advance(impulse,dt*5.36f);
            Kick=game.Eye.transform.TransformVector(new Vector3(Sin(impulse*18)*.072f,Cos(impulse*23)*.051f,0))*
                 (impulse*impulse*game.Shake);
        }

        void Contact(StrikeTrace d,FeedbackView v,bool local,int slot)
        {
            string sound="forge",text="";
            var tint=Tints[5];
            float punch=.51f,rate=1;
            switch(d.effect)
            {
                case Impact.Parry:sound="guard";text="fight.parry";punch=.95f;rate=1.21f;break;
                case Impact.Break:sound="break";text="fight.break";punch=.88f;tint=Tints[4];break;
                case Impact.Hurt:sound="hurt";tint=new Color(1,.35f,.24f);punch=.78f;break;
                case Impact.Block:sound="guard";text="fight.brace";tint=Color.white;break;
                case Impact.Weak:text="fight.weak";punch=.69f;rate=1.18f;break;
                case Impact.Splinter:sound="wood";tint=new Color(.94f,.669f,.26f);rate=.86f+slot*.076f;break;
                case Impact.Sand:sound="gravel";tint=new Color(.94f,.77f,.47f);punch=.41f;break;
                case Impact.Stone:tint=new Color(.92f,.93f,1);rate=1.32f;break;
                case Impact.Water:sound="splash";tint=Tints[0];break;
                case Impact.Magic:sound="chime";tint=Tints[2];break;
                case Impact.Dodge:sound="splash";text="fight.dodge";tint=Tints[0];rate=1.4f;break;
                case Impact.Shell:sound="guard";text="fight.shell";tint=Color.white;rate=.76f;break;
                case Impact.Finish:sound="break";text="fight.finisher";tint=Tints[0];punch=1;rate=.72f;break;
                case Impact.Intercept:sound="guard";text="fight.intercept";punch=.78f;rate=1.32f;break;
            }
            if(local && (d.damage!=0 || punch>.58f))impulse=Max(punch,impulse);
            if(d.mark!=Engraving.Plain)tint=TideGlint.Tone(d.mark);
            game.Sound(sound,rate,(local?.62f:.37f)/(1+slot*.12f));
            fx.Burst(d.point,tint,RoundToInt(18*punch*game.Feedback),1.26f*punch,d.effect);
            ref var echo=ref v.echoes[v.head];
            v.head=(v.head+1)%v.echoes.Length;
            echo.hit=d;
            echo.label=text.Length>0?game.T(text):"";
            if(d.damage!=0 && game.ShowNumbers)echo.label+=" "+RoundToInt(d.damage);
            echo.hue=tint;
            echo.time=.61f;
            echo.lateral=(v.head%3-1)*.31f;
        }

        public void Draw()
        {
            var me=Players[game.Local];
            if(me.pos.y>Limit)return;
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var spec=Foes[k];
                var e=Fight.enemies[k];
                if(NightWatch.Visitor(k)){WatchLabel(k,e,me);continue;}
                if(e.hp<=0 || k==1 && Fight.duel[game.Local].trainingTime>0 ||
                   (e.pos-me.pos).sqrMagnitude>(k==1?13:96))continue;
                if(Blocked(Chest(me.pos),AimPoint(k,e)))continue;
                if(spec.kind==Fauna.Tortoise)
                {
                    if(Able(me))game.TideBoss(e,spec);
                    continue;
                }
                var pos=e.pos+Vector3.up*(k==1?1.91f:1.71f);
                string title=game.T(spec.name);
                if(e.rush>0)title=game.T("fight.ram");
                else if(e.wind>0)title=game.T(spec.kind==Fauna.Boar?"fight.chargeLine":
                    spec.kind==Fauna.Weaver && !e.biting?"fight.castWeb":"fight.warn")+"  "+(CeilToInt(e.wind*10)*.1f).ToString("F1");
                else if(e.exposed>0 && !Missile(me.weapon))title=game.T("fight.arm");
                else if(e.stun>0)title=game.T("fight.reef");
                else if(e.armor>0)title+="  "+game.T("fight.armor")+CeilToInt(e.armor);
                game.Label(pos,title,e.wind>0?new Color(1,.62f,.39f):new Color(1,.94f,.83f),k==1?-1:e.hp/spec.life);
            }
            for(int i=0;i<2;i++)
            {
                var v=cues[i];
                foreach(var mark in v.echoes)
                {
                    if(mark.time<=0 || mark.label.Length==0)continue;
                    var offset=game.Eye.transform.right*mark.lateral;
                    float lift=game.ReducedMotion?.83f:1.14f-mark.time;
                    game.TideImpact(mark.hit.point+Vector3.up*lift+offset,mark.label,
                        mark.hit.effect,Color.Lerp(mark.hue,Color.white,.51f),mark.time);
                }
            }
            var d=Fight.duel[game.Local];
            var at=me.pos+Vector3.up*1.91f;
            if(d.trainingTime>0 && (Fight.enemies[1].pos-me.pos).sqrMagnitude<144)
                game.Label(Fight.enemies[1].pos+Vector3.up*2.07f,
                    game.T("fight.training",d.trainingHits,RoundToInt(d.trainingTotal)),Tints[5],d.trainingTime/1.88f);
            if(d.cut==Cut.Draw)
            {
                if(Missile(me.weapon))
                    at-=game.Eye.transform.right*.74f+Vector3.up*.41f;
                game.Label(at,game.T("fight.charge"),Tints[0],d.charge);
            }
            else if(d.cut==Cut.Guard && d.grace<=0)game.Label(at,game.T("fight.brace"),Color.white);
            else if(Able(me))StampLabel(me,at);
        }
    }
}
