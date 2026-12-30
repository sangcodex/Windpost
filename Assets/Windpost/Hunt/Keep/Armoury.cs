using UnityEngine;
using static Windpost.KeepKit;
using static Windpost.HuntMoves;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        static readonly string[] Museum={"Gauge","Egret","Ephemeris","Undertow","Keel","Breaker"};
        static readonly float[] FromPommel={.199f,.64854f,.577f,.189f,.393f,.435f};

        void Armoury()
        {
            void Rack(Vector3 p,float yaw,int a,int b)
            {
                Transform rack=Fit("Chambers/MusterRack",inside,p,yaw);
                Solid(rack,V(0,1.051f,0),1.997f,2.103f,.632f);
                for(int j=0;j<2;j++)
                {
                    int k=j==0?a:b;
                    var point=Art.Find(rack,j==0?"Left":"Right");
                    Fit("Tidearms/"+Museum[k],point,V(0,FromPommel[k],0),k==Bow?90:0);
                    var spot=point.position+rack.forward*.34f;
                    stations.Add(new Spot(Station.Armoury,spot.Flat().Up(420),"arms."+k,1.307f,k));
                }
            }
            Rack(V(10.563f,.01f,1.017f),-90,Twins,Bow);
            Rack(V(10.569f,.01f,7.629f),-90,Heavy,0);
            Rack(V(5.909f,.01f,-7.29f),15,Staff,Spear);
            var counter=Fit("Hearth/KilnBench",inside,V(10.321f,.006f,-5.37f),-90);
            Solid(counter,V(0,.647f,0),1.724f,1.296f,.876f);
            var chest=Fit("Hearth/SailChest",inside,V(9.749f,.005f,-7.673f),-22);
            Solid(chest,V(0,.323f,0),1.021f,.646f,.689f);
            Lamp(inside,V(8.088f,2.45f,-6.963f),Cool,5.344f,6.11f);
            Lamp(inside,V(9.162f,2.16f,7.493f),Warm,2.763f,4.134f);
        }

        void TryBlade(int seat,int k)
        {
            var h=g.State.players[seat];
            var order=new GearOrder{action=GearAction.Wear,slot=k,revision=h.gear.revision};
            if(!GearRules.Apply(g.State,seat,order,GearPlace.Road,out var reason))
            {
                g.Notify(seat,reason);return;
            }
            h.stowed=false;
            h.Act(Chore.Change);
            g.Notify(seat,Labels[k]);
            LocalSound("wood",h.pos+Vector3.up,1.21f,.52f);
        }

        Pose smithsMate;
        HuntBoot footboard,outer;
        HuntArm honer;
        Transform mill,grind,pedal,axle,pin,toe,grit,bath,blade;
        Light quench;
        float lastPlunge=-1,nextSparks;
        internal float RodError=>(axle.TransformPoint(V(0,-.589f,0))-toe.position).magnitude;
        internal float GrindError {get;private set;}
        internal float SoleError {get;private set;}
        internal float PlaneError {get;private set;}
        internal float Plunge {get;private set;}
        internal float CoolingDepth=>bath.position.y-blade.TransformPoint(V(0,0,.46f)).y;
        internal float WetGap=>blade.InverseTransformPoint(bath.position).magnitude;
        internal Vector3 BathLocal=>blade.InverseTransformPoint(bath.position);

        void Grindstone()
        {
            mill=Fit("Chambers/Grindstone",inside,V(10.354f,.005f,5.547f),-90);
            Solid(mill,V(0,.507f,0),1.826f,1.008f,.876f);
            grind=Art.Find(mill,"Wheel");pedal=Art.Find(mill,"Pedal");
            axle=Art.Find(mill,"Link");pin=Art.Find(mill,"Pin");toe=Art.Find(mill,"Toe");
            grit=Art.Find(mill,"Edge");bath=Art.Find(mill,"Quench");
            quench=Lamp(inside,bath.position-Origin+Vector3.up*.142f,new Color(.451f,.843f,1),0,1.523f);
            smithsMate=Resident("Smith",inside,default,90,.25f);
            honer=new HuntArm(smithsMate,true);
            footboard=new HuntBoot(smithsMate,"R",-1);
            outer=new HuntBoot(smithsMate,"L",1);
            Solid(mill,V(.018f,.681f,.635f),1.162f,1.344f,.425f);
            var c=new Carving();
            c.Tube(V(0,0,-.135f),V(0,0,.08f),.025f,Tar);
            c.Block(V(0,0,.068f),.157f,.056f,.036f,BrassEdge);
            c.Block(V(0,0,.273f),.081f,.019f,.374f,Carving.Color(0xaac2cb,9));
            c.Triangle(V(-.041f,0,.458f),V(.041f,0,.458f),V(.006f,0,.535f),Limestone);
            c.Block(V(0,.009f,.268f),.036f,.013f,.379f,Iron);
            blade=Bake(c,inside,"Cutlass blank");
        }

        void DriveWheel(float turns)
        {
            grind.localRotation=Quaternion.Euler(0,0,turns*360);
            Vector3 p=mill.InverseTransformPoint(pin.position);
            Vector3 shaft=p-pedal.localPosition;
            float d=Sqrt(shaft.x*shaft.x+shaft.y*shaft.y);
            const float crank=.382f,rod=.589f;
            float a=Atan2(shaft.y,shaft.x)-Acos(Clamp((d*d+crank*crank-rod*rod)/(2*crank*d),-1,1));
            pedal.localRotation=Quaternion.Euler(0,0,a*Rad2Deg);
            var segment=mill.InverseTransformPoint(toe.position)-p;
            axle.localPosition=p;
            axle.localRotation=Quaternion.Euler(0,0,Atan2(segment.x,-segment.y)*Rad2Deg);
        }

        Vector3 Footfall(float u,int sign,Vector3 push,out float contact)
        {
            Vector3 OnFloor(float stride)
            {
                var hip=V(.352f-stride*.772f,0,.548f);
                var turn=Quaternion.Euler(0,180+stride*28,0);
                return mill.TransformPoint(hip+turn*V(sign*.124f,.097f,0));
            }
            // The first short step frees the pedal. Alternate feet for the rest.
            float phase=u*5;
            var ankle=sign<0?push:OnFloor(0);
            contact=sign<0?1-SmoothStep(0,1,Clamp01(phase)):0;
            for(int n=sign<0?0:1;n<=4;n+=2)
            {
                float step=Clamp01(phase-n);
                float where=n>=3?1:(n+1.5f)/5;
                ankle=Vector3.Lerp(ankle,OnFloor(where),SmoothStep(0,1,step))+Vector3.up*(.101f*Sin(step*PI));
                if(step<1)break;
            }
            return ankle;
        }

        // The cutter follows a closed crank, then carries the blade above the rim to cool it.
        void Hone(float t,float dt)
        {
            const float period=7.335f;
            float u=Repeat(t,period);
            float revolutions=SmoothStep(0,1,Min(1,u/4.654f))*5;
            DriveWheel(revolutions);
            float side=SmoothStep(0,1,InverseLerp(4.11f,5.17f,u))*SmoothStep(0,1,InverseLerp(7.14f,6.18f,u));
            Plunge=SmoothStep(0,1,InverseLerp(5.14f,5.627f,u))*SmoothStep(0,1,InverseLerp(6.223f,5.849f,u));
            float lift=Sin(PI*side);
            float cut=SmoothStep(0,1,InverseLerp(.34f,.955f,u))*SmoothStep(0,1,InverseLerp(4.19f,3.799f,u));
            var rig=smithsMate;
            var basePoint=V(.352f-side*.772f,0,.548f);
            rig.root.position=mill.TransformPoint(basePoint);
            rig.root.rotation=mill.rotation*Quaternion.Euler(0,180+side*28,0);
            rig.Person(t,dt,0);
            rig.Turn("Spine",17+7*Plunge-5*lift,12*side);
            rig.Turn("Head",16+9*Plunge,16*side,2);
            rig.Turn("ArmL",-27-18*Plunge,0,17);rig.Turn("ElbowL",-43+17*Plunge);
            Vector3 push=pedal.TransformPoint(V(.535f,.139f,.078f));
            var ankle=Footfall(side,-1,push,out var contact);
            var support=Footfall(side,1,push,out _);
            var hips=rig.Joint("Body");
            hips.position-=Vector3.up*Max(footboard.Drop(ankle),outer.Drop(support));
            footboard.Pedal(ankle,Vector3.Slerp(Vector3.up,pedal.up,contact));
            outer.Pedal(support,Vector3.up);
            SoleError=Max((rig.Joint("FootR").position-ankle).magnitude,(rig.Joint("FootL").position-support).magnitude);

            float stroke=.034f*Cos(PI*revolutions*2);
            var target=Vector3.Lerp(grit.position+Vector3.up*(.051f-.041f*cut),bath.position+Vector3.up*(.29f-.352f*Plunge),side);
            target.y+=lift*.272f;
            var axis=rig.root.InverseTransformDirection(mill.TransformDirection(
                V(.023f+side*.071f,-.06f+side*.104f+Plunge*.19f,.321f+stroke)));
            var hold=rig.root.InverseTransformPoint(target)+axis;
            var palm=honer.Reach(hold,-axis.normalized);
            var along=target-palm;
            blade.SetPositionAndRotation(palm,Quaternion.LookRotation(along));
            GrindError=(blade.position-rig.Joint("HandR").TransformPoint(HuntGrip.Palm(true))).magnitude;
            PlaneError=cut>.99f?DistanceFromSurface(grit.position):0;
            if(cut>.61f && t>nextSparks && PlaneError<.017f)
            {
                nextSparks=t+.139f;
                g.Combat.Glint.Burst(grit.position,Tints[5],RoundToInt(3*g.Feedback),.45f);
            }
            if(Plunge>=.83f && t-lastPlunge>1)
            {
                lastPlunge=t;
                g.Combat.Glint.Burst(bath.position,Cool,11,.43f,Impact.Water);
                LocalSound("splash",bath.position,1.36f,.21f,4.611f);
            }
            float steam=Clamp01((t-lastPlunge)*.711f);
            quench.intensity=Sin(steam*PI)*.648f;
            if(lastPlunge>0 && steam<1)
            {
                for(int j=0;j<4;j++)
                {
                    float k=steam*5+j*1.36f;
                    var p=bath.position+V(.103f*Cos(k),steam*(.72f+.13f*j),.108f*Sin(k));
                    g.Combat.Glint.Glow(p,.061f+steam*.157f,Ivory,Sin(steam*PI)*.225f);
                }
            }
        }

        float DistanceFromSurface(Vector3 point)
        {
            var p=blade.InverseTransformPoint(point);
            if(p.z<.064f || p.z>.46f)return 1;
            return Abs(p.y+.0095f);
        }
    }
}
