using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        float rodView,rodBearing,rodPitch,landed;
        Vector3 bite;
        bool castView;

        float CastCamera(float dt,ref Vector3 target,ref float bearing,ref float angle)
        {
            if(Inside || Building)
            {
                castView=false;rodView=landed=0;return range;
            }
            Pole line=Me.pole;
            if(line.Active && !castView)
            {
                rodBearing=yaw;rodPitch=pitch;landed=0;
            }
            castView=line.Active;
            rodView=MoveTowards(rodView,castView?1:0,dt*2.76f);
            if(rodView<=0)return range;
            if(castView)bite=Tides.FloatAt(Local);
            // Frame the hook to one side of the shoulder, then arc round on the catch.
            float display=line.phase==CastPhase.Show?1:line.phase==CastPhase.Haul?
                InverseLerp(.08f,.66f,line.age):0;
            landed=Lerp(landed,display,1-Exp(-dt*10.3f));
            float f=SmoothStep(0,1,rodView);
            float y=rodBearing+DeltaAngle(rodBearing,yaw);
            float view=Lerp(52,119,landed)+line.yaw+y-rodBearing;
            float tilt=Clamp(Lerp(22,9,landed)+pitch-rodPitch,-13,52);
            float gap=(bite-target).Flat().magnitude;
            if(line.phase==CastPhase.Swing)gap=(line.hook-Me.pos.Flat()).magnitude;
            var center=Vector3.Lerp(target,bite,Lerp(.415f,.57f,landed));
            center.y=Max(center.y,Me.pos.y+.53f);
            target=Vector3.Lerp(target,center,f);
            bearing=LerpAngle(bearing,view,f);
            angle=Lerp(angle,tilt,f);
            return Max(1.94f,Lerp(Max(3.86f,1.74f+gap*.508f),2.58f,landed)+(range-4.65f)*.72f);
        }
    }

    public sealed partial class HuntTides
    {
        sealed class ReedRig
        {
            public readonly Transform root,pole,tip,crank,bob,bead;
            readonly HuntGame game;
            public readonly Pose[] prizes=new Pose[3];
            public CastPhase last;
            public float error,loose;
            public ReedRig(Transform parent,HuntGame session)
            {
                game=session;
                root=Art.Node("Fisherman's tackle",parent);
                pole=Art.Model("Seafolk/ReedRod",root);
                tip=Art.Find(pole,"Tip");crank=Art.Find(pole,"Reel");
                bob=Art.Model("Seafolk/BellFloat",root);
                bead=Art.Find(bob,"Line");
                game.KeepVisible(root);
            }

            public void Stroke(Pose body,QuayStance stance,Pole line,float t)
            {
                var actor=body.root;
                float flick=line.phase==CastPhase.Swing?Sin(PI*Clamp01(line.age/.32f)):0;
                float strike=line.phase==CastPhase.Haul?Sin(PI*Clamp01(line.age/.61f)):0;
                float show=line.phase==CastPhase.Haul?SmoothStep(0,1,line.age/ReelTime):
                    line.phase==CastPhase.Show?1:0;
                float wait=Sin(t*2.17f);
                float angle=Clamp(DeltaAngle(actor.eulerAngles.y,line.yaw),-84,84);
                float lean=6+wait-14*flick-12*strike-4*show;
                body.Turn("Spine",lean,angle*.77f-7+18*flick+5*show,3*strike);
                body.Turn("Head",-lean*.57f+9,angle*.21f+8-15*flick);
                float pitch=51+2*wait-87*flick-38*strike-32*show+(line.phase==CastPhase.Bite?10*line.Bait:0);
                float yaw=angle-4-16*show;
                var old=stance.Primary;
                var other=stance.SupportHand;
                var turn=Quaternion.Euler(0,angle,0);
                var rotation=Quaternion.Euler(pitch,yaw,0);
                Vector3 axis=rotation*Vector3.up;
                var aim=turn*new Vector3(-.081f,.887f+.16f*flick+.12f*strike+.04f*show,.35f-.17f*flick-.08f*show);
                float spool=line.phase==CastPhase.Haul?line.age*1180:line.phase==CastPhase.Swing?line.age*-930:0;
                crank.localRotation=Quaternion.Euler(spool,0,0);
                var relative=rotation*(crank.localPosition+crank.localRotation*new Vector3(.088f,.057f,0));
                var peg=rotation*Vector3.right;
                var right=old.Shoulder+HuntGrip.Wrist(axis)*HuntGrip.Palm(true);
                var left=other.Shoulder+HuntGrip.Wrist(peg)*HuntGrip.Palm(false)-relative;
                var hand=HuntGrip.Pair(aim,right,left);
                old.Reach(hand,axis);other.Reach(hand+relative,peg);
                pole.SetPositionAndRotation(old.Center,actor.rotation*rotation);
                error=(other.Center-crank.TransformPoint(.088f,.057f,0)).magnitude;
            }

            public void Display(Pole line,Vector3 target,float t)
            {
                bool hooked=line.phase==CastPhase.Show || line.phase==CastPhase.Haul;
                int kind=hooked?(int)line.kind:-1;
                if(kind>=0 && prizes[kind]==null)
                {
                    string key=CatchModels[kind];
                    prizes[kind]=new Pose(Art.Model(key,root),key,0,false);
                    game.KeepVisible(prizes[kind].root);
                }
                loose=0;
                for(int i=0;i<prizes.Length;i++)
                {
                    var model=prizes[i];
                    if(model==null)continue;
                    if(model.root.gameObject.activeSelf!=(kind==i))model.root.gameObject.SetActive(kind==i);
                    if(kind!=i)continue;
                    var hook=target-Vector3.up*.223f;
                    model.root.rotation=Quaternion.Euler(0,line.yaw+63+Sin(6*t)*26,0);
                    float size=Clamp(line.size/(i==0?32f:i==1?53f:75f),.76f,1.23f);
                    model.root.localScale=Vector3.one*size;
                    model.Turn("Body",-84+Sin(t*14)*10,Sin(t*12)*18);
                    model.Turn("Tail",-4,28*Sin(t*25));
                    model.root.position+=hook-model.Joint("Hook").position;
                    loose=(hook-model.Joint("Hook").position).magnitude;
                }
            }
        }

        readonly ReedRig[] tackle=new ReedRig[2];
        internal float CrankGap(int i)=>tackle[i]?.error??0;
        internal float MouthGap(int i)=>tackle[i]?.loose??0;
        internal Vector3 FloatAt(int i)=>tackle[i]?.bob.position??default;

        void Poles()
        {
            for(int i=0;i<2;i++)
            {
                var h=Rider(i);
                var rig=tackle[i];
                if(!h.active || !h.pole.Active || !game.Bodies[i].root.gameObject.activeSelf)
                {
                    if(rig!=null && rig.root.gameObject.activeSelf)
                    {rig.root.gameObject.SetActive(false);rig.last=CastPhase.Idle;}
                    continue;
                }
                if(rig==null)rig=tackle[i]=new ReedRig(root,game);
                if(!rig.root.gameObject.activeSelf)rig.root.gameObject.SetActive(true);
                float t=game.State.time;
                var line=h.pole;
                rig.Stroke(game.Bodies[i],game.Combat.Stance(i),line,t);
                float quick=Sin(t*23);
                bool nibble=line.phase==CastPhase.Waiting && line.wait-line.age<.56f;
                bool sinking=line.phase==CastPhase.Bite;
                float bounce=sinking?-.092f+.087f*quick:nibble?.044f*quick:.017f*Sin(t*3);
                Vector3 hook=line.hook.Up(Level(line.hook)+bounce+.037f);
                Vector3 tip=rig.tip.position;
                if(line.phase==CastPhase.Swing)
                {
                    float travel=InverseLerp(.18f,ThrowTime,line.age);
                    hook=Vector3.Lerp(tip-Vector3.up*.74f,hook,travel)+Vector3.up*(1.1f*Sin(PI*travel));
                }
                float lifted=line.phase==CastPhase.Haul?SmoothStep(0,1,line.age/ReelTime):
                    line.phase==CastPhase.Show?1:0;
                if(lifted>0)
                {
                    Vector3 exhibit=tip-Vector3.up*1.23f+rig.pole.right*(.16f*Sin(6*t));
                    hook=Vector3.Lerp(hook,exhibit,lifted)+Vector3.up*(.47f*Sin(PI*lifted));
                }
                rig.bob.SetPositionAndRotation(hook,Quaternion.Euler(0,line.yaw,Sin(t*4)*8+(sinking?17*quick:0)));
                rig.Display(line,hook,t);
                LineTo(tip,rig.bead.position,.088f+(1-lifted)*.084f,!sinking);
                if(lifted>0)lines.Line(hook,hook-Vector3.up*.226f,.009f,Muslin,.92f);
                if(line.phase==CastPhase.Waiting || sinking)
                {
                    float u=Repeat(t*(sinking?2.81f:.95f),1);
                    lines.Ring(line.hook.Up(Level(line.hook)+.061f),0,360,.09f+u*.44f,.027f,Spume,.74f*(1-u),20);
                    if(sinking)lines.Glow(hook+Vector3.up*.114f,.24f,Bob,.9f);
                }
                if(rig.last!=line.phase)BiteCue(i,line.phase,hook);
                rig.last=line.phase;
                if(i==game.Local && !Building)game.Prompt=RodCaption(line);
            }
        }

        void LineTo(Vector3 from,Vector3 to,float sag,bool slack)
        {
            var p=from;
            for(int j=1;j<=12;j++)
            {
                float w=j/12f;
                var q=Vector3.Lerp(from,to,w)-Vector3.up*(slack?sag*4*w*(1-w):0);
                lines.Line(p,q,.009f,Muslin,.83f);
                p=q;
            }
        }

        void BiteCue(int i,CastPhase phase,Vector3 hook)
        {
            if((Rider(game.Local).pos-hook).sqrMagnitude>361)return;
            if(phase==CastPhase.Bite || phase==CastPhase.Haul || phase==CastPhase.Waiting)
            {
                lines.Burst(hook,Spume,phase==CastPhase.Waiting?5:9,.37f,Impact.Water);
                game.Sound(phase==CastPhase.Bite?"chime":"splash",phase==CastPhase.Haul?1.24f:1,.42f);
            }
            if(phase==CastPhase.Show && i==game.Local)game.Sound("drop",1.07f);
        }

        string RodCaption(Pole line)
        {
            switch(line.phase)
            {
                case CastPhase.Swing:return game.T("rod.throw");
                case CastPhase.Waiting:return game.T(line.wait-line.age<.56f?"rod.nibble":"rod.wait");
                case CastPhase.Bite:return game.T("rod.strike");
                case CastPhase.Haul:return game.T("rod.pull");
                default:return game.T("rod.landed",game.T(FishNames[(int)line.kind]),line.size,line.longest);
            }
        }
    }
}
