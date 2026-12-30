using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        readonly struct WatchRig
        {
            internal readonly Transform pinion,drum,grip,glass,pitch,objective,left,right,deck,shaft;
            internal readonly Pose clerk;
            internal WatchRig(Transform parent,bool exterior)
            {
                var reel=Fit("Spire/PealDrive",parent,Drive);
                pinion=Art.Find(reel,"Pinion");
                drum=Art.Find(reel,"Drum");
                grip=Art.Find(reel,"Grip");
                var scope=Fit("Spire/WatchGlass",parent,Spyglass);
                glass=Art.Find(scope,"Yaw");
                pitch=Art.Find(glass,"Pitch");
                left=Art.Find(pitch,"HandleL");
                right=Art.Find(pitch,"HandleR");
                objective=Art.Find(pitch,"Objective");
                var c=new Carving();
                c.Tube(V(0,-.077f,0),Vector3.zero,.351f,Oak,18);
                c.Ring(V(0,-.039f,0),.354f,.035f,BrassEdge,false,18);
                for(int j=-3;j<=3;j++)c.Block(V(.069f*j,0,0),.021f,.012f,.442f,Pine);
                deck=Bake(c,parent,"Helmsman's step");
                c=new Carving();
                c.Tube(Vector3.zero,Vector3.up,.124f,Iron);
                for(int i=0;i<6;i++)c.Tube(V(0,.144f*i,0),V(0,.144f*i+.079f,0),.159f,BrassEdge);
                shaft=Bake(c,parent,"Raised by lens");
                clerk=Resident("BellTender",parent,Tender+V(0,.017f,0),-51,.13f,"Keepers");
                if(!exterior)return;
                Aloft(scope);
                Aloft(reel);
                Aloft(deck);
                Aloft(shaft);
                Aloft(clerk.root);
            }

            internal void Rotate(TowerWatch k,float drive,float rise)
            {
                pinion.localRotation=Quaternion.Euler(0,0,drive);
                drum.localRotation=Quaternion.Euler(0,0,-drive*.5f);
                glass.localRotation=Quaternion.Euler(0,k.azimuth,0);
                pitch.localRotation=Quaternion.Euler(k.Inclination,0,0);
                var foot=StandHeight(k.azimuth,k.Inclination);
                var low=foot.Flat().Up(RoofWalk+.012f);
                deck.localPosition=Vector3.Lerp(low,foot,rise);
                deck.localRotation=Quaternion.Euler(0,k.azimuth,0);
                shaft.localPosition=low;
                shaft.localScale=V(1,Max(.001f,deck.localPosition.y-low.y-.044f),1);
            }

            internal void Tend(float t,float dt,bool stroke,bool near)
            {
                clerk.Person(t,dt,0);
                float count=stroke?1:SmoothStep(0,1,Clamp01(Sin(.522f*t)*3.36f));
                clerk.Turn("ArmL",-55*count-24,11,-13);
                clerk.Turn("ElbowL",-47*count-23);
                clerk.Turn("ArmR",-31+7*Sin(1.72f*t)-36*count,17,6);
                clerk.Turn("ElbowR",-25-24*count);
                clerk.Turn("Head",stroke?-27:near?-1:Sin(t*1.82f)*5-9,near?23:Sin(.597f*t)*41,-6);
                clerk.Turn("Scarf",22+Sin(t*6)*7,7*Cos(7*t));
            }
        }

        WatchRig loft,roof;
        CapsuleCollider operatorSeat,glassSeat;
        int heardPeals=-1;
        float tread;
        static Vector3 Hub=>Drive+V(-.089f,1.067f,.555f);
        internal Vector3 ShaftGrip=>loft.grip.position;
        internal Vector3 Brace=>Origin+Hub;
        internal Vector3 GlassGrip(bool right)=>right?loft.right.position:loft.left.position;
        internal Vector3 FrontLens=>loft.objective.position;
        internal float Driver=>loft.pinion.localEulerAngles.z;
        internal float Winder=>loft.drum.localEulerAngles.z;

        void SetWorkroom(Carving c)
        {
            AssignWatch();
            loft=new WatchRig(inside,false);
            roof=new WatchRig(outside,true);
            Solid(inside,Drive+V(0,.737f,0),1.49f,1.474f,.784f);
            CapsuleCollider Chair(float radius)
            {
                var p=inside.gameObject.AddComponent<CapsuleCollider>();
                p.radius=radius;p.height=1.45f;p.enabled=false;
                return p;
            }
            var stop=Chair(.493f);
            stop.center=Spyglass+V(0,.719f,0);stop.enabled=true;
            stop=Chair(.305f);
            stop.center=Tender+V(0,.711f,0);stop.enabled=true;
            operatorSeat=Chair(.263f);glassSeat=Chair(.285f);
            operatorSeat.center=Footing+V(0,.718f,0);
            c.Tube(Hub-V(0,.32f,0),Hub+V(0,.098f,0),.025f,BrassEdge);
            c.Tube(Hub-V(0,.071f,0),Hub+V(0,.066f,0),.034f,Oak);
            c.Tube(Hub-V(0,.302f,0),Hub-V(0,.302f,.306f),.035f,Iron);
            c.Block(Hub+V(0,.085f,0),.083f,.032f,.085f,GoldFerrule);
            var task=V(1.386f,13.754f,3.86f);
            c.Beam(task,task+V(0,.561f,0),.067f,.067f,Iron);
            MastLamp(c,task);
            task=V(5.264f,13.631f,8.307f);
            c.Block(V(5.563f,12.729f,8.307f),.127f,2.193f,.124f,Oak);
            c.Block(V(5.392f,13.778f,8.307f),.531f,.114f,.146f,Pine);
            MastLamp(c,task);

            for(int j=0;j<2;j++)
            {
                var a=Drive+V(j==0?-.0296f:-.4624f,1.662f,j==0?-.084f:.084f);
                var b=V(a.x,14.064f,a.z);
                var d=V(j==0?.817f:-.817f,b.y,5.576f);
                c.Tube(a,b,.024f,Pine);
                c.Tube(b,d,.024f,Pine);
                c.Ring(b-V(0,.085f,0),.094f,.035f,BrassEdge,true);
                c.Block(b+V(0,.146f,0),.083f,.31f,.097f,Iron);
                c.Tube(d,d+V(0,-.101f,.376f),.032f,Oak);
                c.Ring(d,.094f,.036f,BrassEdge,true);
                var lan=V(-2.011f+j*4,13.571f,7.749f);
                c.Tube(lan+V(0,.127f,0),lan+V(0,.746f,0),.014f,Iron);
                c.Tube(lan-V(0,.147f,0),lan+V(0,.128f,0),.096f,Ember,6);
                for(int s=-1;s<=1;s+=2)
                    c.Tube(lan+V(0,s*.18f,0),lan+V(0,s*.148f,0),.132f,BrassEdge,6);
            }
            var rose=Spyglass+V(0,.016f,0);
            c.Ring(rose,.599f,.025f,BrassEdge,false,40);
            for(int n=-9;n<=9;n++)
            {
                var axis=Vector2.down.Turn(n*9).Up(0);
                c.Tube(rose+axis*.624f,rose+axis*(n%3==0?.764f:.671f),.012f,n%3==0?Gilt:BrassEdge,5);
            }
        }

        static readonly Color32 GoldFerrule=Carving.Color(0xfbcf65,Carving.Brass);

        static void MastLamp(Carving c,Vector3 p)
        {
            c.Tube(p-V(0,.148f,0),p+V(0,.145f,0),.089f,Ember,6);
            for(int s=-1;s<=1;s+=2)
            {
                c.Tube(p+V(0,.119f*s,0),p+V(0,.156f*s,0),.129f,BrassEdge,8);
                c.Tube(p+V(.084f*s,-.14f,0),p+V(.084f*s,.14f,0),.009f,Oak,5);
            }
        }

        void ShowWatch(float t,float dt,bool within)
        {
            var k=g.State.keep.watch;
            float age=DriveAge;
            float angle=720*SmoothStep(0,1,InverseLerp(WindUp,WindDown,age));
            bool usingLens=false,pealing=false;
            foreach(var h in g.State.players)
                if(h.active)
                {
                    usingLens|=h.rest==Resting.Scope;
                    pealing|=h.rest==Resting.Pealing;
                }
            var eye=g.State.players[g.Local];
            float distance=Vector3.Distance(eye.pos,Origin+Tender);
            bool near=distance<2.42f;
            tread=MoveTowards(tread,usingLens?1:0,dt*6);
            loft.Rotate(k,angle,usingLens?1:tread);
            roof.Rotate(k,angle,usingLens?1:tread);
            operatorSeat.enabled=pealing;
            glassSeat.enabled=usingLens;
            glassSeat.center=loft.deck.localPosition+V(0,.716f,0);
            if(distance<16)loft.Tend(t,dt,pealing,near);
            if(!within && (eye.pos-outside.position).sqrMagnitude<784)roof.Tend(t,dt,pealing,false);
            if(heardPeals!=k.peals)
            {
                if(heardPeals>=0 && k.peals>0 && t>=k.stroke && t-k.stroke<.617f)
                {
                    float strength=within?Lerp(.89f,.465f,Clamp01(distance/18)):
                        Clamp01(1-(eye.pos.Flat()-new Vector2(0,1)).magnitude/74)*.745f;
                    if(strength>.038f)g.Sound("bell",.693f,strength);
                }
                heardPeals=k.peals;
            }
        }

        internal Vector3 ReleaseRig(int seat)
        {
            var h=g.State.players[seat];
            bool winding=h.rest==Resting.Pealing;
            (winding?operatorSeat:glassSeat).enabled=false;
            var other=g.State.players[1-seat];
            var goal=h.stand;
            if(other.active && (other.pos-goal).sqrMagnitude<.351f)
            {
                var center=winding?Footing:Spyglass+V(0,.012f,-1.17f);
                for(int j=0;j<5;j++)
                {
                    var at=Origin+center+V((j-2)*.401f,0,winding?.08f:-.26f);
                    if((other.pos-at).sqrMagnitude<.408f)continue;
                    if(Physics.CheckCapsule(at+V(0,.26f,0),at+V(0,1.287f,0),.236f,
                        ~((1<<4)|(1<<8)),QueryTriggerInteraction.Ignore))continue;
                    goal=at;
                    break;
                }
            }
            return goal;
        }

        internal void ShowDistantHunter()
        {
            int i=1-g.Local;
            var peer=g.State.players[i];
            if(!peer.active || g.State.players[g.Local].pos.y>100 || g.Eye.transform.position.y>100 || peer.pos.y<430.735f)return;
            var delta=outside.position-Origin;
            g.Bodies[i].root.position+=delta;
            g.Combat.Stance(i).Equipment.position+=delta;
        }
    }
}
