using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.StarfallWardrobe;

namespace Windpost
{
    // The original stance still drives reach, sweeps, root travel and local hit-stop.
    // Only its shell is replaced. None of the visuals below can deal damage.
    sealed class Expedition
    {
        readonly Pose pose;
        readonly QuayStance stance;
        readonly Renderer[] shell;
        readonly Dictionary<string,Transform> rig=new();
        readonly MaterialPropertyBlock properties=new();
        readonly Transform[] props=new Transform[2];
        Renderer[] concealed;
        ExpeditionKit kit;
        Limb left,right;
        int style=-1,alternate=-1,series;
        float clock,drift,twist,quiet;
        public float Inspect=-1;
        public int ForceDetail=-1;
        public float GripError {get;private set;}
        public float SocketTravel=>Max(left.SocketTravel,right.SocketTravel);
        public float HandAngle=>Max(left.HandAngle,right.HandAngle);
        public float AnkleHeight=>Min(left.AnkleHeight,right.AnkleHeight);
        public ExpeditionKit Kit=>kit;
        internal Vector3 AlignHandles(Vector3 center,Vector3 a,Vector3 b)
        {
            var actor=pose.root;
            var forward=actor.forward;
            var d=right.Shortfall(actor.TransformPoint(center+a),forward);
            d+=left.Shortfall(actor.TransformPoint(center+b)+d,forward);
            return center+actor.InverseTransformVector(d);
        }

        internal float CarryBasket(Vector3 gripR,Vector3 gripL,Vector3 axis)
        {
            if(!kit)return 0;
            GripError=Max(right.Hold(gripR,axis),left.Hold(gripL,axis));
            return GripError;
        }
        public Transform Blade(int i)=>props[i];
        public void Settle(float amount,bool seated)
        {
            left.Settle(kit.transform,amount,seated);
            right.Settle(kit.transform,amount,seated);
        }
        public bool NearWater {get;set;}
        bool Knight=>Look(style).DefaultSkin==Kael;
        bool Mystic=>style==Lyssia;
        static readonly string[] Names=System.Enum.GetNames(typeof(Cut));

        public Expedition(Pose pose,QuayStance stance)
        {
            this.pose=pose;
            this.stance=stance;
            shell=pose.root.GetComponentsInChildren<Renderer>(true);
        }

        void Restore()
        {
            if(concealed!=null)
                foreach(var part in concealed)if(part)part.enabled=true;
            concealed=null;
            alternate=-1;
        }

        public void Select(int index)
        {
            if(style==index)return;
            Restore();
            if(kit)
            {
                kit.gameObject.SetActive(false);
                if(Application.isPlaying)Object.Destroy(kit.gameObject);
                else Object.DestroyImmediate(kit.gameObject);
                kit=null;
            }
            rig.Clear();
            left=right=null;
            props[0]=props[1]=null;
            style=index;
            foreach(var part in shell)part.enabled=index<LegacyCount;
            if(index<LegacyCount)return;
            var prefab=Resources.Load<GameObject>(Look(index).Prefab);
            if(!prefab)throw new System.IO.InvalidDataException(Look(index).Prefab);
            kit=Object.Instantiate(prefab,pose.root,false).GetComponent<ExpeditionKit>();
            kit.name=prefab.name;
            kit.transform.localScale=Vector3.one*(Knight?.879f:Mystic?.854f:.833f);
            foreach(var bone in kit.bones)rig.Add(bone.name,bone);
            left=new Limb(rig,pose,"L",1);
            right=new Limb(rig,pose,"R",-1);
            props[0]=kit.weapon;
            if(Look(index).Weapon==Twins)
                props[1]=Object.Instantiate(kit.weapon,kit.transform,false);
            twist=drift=quiet=0;
        }

        void Equip(int w)
        {
            if(alternate==w)return;
            Restore();
            alternate=w;
            bool own=w==Look(style).Weapon;
            foreach(var item in props)if(item)item.gameObject.SetActive(own);
            if(!own)return;
            var old=new List<Renderer>();
            old.AddRange(stance.Held(w,false).GetComponentsInChildren<Renderer>(true));
            if(w==Twins)old.AddRange(stance.Held(w,true).GetComponentsInChildren<Renderer>(true));
            concealed=old.ToArray();
            foreach(var part in concealed)part.enabled=false;
        }

        public void Play(Hunter h,Duel d,TideGlint fx,Camera camera,float time,float dt,float preview=-1)
        {
            if(!kit)return;
            Equip(h.weapon);
            var root=kit.transform;
            var cut=d.cut;
            bool attack=Swing(cut);
            bool carry=stance.Carried && cut!=Cut.Roll;
            int w=h.weapon;
            var span=Timing(cut,w);
            float phase=span.Flow(d.age);
            float force=cut==Cut.Guard?SmoothStep(0,1,d.age/.076f):cut==Cut.Draw?1:
                attack || cut==Cut.Hurt || cut==Cut.Step?span.Weight(d.age):0;
            bool far=ForceDetail==1 || ForceDetail<0 && (camera.transform.position-root.position).sqrMagnitude>256;
            kit.Detail(far);
            float speed=Clamp01(h.speed/5);
            clock+=dt*Lerp(.37f,2.6f,speed);
            if(d.stop<=0)drift=Lerp(drift,speed+force,1-Exp(-9*dt));
            twist=Lerp(twist,attack?(phase-.5f)*force:0,1-Exp(-14*dt));
            string gait=h.speed<.2f?"Idle":h.speed<3?"Walk":h.speed<5.2f?"Run":"Sprint";
            bool playing=cut!=Cut.Idle;
            float sample=attack && cut!=Cut.Cast?phase:cut==Cut.Guard || cut==Cut.Draw?.5f:Clamp01(d.age/span.total);
            kit.Sample(playing?Names[(int)cut]:gait,playing?sample:preview>=0?preview:Repeat(clock,1));
            var pelvis=rig["Hips"];
            var delta=pose.Joint("Body").localPosition-Vector3.up*.58f;
            float scale=root.localScale.x;
            pelvis.localPosition=Vector3.up*.945f+delta/scale;
            pelvis.localRotation=Quaternion.Slerp(pose.Joint("Body").localRotation,pelvis.localRotation,.34f*force);
            var old=pose.Joint("Spine").localRotation;
            rig["Spine"].localRotation=Quaternion.Slerp(Quaternion.identity,old,.47f);
            var chest=rig["Chest"];
            chest.localRotation=Quaternion.Slerp(Quaternion.Slerp(Quaternion.identity,old,.53f),chest.localRotation,.34f*force);
            rig["Neck"].localRotation=Quaternion.Slerp(Quaternion.identity,rig["Neck"].localRotation,.47f*force);
            rig["Head"].localRotation=pose.Joint("Head").localRotation*Quaternion.Euler(1.4f*Sin(2.7f*time),0,0);
            rig["Hair"].localRotation=Quaternion.Euler(2+11*drift+Sin(3*time)*2,-28*twist,2*Sin(2*time));
            rig["HairTip"].localRotation=Quaternion.Euler(4+7*drift+3*Sin(4*time),-39*twist,3*Sin(3*time));
            rig["Cape"].localRotation=Quaternion.Euler(4+25*drift+2*Sin(3*time),-24*twist,2*Sin(2*time));
            rig["CapeTip"].localRotation=Quaternion.Euler(5+14*drift+4*Sin(4*time),-18*twist,4*Sin(4*time));
            if(!Knight)
            {
                // Keep the long locks outside the mantle while the tips swing freely.
                var nape=rig["Head"].TransformPoint(0,.08f,-.127f);
                var collar=chest.TransformPoint(0,.33f,-.127f);
                rig["Hair"].SetPositionAndRotation(Vector3.Lerp(nape,collar,.82f),
                    rig["Cape"].rotation*Quaternion.Euler(6,0,0));
            }
            bool plant=h.ground && !h.boat && !h.swimming && !h.AtRest && cut!=Cut.Roll && h.hp>0;
            left.Leg(plant,force);
            right.Leg(plant,force);
            if(h.rest==Resting.Seated)
            {
                float sit=SmoothStep(0,1,h.RestPose(time));
                pelvis.localPosition=Vector3.Lerp(pelvis.localPosition,new Vector3(0,.557f,.026f)/scale,sit);
                left.Settle(root,sit,true,.2235f);
                right.Settle(root,sit,true,.2235f);
                rig["Cape"].localRotation=Quaternion.Euler(24*sit,0,0);
                rig["CapeTip"].localRotation=Quaternion.Euler(-28*sit,0,0);
            }
            bool own=w==Look(style).Weapon;
            bool live=stance.Equipment.gameObject.activeSelf;
            var main=stance.Held(w,false);
            var other=stance.Held(w,true);
            quiet=own && live && !carry && !playing && h.speed<.1f && h.ground?quiet+dt:0;
            float inspect=Inspect<0?Clamp01((Repeat(quiet,10.8f)-4.8f)/2.9f):Inspect;
            float glance=SmoothStep(0,1,Min(inspect*3,(1-inspect)*3));
            if(own)
            {
                for(int i=0;i<(w==Twins?2:1);i++)
                {
                    var prop=props[i];
                    prop.gameObject.SetActive(live);
                    var original=i==0?main:other;
                    prop.localScale=Vector3.one/scale;
                    prop.SetPositionAndRotation(original.position,original.rotation);
                    if(carry && w==Heavy && !Winding.Track(h.pos,out _))
                    {
                        var back=rig["Back_Weapon"];
                        prop.SetPositionAndRotation(back.TransformPoint(.23f,.275f,-.08f),back.rotation*Quaternion.Euler(191,0,31));
                    }
                }
                if(glance>0 && !playing && live && !carry)
                {
                    Examine(glance,inspect);
                    main=props[0];
                    if(w==Twins)other=props[1];
                }
                if(Mystic)
                    for(int i=0;i<3;i++)
                    {
                        var orbit=props[0].GetChild(i+2);
                        orbit.localPosition=Vector3.up*(.785f+.033f*Sin(time*3+i)+.153f*force*(i-1));
                        orbit.localRotation=Quaternion.Euler(22*i+force*90,time*52*(i+1)+i*40,phase*360);
                    }
                float pulse=Knight?.56f+d.charge*1.9f:.52f+.17f*Sin(time*3)+force;
                if(w==Twins && NearWater)pulse+=.84f+.23f*Sin(time*5);
                properties.SetFloat("_Pulse",pulse);
                foreach(var prop in props)if(prop)prop.GetComponent<Renderer>().SetPropertyBlock(properties);
            }
            GripError=0;
            if(live && !carry)
            {
                var spine=rig["Spine"];
                var lean=w==Bow?Vector3.zero:right.Lean(spine,main.position,main.up);
                if(w==Twins)lean+=left.Lean(spine,other.position,other.up);
                else if(w==Heavy || w==Spear)
                    lean+=left.Lean(spine,main.position+main.up*HuntGrip.Support(w),main.up);
                if(lean.sqrMagnitude>.000001f)
                    spine.rotation=Quaternion.AngleAxis(Min(21,lean.magnitude*Rad2Deg),lean.normalized)*spine.rotation;
                if(w!=Bow)GripError=right.Hold(main.position,main.up);
                else right.Free(true);
                if(w==Twins)GripError=Max(GripError,left.Hold(other.position,other.up));
                else if(w==Heavy || w==Spear)
                    GripError=Max(GripError,left.Hold(main.position+main.up*HuntGrip.Support(w),main.up));
                else if(w==Bow)GripError=Max(GripError,left.Hold(main.position,main.up));
                else if(w==0)GripError=Max(GripError,left.Hold(stance.SupportHand.Center,root.up));
                else if(own && Mystic && (attack || cut==Cut.Draw || !playing))
                    left.Weave(Max(Max(force,glance),.24f),attack?SmoothStep(0,1,phase)*force:0,time);
                else left.Free(!attack && cut!=Cut.Draw);
            }
            else if(h.rest is Resting.Scope or Resting.Pealing)
            {
                GripError=Max(right.Hold(stance.Primary.Center,pose.Joint("HandR").forward),
                    left.Hold(stance.SupportHand.Center,pose.Joint("HandL").forward));
            }
            else if(h.hands>0 && h.Progress>.087f && h.Progress<.921f &&
                    h.gesture is Chore.Letter or Chore.Bowl or Chore.Hammer or Chore.Lever)
            {
                GripError=Max(right.Hold(stance.Primary.Center,pose.Joint("HandR").forward),
                    left.Hold(stance.SupportHand.Center,pose.Joint("HandL").forward));
            }
            else {right.Free(true);left.Free(true);}
            if(h.rest==Resting.Asleep)
            {
                float weight=SmoothStep(0,1,InverseLerp(.497f,.941f,h.RestPose(time)));
                if(weight>0)
                {
                    left.Recline(weight,h.pos.y-.177f);
                    right.Recline(weight,h.pos.y-.177f);
                }
            }
            if(!far)
            {
                float blink=1-InverseLerp(.012f,.109f,Abs(Repeat(time+style*.32f,4.73f)-2));
                if(h.hp<=0)blink=1;
                if(h.rest==Resting.Asleep)blink=Max(blink,SmoothStep(0,1,InverseLerp(.28f,.69f,h.RestPose(time))));
                kit.Expression("BlinkL",blink);kit.Expression("BlinkR",blink);
                kit.Expression("Focus",cut==Cut.Hurt?0:force*.74f*(1-blink));
                kit.Expression("Smile",h.speed<.15f && !playing?(.17f+.14f*Sin(time))*(1-blink):0);
                kit.Expression("Anger",attack?force*.6f*(1-blink):0);
                kit.Expression("Hurt",cut==Cut.Hurt?force*(1-blink):0);
                kit.Expression("Open",attack?force*.38f:0);
                kit.Expression("Speech",h.notice!=null && h.hands>0?Abs(Sin(time*12))*.61f:0);
            }
            if(live && own && !carry && fx!=null && !far)
                Accents(d,fx,time,force,phase);
        }

        void Examine(float amount,float t)
        {
            var actor=pose.root;
            var blade=props[0];
            void Rest(Transform item,Vector3 grip,Vector3 direction)
            {
                var turn=Quaternion.FromToRotation(item.up,actor.TransformDirection(direction));
                item.SetPositionAndRotation(Vector3.Lerp(item.position,actor.TransformPoint(grip),amount),
                    Quaternion.Slerp(item.rotation,turn*item.rotation,amount));
            }
            if(Knight)
            {
                var grip=new Vector3(-.067f,.875f,.294f);
                float y=(.018f-grip.y)/Length[Heavy];
                Rest(blade,grip,new Vector3(-.68f,y,Sqrt(1-y*y-.68f*.68f)));
            }
            else if(!Mystic)
            {
                Rest(blade,new Vector3(-.258f,1.129f,.271f),new Vector3(.91f,.31f+.12f*Sin(2*PI*t),.26f));
                Rest(props[1],new Vector3(.337f,.773f,.224f),new Vector3(.58f,-.47f,.76f));
            }
            rig["Head"].localRotation*=Quaternion.Euler((Knight?15:Mystic?13:8)*amount,
                amount*(Mystic?18:Knight?-9:Lerp(-22,23,t)),amount*5);
        }

        void Accents(Duel d,TideGlint fx,float time,float force,float phase)
        {
            Color tint=style switch
            {
                MoonRose=>new Color(1,.093f,.23f),Meteor=>new Color(1,.31f,.04f),
                Kael or Strand=>new Color(.95f,.29f,.136f),Lyssia=>new Color(.62f,.34f,1),
                _=>new Color(.15f,.93f,1)
            };
            var at=kit.transform.position+Vector3.up*.04f;
            if(Mystic || d.cut==Cut.Cast || d.cut==Cut.Turn)
            {
                var c=rig["Weapon_L"].position;
                if(Mystic)
                {
                    c+=Vector3.up*(.054f+.037f*force);
                    fx.Glow(c,.11f+.07f*force,tint,.35f);
                    var gold=new Color(1,.788f,.329f);
                    for(int i=0;i<7;i++)
                    {
                        float angle=i*360f/7+time*123;
                        var p=c+Direction(angle)*(.052f+.069f*force)+Vector3.up*.038f*Sin(time*4+i*2);
                        fx.Glow(p,.021f+.013f*force,gold,.84f);
                        fx.Line(p-Vector3.up*.013f,p+Vector3.up*.013f,.005f,gold,.74f);
                    }
                }
                if(force>.01f)
                {
                    float radius=.36f+phase*.61f;
                    fx.Ring(at,time*110,360,radius,.028f,tint,.7f*force);
                    if(Mystic)
                        for(int j=0;j<12;j++)
                            fx.Ring(at,30*j-time*67,18,radius*1.094f,.014f,new Color(1,.721f,.285f),.86f*force,4);
                    for(int k=0;k<6;k++)
                    {
                        float angle=k*60+time*110;
                        var p=at+Direction(angle)*radius;
                        fx.Line(p,at+Direction(angle+120)*radius,.013f,tint,.45f*force);
                        fx.Glow(p,.06f,tint,.84f*force);
                    }
                }
            }
            if(force<.05f && !Mystic)return;
            foreach(var item in props)
            {
                if(!item)continue;
                var end=item.position+item.up*Length[alternate];
                fx.Glow(end,.103f,tint,.5f*force);
                fx.Line(item.position+item.up*.18f,end,.023f,tint,.54f*force);
            }
            if(d.series!=series && phase>.55f && Swing(d.cut))
            {
                series=d.series;
                if(Knight || Mystic)fx.Burst(props[0].position+props[0].up*.72f,tint,7,.73f,Impact.Magic);
            }
        }
    }
}
