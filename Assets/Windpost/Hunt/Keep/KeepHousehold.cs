using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Pose meng;
        static readonly Vector3 Kitchen=V(-8.15f,0,-4.36f);
        const float RoomScale=.826f;

        void Furnish(string model,Vector3 p)
        {
            var room=Art.Model(model,inside);
            room.localPosition=p;
            room.localScale=Vector3.one*RoomScale;
            void Stop(float x,float z,float w,float d,float h)=>
                Solid(inside,p+V(x,h*.5f,z)*RoomScale,w*RoomScale,h*RoomScale,d*RoomScale);
            Stop(-2.45f,-3.12f,2.15f,.85f,2.59f);
            Stop(2.45f,-3.12f,2.15f,.85f,2.59f);
            Stop(2.62f,-.25f,1.05f,2.58f,1.12f);
            Stop(-3.13f,-.21f,1.16f,2.26f,1.02f);
            Stop(-3.15f,1.55f,.73f,.73f,.86f);
            Lamp(inside,p+V(0,2.38f,.2f),Warm,5.86f,6.78f);
        }

        static void Cask(Carving c,Vector3 p)
        {
            c.Tube(p,p+V(0,1.03f,0),.372f,Pine,12);
            c.Tube(p+V(0,.19f,0),p+V(0,.83f,0),.394f,Oak,12);
            for(int i=0;i<4;i++)c.Ring(p+V(0,.07f+i*.29f,0),i==0||i==3?.374f:.395f,.025f,Iron,false,12);
            c.Tube(p+V(.2f,1.02f,0),p+V(.2f,1.07f,0),.066f,Oak);
        }

        void Rooms()
        {
            Furnish("Rooms/Bakery",Kitchen);
            Furnish("Rooms/Study",V(-8.16f,4,.24f));
            var c=new Carving();
            c.Block(V(8.21f,4.01f,.22f),2.03f,.018f,5.31f,Flag);
            for(int s=-1;s<=1;s+=2)c.Block(V(8.21f+s*.937f,4.025f,.22f),.047f,.012f,5.26f,Gilt);
            NightRoom();
            KitchenRooms(c);
            // Two different patterns on the floor mark the mess and the forge routes.
            for(int i=0;i<10;i++)
            {
                c.Block(V(-1.44f-i*.79f,.016f,5.55f),.26f,.019f,.26f,Flag);
                c.Block(V(1.44f+i*.79f,.016f,5.55f),.31f,.019f,.092f,BrassEdge);
            }
            meng=Resident("MengYan",inside,V(-6.11f,.006f,6.953f),155,.898f);
            Solid(inside,V(-6.11f,.69f,6.953f),.487f,1.38f,.486f);
            c.Banner(V(-6.21f,3.51f,8.55f),.93f,-1);
            Lamp(inside,V(-7.6f,2.69f,4.09f),Warm,5.56f,7);
            FitOut(c);
            Bake(c,inside,"Kitchen • the seventh setting");
            Refectory();
            Lift();
            Forge();
        }

        void FitOut(Carving c)
        {
            for(int s=-1;s<=1;s+=2)
            {
                foreach(float z in new[]{-6.65f,-3.36f,0,3.71f,7.32f})
                {
                    c.Beam(V(s*5.22f,3.52f,z),V(s*11.13f,3.52f,z),.25f,.31f,Oak);
                    c.Beam(V(s*9.98f,3.51f,z),V(s*11.07f,2.52f,z),.18f,.21f,Pine);
                    var brace=Art.Node("Rafter",inside);
                    brace.localPosition=V(10.525f*s,3.015f,z);
                    brace.localRotation=Quaternion.Euler(0,0,-42.24f*s);
                    Solid(brace,default,1.5f,.22f,.216f);
                    c.Block(V(s*10.98f,1.84f,z),.21f,3.62f,.21f,Oak);
                    c.Block(V(s*10.98f,2.55f,z),.25f,.084f,.25f,BrassEdge);
                }
                c.Block(V(10.99f*s,1.07f,0),.16f,.144f,16.93f,Oak);
                c.Block(V(10.99f*s,5.25f,0),.16f,.14f,16.93f,Oak);
                for(int i=0;i<3;i++)
                {
                    var p=V(s*8.23f,2.75f,-6.65f+i*3.33f);
                    c.Tube(p,p+V(0,.86f,0),.033f,Iron);
                    c.Tube(p-V(0,.26f,0),p+V(0,.16f,0),.184f,Ember);
                    c.Tube(p+V(0,.14f,0),p+V(0,.22f,0),.31f,BrassEdge);
                    c.Ring(p-V(0,.26f,0),.19f,.044f,Oak,false,10);
                    for(int j=0;j<5;j++)
                    {
                        var edge=p+V(Cos(j*PI*.4f)*.19f,0,Sin(j*PI*.4f)*.19f);
                        c.Tube(edge-V(0,.26f,0),edge+V(0,.16f,0),.022f,Oak,5);
                    }
                }
            }
            for(int i=0;i<2;i++)
            {
                var p=V(-5.49f,2.81f,2.1f-i*4.13f);
                c.Tube(p-V(0,0,1.54f),p+V(0,0,1.54f),.041f,Pine);
                for(int j=0;j<5;j++)
                {
                    Vector3 q=p+V(0,-.65f-.091f*Sin(j*3.4f),.57f*(j-2));
                    c.Tube(q,V(q.x,p.y+.067f,q.z),.034f,Iron,7);
                    c.Tube(q-V(.046f,0,0),q+V(.043f,0,0),j%2==0?.22f:.152f,
                        j%2==0?Carving.Color(0xbf6b32,9):Iron,12);
                    c.Tube(q-V(.06f,0,0),q-V(.047f,0,0),.117f,BrassEdge,12);
                }
            }
            var herbs=Carving.Color(0x789245,15);
            for(int i=0;i<4;i++)
            {
                var p=V(-10.85f,2.73f,-2.21f+i*1.42f);
                c.Block(p,.45f,.088f,1.48f,Pine);
                for(int j=0;j<6;j++)
                {
                    Vector3 q=p+V(.19f,-.31f,i%2==0?.2f:-.2f);
                    c.Tube(q,q+V(.126f*Cos(j),-.31f-.098f*Sin(j),.19f*Sin(j)),.059f,herbs,6);
                    c.Tube(q,p+V(.19f,0,q.z-p.z),.017f,Oak,5);
                }
                for(int j=0;j<3;j++)
                {
                    var q=p+V(0,.048f,j*.36f-.36f);
                    c.Tube(q,q+V(0,.26f,0),.117f,j==1?Ivory:Flag,10);
                    c.Tube(q+V(0,.26f,0),q+V(0,.29f,0),.122f,BrassEdge,10);
                }
            }
        }

        void Refectory()
        {
            var c=new Carving();
            c.Block(V(8.09f,.81f,-2.38f),1.46f,.17f,4.94f,Oak);
            for(int i=-3;i<=3;i++)c.Block(V(8.09f+i*.207f,.919f,-2.38f),.197f,.054f,4.96f,Pine);
            c.Block(V(8.09f,.962f,-2.38f),.36f,.02f,4.84f,Flag);
            Tableware();
            for(int j=-1;j<=1;j++)
            {
                float z=-2.38f+j*1.61f;
                c.Block(V(8.09f,.391f,z),.24f,.78f,.19f,Oak);
                c.Block(V(8.09f,.074f,z),1.27f,.15f,.25f,Tar);
                for(int s=-1;s<=1;s+=2)DiningChair(s,z);
            }
            Solid(inside,V(8.09f,.488f,-2.38f),1.46f,.976f,4.98f);
            c.Banner(V(8.09f,3.6f,-8.59f),1.06f);
            Lamp(inside,V(8.09f,2.11f,-2.38f),Warm,4.12f,7.23f);
            Bake(c,inside,"Long board • six places kept");
        }

    }
}
