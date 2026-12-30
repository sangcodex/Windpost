using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        void Passage(Carving c,float x,float z,float left,float right,float r=1.14f)
        {
            void Piece(float a,float b)
            {
                float mid=(a+b)*.5f;
                c.Ashlar(V(mid,-4,z),b-a,3.735f,.509f);
                Solid(inside,V(mid,-2.131f,z),b-a,3.738f,.538f);
            }
            Piece(left,x-r);Piece(x+r,right);
            float spring=-1.957f;
            c.Arch(V(x,spring,z),r,.243f,.706f);
            c.Block(V(x,-.413f,z),2*r,.332f,.459f,Slate);
            Solid(inside,V(x,-.691f,z),2*r,.874f,.52f);
            for(int s=-1;s<=1;s+=2)
            {
                float j=x+s*(r+.117f);
                c.Block(V(j,-3.027f,z),.257f,2.05f,.702f,Limestone);
                c.Block(V(j,-3.89f,z),.399f,.22f,.816f,Slate);
                c.Block(V(j,spring,z),.384f,.169f,.759f,Slate);
                c.Block(V(j,spring-.122f,z),.347f,.071f,.735f,BrassEdge);
            }
        }

        void Stores(Carving c)
        {
            Passage(c,-7.51f,-2.87f,-11.21f,-5.15f);
            for(int j=0;j<3;j++)
            {
                float z=-1.313f+j*2.135f;
                var press=Fit("Chambers/CooperStand",inside,V(-10.134f,-4,z),90);
                Solid(press,V(0,.903f,0),1.87f,1.806f,1.005f);
                c.Beam(V(-10.904f,-.648f,z),V(-5.531f,-.648f,z),.324f,.313f,Oak);
                c.Block(V(-5.849f,-2.297f,z),.246f,3.405f,.245f,Pine);
                c.Beam(V(-5.841f,-1.943f,z),V(-7.156f,-.606f,z),.214f,.259f,Pine);
                if(j!=1)continue;
                var lantern=Fit("Belfry/SeventhLight",inside,V(-7.482f,-1.725f,z),180);
                c.Tube(lantern.localPosition+V(0,.657f,0),V(-7.482f,-.636f,z),.03f,Iron);
                Lamp(inside,lantern.localPosition+V(0,.292f,0),Warm,5.37f,6.91f);
            }
            for(int j=0;j<6;j++)
            {
                float x=-6.16f,z=-1.38f+j*1.151f;
                Cask(c,V(x,-4,z));
                if(j==2 || j==5)Cask(c,V(x,-2.97f,z));
            }
            Solid(inside,V(-6.16f,-3.137f,1.502f),.804f,1.728f,6.559f);
            Lamp(inside,V(-8.009f,-2.32f,5.278f),Cool,3.52f,5.91f);
            for(int j=0;j<18;j++)
            {
                var p=V(-7.51f,-3.987f,-4.19f+j*.533f);
                c.Block(p,.123f,.02f,.121f,Flag);
                if(j%3==1)c.Ring(p,.131f,.02f,BrassEdge,false,7);
            }
            Fit("OldBerth/BerthTally",inside,V(-9.936f,-4,-3.49f),180);
        }
    }
}
