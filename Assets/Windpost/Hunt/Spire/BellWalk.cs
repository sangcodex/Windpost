using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        const int Tops=11,Guard=12;
        const float RoofWalk=11.7f;
        Transform rail,upperBell,upperClapper,outerBell;

        static void Aloft(Transform item)
        {
            foreach(var r in item.GetComponentsInChildren<Renderer>(true))r.gameObject.layer=Tops;
        }

        // The two sides share a mesh and materials. Only the high room owns
        // the mesh and the walkable surfaces. Its painted horizon is the real quay.
        void HighTower(Carving lenses)
        {
            rail=Art.Node("Bell walk • edge",inside);
            rail.gameObject.layer=Guard;
            var c=new Carving();
            LanternTower(c);
            Footbridge(c);
            BelfryDeck(c);
            SetWorkroom(c);
            var inner=Bake(c,inside,"Bell walk • watch and roost");
            var copy=Art.Node("Bell walk • outside",outside);
            copy.gameObject.AddComponent<MeshFilter>().sharedMesh=inner.GetComponent<MeshFilter>().sharedMesh;
            var r=copy.gameObject.AddComponent<MeshRenderer>();
            r.sharedMaterial=inner.GetComponent<MeshRenderer>().sharedMaterial;
            r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.TwoSided;
            r.gameObject.layer=Tops;
            Aloft(outerBell);
            Aloft(wind);
            var head=Fit("Belfry/CrownBell",inside,V(0,14.26f,6));
            upperBell=Art.Find(head,"Yoke");
            upperClapper=Art.Find(upperBell,"Clapper");
            Lamp(inside,V(-.54f,13.28f,7.16f),Warm,3.06f,4.66f);
            Lamp(inside,V(-7.752f,12.741f,6.897f),Warm,2.94f,4.14f);
            Lamp(inside,V(1.246f,13.322f,4.11f),Warm,4.14f,3.41f);
            Lamp(inside,V(4.87f,13.522f,7.86f),Warm,4.45f,3.62f);
            Horizon(lenses);
        }

        static void Horizon(Carving c)
        {
            const float floor=8.787f;
            void Base(float x1,float x2,float z1,float z2,float y=floor)=>
                c.Quad(V(x1,y,z1),V(x1,y,z2),V(x2,y,z2),V(x2,y,z1),Air);
            Base(-24,-10.84f,-22,22);
            Base(-7.16f,24,-22,22);
            Base(-10.84f,-7.16f,-22,3.61f);
            Base(-10.84f,-7.16f,7.29f,22);
            Base(-24,24,-22,22,26);
            for(int s=-1;s<=1;s+=2)
            {
                c.Quad(V(-24,floor,s*22),V(-24,26,s*22),V(24,26,s*22),V(24,floor,s*22),Air);
                c.Quad(V(s*24,floor,-22),V(s*24,26,-22),V(s*24,26,22),V(s*24,floor,22),Air);
            }
        }

        void LanternTower(Carving c)
        {
            const float floor=8.479f,insideR=1.854f,r=2.076f,top=14.486f;
            Vector3 O(float x,float y,float z)=>V(x-9,y,z+5.45f);
            for(int j=0;j<4;j++)
            {
                bool xAxis=j%2==1;
                int sign=j>1?-1:1;
                Vector3 P(float d,float y,float offset=0)=>xAxis?O((r+offset)*sign,y,d):O(d,y,(r+offset)*sign);
                void Wall(float a,float b,float low,float high)
                {
                    float w=b-a,h=high-low;
                    c.Ashlar(P((a+b)*.5f,low),w,h,.441f,xAxis);
                }
                void Ledge(float mid,float y,float span,float deep,float height,Color32 tint)=>
                    c.Block(P(mid,y),xAxis?deep:span,height,xAxis?span:deep,tint);
                void Stop(float a,float b,float bottom,float limit)
                {
                    Solid(inside,P((a+b)*.5f,(bottom+limit)*.5f),xAxis?.441f:b-a,limit-bottom,xAxis?b-a:.441f);
                }
                float half=xAxis?insideR:2.30f;
                if(j==1)
                {
                    Wall(-half,.418f,floor,top);
                    Wall(.418f,half,floor,RoofWalk-.16f);
                    Wall(.418f,half,14.019f,top);
                    Stop(-half,.418f,floor,top);
                    Stop(.418f,half,floor,RoofWalk-.16f);
                    Ledge(1.132f,13.99f,1.67f,.643f,.188f,Oak);
                }
                else
                {
                    float sill=j==0?12.279f:j==2?10.308f:10.68f;
                    float head=Min(13.779f,sill+1.847f);
                    const float w=.508f;
                    Wall(-half,-w,floor,top);
                    Wall(w,half,floor,top);
                    Wall(-w,w,floor,sill);
                    Wall(-w,w,head,top);
                    Stop(-half,half,floor,top);
                    Ledge(0,sill,1.212f,.708f,.124f,Limestone);
                    Ledge(0,head+.009f,1.342f,.53f,.16f,Oak);
                    Ledge(0,head-.042f,1.365f,.568f,.041f,BrassEdge);
                    for(int s=-1;s<=1;s+=2)
                    {
                        c.Tube(P(.453f*s,sill),P(.453f*s,head),.045f,BrassEdge);
                        c.Beam(P(.467f*s,head-.268f),P(.154f*s,head),.106f,.1f,Oak);
                    }
                }
                Ledge(0,top-.038f,4.756f,.68f,.194f,Limestone);
                c.Triangle(P(-2.622f,top+.17f,.546f),P(2.622f,top+.17f,.546f),O(0,17.168f,0),Sea);
                c.Beam(O(0,17.168f,0),P((j==1 || j==2?1:-1)*2.622f,top+.17f,.546f),.105f,.104f,BrassEdge);
                for(int row=1;row<6;row++)
                {
                    float d=row/6f;
                    c.Beam(Vector3.Lerp(P(-2.62f,top+.17f,.552f),O(0,17.168f,0),d),
                        Vector3.Lerp(P(2.62f,top+.17f,.552f),O(0,17.168f,0),d),.052f,.079f,Sea);
                }
            }
            c.Block(O(0,top+.11f,0),5.24f,.19f,5.24f,Oak);
            Solid(inside,O(0,top+.103f,0),4.532f,.19f,4.533f);
            c.Tube(O(0,17.06f,0),O(0,18.147f,0),.068f,BrassEdge);
            c.Ring(O(0,17.744f,0),.26f,.052f,BrassEdge,true);
            c.Banner(O(.003f,11.94f,2.391f),.857f);
        }

        void Rail(Carving c,Vector3 a,Vector3 b,float height=.868f)
        {
            var span=b-a;
            var len=span.magnitude;
            var u=Vector3.up;
            var right=Vector3.Cross(span,u).normalized;
            int count=CeilToInt(len/1.036f);
            c.Beam(a+u*.196f,b+u*.196f,.08f,.116f,Oak);
            c.Beam(a+u*height,b+u*height,.142f,.111f,Pine);
            c.Tube(a+u*(height+.063f),b+u*(height+.063f),.019f,BrassEdge);
            var mid=u*(height*.54f);
            for(int k=0;k<=count;k++)
            {
                Vector3 root=Vector3.Lerp(a,b,(float)k/count);
                c.Block(root+u*(height*.5f),.122f,height+.168f,.122f,Oak);
                c.Block(root+u*(height+.065f),.163f,.073f,.163f,BrassEdge);
                if(k==count)continue;
                var next=root+span/count;
                c.Tube(root+mid,next+mid,.022f,Iron);
                for(int s=-1;s<=1;s+=2)
                    c.Beam(root+u*(s>0?.221f:height-.069f)+right*(.025f*s),next+u*(s>0?height-.069f:.221f)+right*(.025f*s),
                        .05f,.054f,s>0?Pine:Oak);
            }
            Solid(rail,(a+b)*.5f+u*1.19f,Abs(span.x)+.107f,2.463f,Abs(span.z)+.107f);
        }

        void Footbridge(Carving c)
        {
            const float a=-9,b=-2.68f,z1=5.962f,z2=7.238f;
            Slab(c,(a+b)/2,RoofWalk,(z1+z2)/2,b-a,z2-z1,Tar);
            for(int j=0;j<21;j++)
            {
                float x=Lerp(a,b,(j+.5f)/21);
                c.Block(V(x,RoofWalk,6.6f),.291f,.026f,1.298f,j%4==0?Oak:Pine);
                for(int s=-1;s<=1;s+=2)c.Block(V(x,RoofWalk+.016f,6.6f+s*.545f),.043f,.014f,.045f,Iron);
            }
            foreach(float z in new[]{z1,z2})
            {
                Rail(c,V(a,RoofWalk,z),V(b,RoofWalk,z));
                c.Beam(V(-7.109f,10.317f,z),V(-4.832f,11.487f,z),.186f,.223f,Oak);
                c.Beam(V(-2.081f,10.298f,z),V(-4.778f,11.477f,z),.186f,.223f,Oak);
                c.Beam(V(a,11.379f,z),V(b,11.379f,z),.172f,.28f,Oak);
            }
            for(int j=0;j<6;j++)
                c.Block(V(-8.872f+j*.261f,11.723f,6.6f),.167f,.018f,.043f,BrassEdge);
        }

        void BelfryDeck(Carving c)
        {
            const float a=-2.68f,b=5.786f,z1=3.09f,z2=8.731f;
            Vector3 Deck(float x,float z)=>V(x,RoofWalk,z);
            Slab(c,(a+b)*.5f,RoofWalk,(z1+z2)*.5f,b-a,z2-z1,Slate);
            for(int j=0;j<18;j++)
            {
                float z=Lerp(z1,z2,(j+.5f)/18);
                c.Block(V(1.554f,RoofWalk,z),8.46f,.024f,.304f,j%3==1?Oak:Tar);
                c.Block(V(5.416f,RoofWalk-.431f,z),.763f,.796f,.304f,Oak);
            }
            for(int s=-1;s<=1;s+=2)
            {
                float z=5.91f+2.285f*s;
                c.Beam(V(5.398f,11.37f,z),V(1.79f,9.613f,z),.258f,.251f,Oak);
                c.Beam(V(5.577f,11.376f,z),V(5.577f,7.862f,z),.287f,.286f,Oak);
                c.Beam(V(-1.904f,11.397f,z),V(5.716f,11.397f,z),.274f,.331f,Oak);
            }
            Rail(c,Deck(a,z1),Deck(b,z1));
            Rail(c,Deck(b,z1),Deck(b,z2));
            Rail(c,Deck(a,z2),Deck(2.386f,z2));
            Rail(c,Deck(5.012f,z2),Deck(b,z2));
            // The tripod projects forward of the guard. A low bronze curb
            // follows the lower edge of its whole optical arc, including 36°.
            c.Tube(Spyglass-V(0,.239f,0),Spyglass+V(0,.012f,0),.729f,Oak,24);
            c.Ring(Spyglass-V(0,.178f,0),.739f,.047f,BrassEdge,false,24);
            for(int s=-1;s<=1;s+=2)
            {
                c.Block(Deck(3.68f+s*.938f,z2)+V(0,.13f,0),.676f,.269f,.113f,Oak);
                c.Block(Deck(3.68f+s*.938f,z2)+V(0,.264f,0),.723f,.047f,.14f,BrassEdge);
            }
            Solid(rail,Deck(3.7f,z2)+Vector3.up*1.18f,2.63f,2.43f,.106f);
            Rail(c,Deck(a,z1),Deck(a,5.962f));
            Rail(c,Deck(a,7.238f),Deck(a,z2));
            var center=Deck(0,6);
            c.Tube(center-V(0,.01f,0),center+V(0,.139f,0),1.036f,Slate,24);
            c.Ring(center+V(0,.145f,0),.89f,.027f,BrassEdge);
            var stop=inside.gameObject.AddComponent<CapsuleCollider>();
            stop.center=center+V(0,1.085f,0);
            stop.height=4.716f;
            stop.radius=1.032f;
            c.Block(V(0,14.45f,6),5,.38f,5,Oak);
            for(int i=0;i<4;i++)
            {
                var q=Quaternion.Euler(0,i*90,0);
                var leg=center+q*V(2,0,2);
                c.Block(leg+V(0,1.3f,0),.367f,2.987f,.367f,Oak);
                Solid(inside,leg+V(0,1.3f,0),.36f,3,.36f);
                foreach(float h in new[]{.141f,.22f,2.135f,2.407f})
                    c.Block(leg+V(0,h,0),.42f,.081f,.42f,BrassEdge);
                for(int s=-1;s<=1;s+=2)
                    c.Beam(leg+V(0,1.967f,0),leg+q*V(s<0?-1:0,2.633f,s>0?-1:0),.153f,.231f,Oak);
                c.Triangle(V(0,14.59f,6)+q*V(2.76f,0,2.76f),V(0,14.59f,6)+q*V(-2.76f,0,2.76f),
                    V(0,17.8f,6),Sea);
                c.Beam(V(0,14.59f,6)+q*V(2.76f,0,2.76f),V(0,17.8f,6),.115f,.13f,BrassEdge);
            }
            Solid(inside,V(0,14.45f,6),5,.38f,5);
            c.Tube(V(0,17.49f,6),V(0,19.65f,6),.073f,BrassEdge);
        }
    }
}
