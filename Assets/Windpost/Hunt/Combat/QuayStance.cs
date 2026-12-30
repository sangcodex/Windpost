using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    sealed class QuayStance
    {
        readonly Transform[] tools=new Transform[Length.Length];
        readonly Transform second,buckler,arrow,root,sheath;
        readonly Transform upper,lower,top,bottom,orbit,streamerA,streamerB;
        readonly Pose pose;
        readonly HuntArm main,other;
        readonly BladePath primaryPath=new BladePath(),secondaryPath=new BladePath();
        readonly BeltClasp clasp;
        readonly Transform[] studs=new Transform[4];
        readonly Vector3 rest=new Vector3(-.291f,.604f,.225f);
        readonly Vector3 restAxis=new Vector3(-.544f,-.241f,.766f).normalized;

        public QuayStance(Pose body,Transform owner)
        {
            pose=body;
            pose.expedition=new Expedition(body,this);
            clasp=new BeltClasp(pose);
            root=Art.Node("Arsenal",owner);
            main=new HuntArm(body,true);
            other=new HuntArm(body,false);
            for(int w=0;w<tools.Length;w++)tools[w]=QuayForge.Weapon(w,root);
            second=QuayForge.Weapon(Twins,root);
            buckler=QuayForge.Shield(root);
            arrow=QuayForge.Arrow(root);
            sheath=Art.Model("Tidearms/Sheath",tools[0]);
            upper=Art.Find(tools[Bow],"Upper");
            lower=Art.Find(tools[Bow],"Lower");
            top=Art.Find(upper,"NotchUpper");
            bottom=Art.Find(lower,"NotchLower");
            orbit=Art.Find(tools[Staff],"Orbit");
            streamerA=Art.Find(tools[Spear],"PennonA");
            streamerB=Art.Find(tools[Spear],"PennonB");
            for(int j=0;j<studs.Length;j++)
            {
                var pin=new Carving();
                pin.Tube(Vector3.zero,Vector3.forward*.011f,.011f,Carving.Color(0xe5b76e,Carving.Brass),6);
                pin.Tube(Vector3.forward*.011f,Vector3.forward*.015f,.007f,Carving.Color(0xffaf46,Carving.Glow),5);
                studs[j]=QuayForge.Bake(pin,"Forge mark",body.Joint("Spine"));
                studs[j].localPosition=new Vector3((j-1.5f)*.029f,-.051f,.143f);
            }
        }

        static void Active(Transform t,bool value)
        {
            if(t.gameObject.activeSelf!=value)t.gameObject.SetActive(value);
        }

        // Used by in-player QA on the rendered transforms, including both hands on a polearm.
        internal float Offset(int weapon)
        {
            var item=tools[weapon];
            if(weapon==Bow)return Vector3.Distance(other.Center,item.position);
            float gap=Vector3.Distance(main.Center,item.position);
            if(weapon==Twins)return Max(gap,Vector3.Distance(other.Center,second.position));
            if(weapon==0)return Max(gap,Vector3.Distance(other.Center,buckler.position-buckler.forward*.082f));
            float support=HuntGrip.Support(weapon);
            if(support==0)return gap;
            return Max(gap,Vector3.Distance(other.Center,item.position+item.up*support));
        }

        internal Transform Held(int weapon,bool off)=>off?second:tools[weapon];
        internal Vector3 Shield=>buckler.position;
        internal Transform Equipment=>root;
        internal bool Carried {get;private set;}

        internal Vector3 Launch(int w)=>w==Bow?arrow.position:orbit.position;

        public void Animate(Hunter h,Duel d,TideGlint fx,float time,float gait,int? visibleAppearance=null)
        {
            int w=h.weapon;
            int style=visibleAppearance??h.appearance;
            bool armed=!h.stowed && !h.swimming && !h.scrambling && !h.rope.hooked && !h.boat &&
                       h.pos.y<Limit && (h.hands<=0 || d.cut!=Cut.Idle) && d.cut!=Cut.Roll;
            Active(root,h.active && h.hp>0 && !h.AtRest && !h.boat && !h.pole.Active && pose.root.gameObject.activeSelf);
            if(h.AtRest || h.boat || h.pole.Active)
            {
                float grip=h.rest==Resting.Asleep?.55f:.32f;
                main.Relax(grip);other.Relax(grip);
                return;
            }
            if(!h.active)return;
            clasp.Select(h.gear.pin);
            for(int j=0;j<studs.Length;j++)Active(studs[j],h.level>j+1);
            if(h.hp<=0){main.Relax();other.Relax();return;}
            for(int j=0;j<tools.Length;j++)Active(tools[j],j==w);
            Active(second,w==Twins);
            Active(buckler,w==0);
            Carried=!armed;
            Active(sheath,!armed && w==0 && d.cut!=Cut.Roll);
            if(!armed){Carry(h,d,w,fx,style);return;}
            var cut=d.cut;
            var t=Timing(cut,w);
            bool draw=cut==Cut.Draw,cast=cut==Cut.Cast,block=cut==Cut.Guard;
            bool swing=Swing(cut),step=cut==Cut.Step;
            float flow=t.Flow(d.age);
            float cycle=Sin(PI*Clamp01(d.age/t.total));
            float weight=draw?1:block?SmoothStep(0,1,d.age/.076f):swing || step?t.Weight(d.age):0;
            if(cut==Cut.Crush && d.age<t.start)weight=1;
            if(w==Staff)orbit.localRotation=Quaternion.Euler(0,21*Sin(time*2)+weight*46,time*33+flow*360);
            if(w==Spear)
            {
                float gust=Sin(6*time)*6+Min(30,h.speed*5)+22*weight;
                streamerA.localRotation=Quaternion.Euler(gust,4,Sin(time*7)*6);
                streamerB.localRotation=Quaternion.Euler(gust*.82f,-4,Cos(time*5)*9);
            }
            if(swing || draw)
            {
                bool winding=draw || cut==Cut.Crush && d.age<t.start;
                if(winding)new HuntStrike(d.preparation,w,0).Apply(pose,1);
                var strike=new HuntStrike(draw?Cut.Crush:cut,w,draw?0:flow);
                strike.Apply(pose,winding?Transition(d,w):weight);
            }
            if(step || block || cut==Cut.Hurt)
            {
                float amount=cut==Cut.Hurt?cycle:weight;
                var hips=pose.Joint("Body");
                hips.localPosition+=new Vector3(0,step?-.155f:-.061f,.025f)*amount;
                hips.localRotation*=Quaternion.Euler(0,0,step?amount*-9:0);
                float lean=step?49:block?18:d.recoil.z*26;
                float shove=cut==Cut.Hurt?d.recoil.x*amount:0;
                pose.Turn("Spine",lean*amount,shove*14,-shove*22);
                pose.Turn("Head",-lean*amount*.63f,-shove*17,shove*12);
                pose.Turn("Scarf",step?42*amount:amount*13);
            }
            if((swing || step || draw || block) && h.ground && h.speed<.65f)
            {
                float l=weight*(step?62:34),r=weight*(step?36:24);
                pose.Turn("LegL",-l,0,7*weight);
                pose.Turn("LegR",-r*.46f,0,-6*weight);
                pose.Turn("KneeL",l*1.38f);
                pose.Turn("KneeR",r*1.46f);
                pose.Turn("CoatL",-l*.79f);pose.Turn("CoatR",-r*.36f);
                pose.Turn("FootL",-.38f*l);pose.Turn("FootR",-r);
            }
            var weapon=tools[w];
            bool nocked=w==Bow && (draw || swing && !cast) && !d.sent && weight>.70f;
            Active(arrow,nocked);
            if(w==Bow)
            {
                Archery(weapon,d,block || cast?0:weight,nocked,fx);
                fx.Inlay(weapon,w,h.gear.Mark(w),time,weight);
                return;
            }
            Vector3 right=rest,axis=restAxis;
            if(w==Heavy)
            {
                right=new Vector3(-.096f,.737f,.284f);
                axis=new Vector3(-.648f,.535f,.568f).normalized;
            }
            else if(w==Spear)
            {
                right=new Vector3(-.182f,.655f,.208f);
                axis=new Vector3(.67f,.426f,.612f).normalized;
            }
            else if(w==Staff)axis=new Vector3(-.156f,1,.055f).normalized;
            bool featured=pose.expedition.Kit;
            if(featured && w==Staff)right=new Vector3(-.262f,.903f,.208f);
            if(featured && w==Heavy)
            {
                right=new Vector3(-.109f,.878f,.291f);
                axis=new Vector3(-.72f,.616f,.352f).normalized;
            }
            if(featured && w==Twins)
            {
                right=new Vector3(-.305f,.799f,.274f);
                axis=new Vector3(-.598f,-.093f,.796f).normalized;
            }
            if(block)
            {
                var guard=featured && w==Heavy?new Vector3(-.094f,.946f,.326f):new Vector3(-.227f,.82f,.326f);
                right=Vector3.Lerp(right,guard,weight);
                axis=Vector3.Slerp(axis,new Vector3(.774f,.64f,.112f).normalized,weight);
            }
            else if(swing || draw)
            {
                if(cast)
                {
                    right=Vector3.Lerp(right,new Vector3(-.233f,.934f,.273f),weight);
                    axis=Vector3.Slerp(axis,new Vector3(-.117f,1,.31f).normalized,weight);
                }
                else PlaceBlade(d,w,flow,weight,false,ref right,ref axis);
            }
            else if(h.ground && cut==Cut.Idle)
            {
                float lead=gait*(w==Heavy?.5f:1);
                right.y+=.026f*Abs(lead)+Sin(time*2.7f)*.008f;
                right.z+=.074f*lead;
                axis=Quaternion.Euler(lead*8,lead*9,Sin(time*1.26f)*1.46f)*axis;
            }
            Transform body=pose.root;
            if(w==Heavy || w==Spear)right=HuntGrip.Fit(right,axis,main.Shoulder,other.Shoulder,w);
            var direction=body.TransformDirection(axis);
            weapon.SetPositionAndRotation(main.Reach(right,axis),body.rotation*Edge(axis,w,weight));
            fx.Inlay(weapon,w,h.gear.Mark(w),time,weight);
            bool trail=swing && !cast && !Missile(w);
            if(trail)fx.Wake(primaryPath,weapon,body.position,d,t,false,time,h.gear.Mark(w),style);
            if(draw || cast)
            {
                var tip=weapon.position+direction*Length[w];
                fx.Line(tip,tip-direction*(.12f+.52f*d.charge),.052f,Tints[h.role],.69f);
                fx.Ring(tip,0,360,.092f+d.charge*.12f,.027f,Tints[h.role],.76f,7);
            }
            if(w==Twins)
            {
                right.x*=-1;axis.x*=-1;
                if(h.ground && cut==Cut.Idle)right.z-=.148f*gait;
                if(featured && !swing && !draw)
                {
                    float cross=block?weight:0;
                    right=Vector3.Lerp(new Vector3(.287f,.795f,.239f),new Vector3(.201f,.882f,.365f),cross);
                    axis=Vector3.Slerp(new Vector3(.57f,.09f,.79f).normalized,
                        new Vector3(-.72f,.661f,.13f).normalized,cross);
                }
                if((swing || draw) && !cast)
                {
                    var hand=featured?new Vector3(.287f,.795f,.239f):rest; if(!featured)hand.x*=-1;
                    var blade=featured?new Vector3(.57f,.09f,.79f).normalized:restAxis; if(!featured)blade.x*=-1;
                    PlaceBlade(d,w,flow,weight,true,ref hand,ref blade);
                    right=hand;axis=blade;
                }
                second.SetPositionAndRotation(other.Reach(right,axis),
                    body.rotation*Edge(axis,w,weight)*Quaternion.Euler(0,180,0));
                fx.Inlay(second,w,h.gear.Mark(w),time,weight);
                if(trail)fx.Wake(secondaryPath,second,body.position,d,t,true,time,h.gear.Mark(w),style);
            }
            else if(w==Heavy || w==Spear)
                other.Reach(body.InverseTransformPoint(weapon.position)+axis*HuntGrip.Support(w),axis);
            else if(w==0)
            {
                var grip=Vector3.Lerp(new Vector3(.319f,.671f,.204f),
                    block?new Vector3(.05f,.898f,.396f):new Vector3(.411f,.601f,-.156f),weight);
                if(cut==Cut.Idle && h.ground)grip.z-=.093f*gait;
                var where=other.Reach(grip,Vector3.up);
                buckler.rotation=body.rotation*Quaternion.Euler(0,block?Lerp(48,4,weight):48,0);
                buckler.position=where+buckler.forward*.082f;
            }
            else other.Relax(cast?1-weight:.26f);
        }

        internal HuntArm Primary=>main;
        internal HuntArm SupportHand=>other;

        void Carry(Hunter h,Duel d,int w,TideGlint fx,int style)
        {
            main.Relax(h.boat?.87f:h.rope.hooked || h.hands>0 && h.gesture==Chore.Hammer?1:.23f);
            other.Relax(h.boat?.87f:h.rope.hooked?1:.23f);
            Active(arrow,false);
            var spine=pose.Joint("Spine");
            var weapon=tools[w];
            float depth=StarfallWardrobe.Look(style).Role==0?.217f:.32f;
            var offset=new Vector3(.215f,-.192f,-depth);
            var rotation=Quaternion.Euler(-13,0,4);
            if(w==Staff)
            {
                offset=new Vector3(.254f,.034f,-depth);
                rotation=Quaternion.Euler(-7,0,-4);
            }
            if(w==Spear)
            {
                rotation=Quaternion.Euler(-12,0,-6);
                offset.y=-.12f;
            }
            if(w==Bow)
            {
                offset=new Vector3(-.096f,.071f,-depth-.078f);
                rotation=Quaternion.Euler(0,12,-39);
                upper.localRotation=lower.localRotation=Quaternion.identity;
            }
            if(w==Twins || w==0)
            {
                offset=new Vector3(.264f,.014f,-.064f);
                rotation=Quaternion.Euler(w==0?-117:-119,-2,1)*Quaternion.Euler(0,71,0);
            }
            var anchor=spine;
            if(h.swimming || h.scrambling || h.boat || d.cut==Cut.Roll)
            {
                anchor=pose.root;
                if(d.cut==Cut.Roll)
                {
                    Tuck(weapon,w,h.yaw,fx);
                    return;
                }
                offset+=Vector3.up*.723f;
                if(w==0 || w==Twins)
                {
                    offset=new Vector3(.292f,1.37f,-depth);
                    rotation=Quaternion.Euler(0,0,179)*Quaternion.Euler(0,40,0);
                }
            }
            else if(Winding.Track(h.pos,out var arc))
            {
                anchor=pose.root;
                Winding.Sling(anchor,arc,w,out offset,out rotation);
            }
            else if(HuntBoot.OnFlight(h.pos) && (w==0 || w==Twins))
            {
                offset.y+=.096f;
                rotation=Quaternion.Euler(-95,-9,1)*Quaternion.Euler(0,65,0);
            }
            weapon.SetPositionAndRotation(anchor.TransformPoint(offset),anchor.rotation*rotation);
            if(w==Bow && pose.root.gameObject.activeInHierarchy)fx.Line(top.position,bottom.position,.006f,new Color(.99f,.825f,.55f));
            else if(w==Twins)
                second.SetPositionAndRotation(anchor.TransformPoint(new Vector3(-offset.x,offset.y,offset.z)),
                    anchor.rotation*new Quaternion(rotation.x,-rotation.y,-rotation.z,rotation.w));
            else if(w==0)
                buckler.SetPositionAndRotation(spine.TransformPoint(new Vector3(-.276f,-.072f,-.097f)),
                    spine.rotation*Quaternion.Euler(-8,-120,0));
        }

        // Brace the shaft parallel to the roll axis. The hands travel with the
        // tucked shoulders while the edge and both tips clear the floor.
        void Tuck(Transform weapon,int w,float yaw,TideGlint fx)
        {
            var root=pose.root;
            var axle=Quaternion.Euler(0,yaw,0)*Vector3.right;
            var axis=root.InverseTransformDirection(axle);
            var turn=Quaternion.FromToRotation(Vector3.up,axis);
            if(w==Bow)
            {
                var left=other.Reach(new Vector3(.302f,.666f,.376f),axis);
                weapon.SetPositionAndRotation(left,root.rotation*turn);
                fx.Line(top.position,bottom.position,.006f,new Color(.99f,.825f,.55f));
                return;
            }
            if(Supports(w))
            {
                if(w==Heavy)axis=-axis;
                var socket=HuntGrip.Fit(new Vector3(-.116f,.702f,.358f),axis,main.Shoulder,other.Shoulder,w);
                var grip=main.Reach(socket,axis);
                weapon.SetPositionAndRotation(grip,root.rotation*Quaternion.FromToRotation(Vector3.up,axis));
                other.Reach(socket+HuntGrip.Support(w)*axis,axis);
                return;
            }
            var primary=main.Reach(new Vector3(-.372f,.669f,.327f),-axis);
            weapon.SetPositionAndRotation(primary,root.rotation*Quaternion.FromToRotation(Vector3.up,-axis));
            if(w==Twins)
                second.SetPositionAndRotation(other.Reach(new Vector3(.372f,.669f,.327f),axis),root.rotation*turn);
            if(w==0)
            {
                var left=other.Reach(new Vector3(.388f,.687f,.327f),Vector3.up);
                buckler.rotation=root.rotation*Quaternion.Euler(0,89,0);
                buckler.position=left+buckler.forward*.082f;
            }
        }

        static bool Supports(int w)=>w==Heavy || w==Spear;

        static Quaternion Edge(Vector3 axis,int weapon,float amount)
        {
            var strike=Quaternion.FromToRotation(Vector3.up,axis);
            if(weapon==Staff || weapon==Spear || amount>=1)return strike;
            var normal=Vector3.ProjectOnPlane(Vector3.forward,axis);
            if(normal.sqrMagnitude<.008f)return strike;
            return Quaternion.Slerp(Quaternion.LookRotation(normal,axis),strike,amount);
        }

        static void PlaceBlade(Duel d,int w,float flow,float weight,bool off,ref Vector3 point,ref Vector3 axis)
        {
            if(d.cut!=Cut.Draw && (d.cut!=Cut.Crush || d.age>=Timing(d.cut,w).start))
            {
                PoseBlade(d.cut,w,flow,weight,off,d.tilt,ref point,ref axis);
                return;
            }
            PoseBlade(d.preparation,w,0,1,off,d.tilt,ref point,ref axis);
            PoseBlade(Cut.Crush,w,0,Transition(d,w),off,d.tilt,ref point,ref axis);
        }

        static void PoseBlade(Cut cut,int w,float flow,float weight,bool off,float tilt,ref Vector3 point,ref Vector3 axis)
        {
            Blade(cut,w,flow,out var hand,out var tip,off,tilt);
            point=Vector3.Lerp(point,hand,weight);
            axis=Vector3.Slerp(axis,(tip-hand).normalized,weight);
        }

        void Archery(Transform bow,Duel d,float weight,bool nocked,TideGlint fx)
        {
            var body=pose.root;
            var ready=Quaternion.Euler(0,-82,-12);
            var angle=Quaternion.Slerp(ready,Quaternion.Euler(-d.elevation,0,0),weight);
            float tension=nocked?SmoothStep(0,1,InverseLerp(.70f,1,weight)):0;
            float pickup=!d.sent && Swing(d.cut) && d.cut!=Cut.Cast && !nocked?
                SmoothStep(0,1,d.age/(Timing(d.cut,Bow).start*.64f)):0;
            // The string returns immediately. Keep the drawing hand at the
            // cheek for a beat, then open the fingers and lower the elbow.
            float elapsed=d.sent && Swing(d.cut) && d.cut!=Cut.Cast?
                Max(0,d.age-Timing(d.cut,Bow).start):1;
            float follow=SmoothStep(0,1,InverseLerp(.289f,.078f,elapsed));
            float pull=Lerp(.149f,HuntGrip.Pull(d.charge),Max(tension,follow));
            Vector3 at,nock;
            if(nocked || follow>0 || pickup>0)
            {
                HuntGrip.Archery(main.Shoulder,other.Shoulder,angle,weight,pull,out at,out nock);
                if(!nocked)
                {
                    var restGrip=HuntGrip.BowGrip(weight);
                    at=Vector3.Lerp(restGrip,at,Max(pickup,follow));
                }
            }
            else
            {
                at=HuntGrip.BowGrip(weight);
                nock=default;
            }
            bow.SetPositionAndRotation(other.Reach(at,angle*Vector3.up),body.rotation*angle);
            if(nocked)
            {
                nock=main.Reach(nock,angle*Vector3.forward,true);
                arrow.SetPositionAndRotation(nock+bow.forward*.64f,bow.rotation*Quaternion.Euler(90,0,0));
            }
            else
            {
                if(follow>0)
                {
                    var slip=angle*new Vector3(-.056f,.016f,-.036f)*SmoothStep(0,1,elapsed/.087f);
                    main.Guide(nock+slip,angle*Vector3.forward,follow);
                }
                else if(pickup>0)main.Guide(nock,angle*Vector3.forward,pickup);
                main.Relax(Lerp(.26f,.067f,follow));
                nock=bow.position-bow.forward*.149f;
            }
            float snap=d.sent?Sin(d.age*110)*Exp(-Max(0,d.age-Timing(d.cut,Bow).start)*32)*2.5f:0;
            float bend=tension*(9+7*d.charge)+snap;
            upper.localRotation=Quaternion.Euler(-bend,0,0);
            lower.localRotation=Quaternion.Euler(bend,0,0);
            var thread=new Color(.99f,.825f,.55f);
            fx.Line(nock,top.position,.006f,thread);
            fx.Line(nock,bottom.position,.006f,thread);
        }
    }
}
