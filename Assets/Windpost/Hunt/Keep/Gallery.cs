using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Transform highBarrier,reliefHigh;
        const float RailX=8.366f;

        void HighRoute(Carving c)
        {
            const float x=9.508f;
            Steps(c,V(x,-4,3.82f),V(x,Landing,8.315f),2.171f,11);
            Slab(c,9.734f,Landing,14.378f,2.704f,12.126f,Oak);
            Rail(c,V(RailX,-4,3.841f),V(RailX,Landing,8.315f));
            Solid(inside,V(RailX,-2.461f,6.016f),.16f,3.089f,4.598f);
            for(int i=0;i<23;i++)
            {
                var p=V(9.726f,Landing+.012f,8.568f+.511f*i);
                c.Block(p,2.598f,.04f,.496f,i%3==0?Tar:Oak);
                c.Block(p-V(1.228f,-.028f,0),.051f,.025f,.442f,Gilt);
            }
            void SafeRail(float a,float b)
            {
                var start=V(RailX,Landing,a);
                var end=V(RailX,Landing,b);
                Rail(c,start,end);
                c.Beam(start+Vector3.up*1.441f,end+Vector3.up*1.441f,.053f,.056f,BrassEdge);
                Solid(inside,(start+end)*.5f+Vector3.up*.72f,.112f,1.434f,b-a);
                for(int j=0;j<6;j++)
                {
                    var p=Vector3.Lerp(start,end,j/5f);
                    c.Tube(p+Vector3.up*.815f,p+Vector3.up*1.484f,.035f,Iron);
                }
            }
            SafeRail(9.235f,Spur-1.012f);
            SafeRail(Spur+1.012f,20.369f);
            Steps(c,V(8.404f,Landing,Spur),V(3.798f,Street,Spur),2.053f,14);
            for(int s=-1;s<=1;s+=2)
            {
                var a=V(8.408f,Landing,Spur+s*1.011f);
                var b=V(3.785f,Street,Spur+s*1.011f);
                Rail(c,a,b);
                c.Beam(a+Vector3.up*1.366f,b+Vector3.up*1.366f,.057f,.066f,BrassEdge);
                var node=Art.Node("Sloping guard",inside);
                node.localPosition=(a+b)*.5f;
                node.localRotation=Quaternion.LookRotation(b-a);
                Solid(node,V(0,.525f,-.22f),.12f,1.765f,5.255f);
                c.Block(a+V(0,.902f,0),.242f,1.858f,.227f,Slate);
                c.Block(a+V(0,1.839f,0),.288f,.076f,.292f,BrassEdge);
            }
            var guard=new Carving();
            for(int i=-4;i<=4;i++)
            {
                guard.Block(V(0,.728f,.217f*i),.051f,1.29f,.044f,Iron);
                guard.Tube(V(0,1.33f,.217f*i),V(0,1.423f,.217f*i),.047f,BrassEdge);
            }
            for(int i=0;i<3;i++)guard.Block(V(0,.113f+i*.575f,0),.112f,.078f,1.992f,i==1?BrassEdge:Oak);
            highBarrier=Bake(guard,inside,"Wash gate");
            highBarrier.localPosition=V(8.445f,Landing,Spur);
            Solid(highBarrier,V(0,.715f,0),.158f,1.432f,1.972f);
            var repeater=Fit("Joinery/LockTrain",inside,V(10.571f,Landing+.321f,15.43f),-90);
            Solid(repeater,V(0,.782f,0),1.752f,1.638f,.698f);
            reliefHigh=Art.Find(repeater,"Gear");
            upperPinion=Art.Find(repeater,"Pinion");upperPulley=Art.Find(repeater,"Pulley");
            stations.Add(new Spot(Station.Pump,Origin+V(10.044f,Landing,15.462f),"pump",1.649f));
            var lamp=Fit("Belfry/SeventhLight",inside,V(8.393f,Landing+1.481f,18.476f),-62);
            headlamp=Art.Find(lamp,"Flame");
            Lamp(inside,V(9.604f,Landing+2.263f,14.649f),Warm,5.836f,6.861f);
            Lamp(inside,V(9.216f,-.843f,8.247f),Cool,3.147f,5.646f);
            var pylon=V(8.386f,-4.503f,18.447f);
            c.Block(pylon+V(0,1.967f,0),.269f,3.983f,.332f,Oak);
            foreach(int i in new[]{0,1,2,3,4,5,6,7,8})
                c.Block(pylon+V(-.147f,.214f+i*.213f,0),.038f,.052f,i%2==0?.394f:.17f,Gilt);
        }

        Transform upperPinion,upperPulley;
        void UpperDrive(float f)
        {
            highBarrier.localPosition=V(8.445f,Landing,Spur+f*2.192f);
            reliefHigh.localRotation=Quaternion.Euler(0,0,351*f);
            upperPinion.localRotation=upperPulley.localRotation=Quaternion.Euler(0,0,-702*f);
        }
    }
}
