using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        static readonly Color Warm=new Color(1,.66f,.36f);
        static readonly Color Cool=new Color(.5f,.85f,1f);
        Light hearth;
        Transform needle;

        void Slab(Carving c,float x,float y,float z,float w,float d,Color32 color)
        {
            var p=V(x,y-.128f,z);
            c.Block(p,w,.256f,d,color);
            Solid(inside,p,w,.256f,d);
        }

        void Hall()
        {
            var c=new Carving();
            var lenses=new Carving();
            Slab(c,0,0,5.32f,22.5f,2.64f,Slate);
            Slab(c,1.475f,0,7.82f,19.55f,2.36f,Slate);
            Slab(c,-11.005f,0,7.82f,.49f,2.36f,Slate);
            Slab(c,-9.53f,0,8.82f,2.46f,.36f,Slate);
            Slab(c,0,0,-6.5f,22.5f,5,Slate);
            Slab(c,-8.175f,0,0,6.15f,8,Slate);
            Slab(c,4.175f,0,0,14.15f,8,Slate);
            Slab(c,0,4,-6.5f,22.5f,5,Oak);
            Slab(c,8.175f,4,2.5f,6.15f,13,Oak);
            Slab(c,-8.175f,4,2.5f,6.15f,13,Oak);
            BellStair(c);

            for(int i=-11;i<11;i++)
            for(int j=-9;j<9;j++)
            {
                if(i>=-5 && i< -3 && j>=-4 && j<4 || i< -8 && j>=6)continue;
                var t=Carving.Color((i*i+2*j*j+15*i*j)%5==0?0x968981:0x827974,Carving.Stone);
                c.Block(V(i+.5f,.001f,j+.5f),.982f,.007f,.982f,t);
            }
            for(int s=-1;s<=1;s+=2)
            {
                c.Ashlar(V(11.32f*s,0,0),18.4f,8.8f,.42f,true);
                Elevation(c,lenses,s,false);
                Solid(inside,V(11.32f*s,4.4f,0),.48f,8.8f,18.4f);
                if(s<0)Solid(inside,V(0,4.4f,-9.06f),22.5f,8.8f,.48f);
                else Solid(inside,V(0,5.956f,9.06f),22.5f,5.692f,.48f);
                Solid(inside,V(s*6.309f,1.585f,9.06f),9.882f,3.17f,.48f);
                c.Ashlar(V(s*5.12f,0,0),8.45f,4,.29f,true);
                Solid(inside,V(s*5.12f,2,0),.32f,4,8.45f);
                for(int j=-1;j<=1;j+=2)
                {
                    c.Arch(V(s*5.12f,2.55f,j*5.86f),1.46f,.29f,.54f,true);
                    c.Block(V(s*5.12f,3.67f,j*5.86f),.21f,.26f,3.22f,Oak);
                    for(int k=0;k<2;k++)
                    {
                        float z=j*(4.28f+k*3.16f);
                        var p=V(5.12f*s,0,z);
                        c.Tube(p,p+V(0,8.51f,0),.328f,Limestone);
                        Solid(inside,p+V(0,4,0),.66f,8,.66f);
                        foreach(float y in new[]{.15f,2.49f,3.71f,4.17f,7.66f})
                        {
                            c.Block(p+V(0,y,0),.81f,.23f,.81f,Slate);
                            c.Tube(p+V(0,y+.13f,0),p+V(0,y+.195f,0),.437f,BrassEdge);
                        }
                    }
                }
                c.Banner(V(s*2.12f,7.84f,-8.59f),1.19f);
                c.Beam(V(s*5.09f,7.66f,-9),V(s*5.09f,7.66f,9),.42f,.51f,Oak);
            }
            c.Arch(V(0,2.98f,8.55f),1.52f,.35f,.42f);
            c.Block(V(0,3.66f,8.725f),2.983f,1.34f,.123f,Tar);
            Gatehouse(c,lenses);
            for(int s=-1;s<=1;s+=2)
            {
                var jamb=V(1.56f*s,0,8.744f);
                for(int j=0;j<7;j++)c.Block(jamb+V(0,.21f+j*.423f,0),.288f,.409f,.43f,j%2==0?Slate:Limestone);
                c.Block(jamb+V(0,2.905f,0),.456f,.223f,.541f,Limestone);
                c.Block(jamb+V(0,.204f,0),.469f,.417f,.527f,Slate);
            }
            HighTower(lenses);
            SeaPanes(lenses);
            c.Ring(V(0,5.84f,-8.48f),.81f,.047f,BrassEdge,true,24);
            c.Ring(V(0,5.84f,-8.45f),.44f,.04f,Flag,true,16);
            for(int j=0;j<8;j++)
            {
                float a=j*PI*.25f;
                var p=V(0,5.84f,-8.44f);
                var d=V(Cos(a),Sin(a),0);
                var h=V(-d.y,d.x,0)*.158f;
                c.Triangle(p+d*.44f+h,p+d*1.08f,p+d*.44f-h,j%2==0?Flag:Gilt);
                c.Triangle(p+d*.44f+h,p+d*.14f,p+d*.44f-h,j%2==0?Gilt:Flag);
            }
            c.Block(V(0,4.011f,-6.31f),19.5f,.019f,1.8f,Flag);
            for(int s=-1;s<=1;s+=2)c.Block(V(0,4.029f,-6.31f+s*.81f),19.5f,.011f,.066f,Gilt);
            for(int i=-2;i<=2;i++)
            {
                float z=i*3.75f;
                c.Beam(V(i>0?-7.017f:-11.18f,8.16f,z),V(11.18f,8.16f,z),.44f,.35f,Oak);
                foreach(int s in new[]{-1,1})
                {
                    c.Beam(V(s*5.04f,6.72f,z),V(s*3.53f,8.16f,z),.29f,.29f,Pine);
                    c.Beam(V(s*5.04f,6.72f,z),V(s*5.04f,8.16f,z),.36f,.36f,Oak);
                }
            }
            Stair(c,1);
            Stair(c,-1);
            Rail(c,V(-5,4,-4.04f),V(2.87f,4,-4.04f));
            Rail(c,V(-5.08f,4,-4.04f),V(-5.08f,4,8.7f));
            Rail(c,V(5.08f,4,-4.04f),V(5.08f,4,8.7f));

            c.Block(V(0,.014f,.31f),3.73f,.014f,15.78f,Red);
            foreach(int s in new[]{-1,1})
            {
                c.Block(V(s*1.68f,.024f,.31f),.18f,.008f,15.76f,Flag);
                c.Block(V(s*1.52f,.024f,.31f),.037f,.008f,15.76f,Gilt);
                for(int i=0;i<48;i++)
                    c.Block(V(s*1.68f,.032f,-7.3f+i*.323f),.082f,.012f,.081f,Gilt);
            }
            for(int j=0;j<2;j++)Chandelier(c,V(0,4.46f,j==0?2.7f:-2.26f));
            WatchHall(c);
            Bake(c,inside,"Vault • undercroft stair and sea windows");
            HearthAndMap();
            Lamp(inside,V(0,2.55f,6.97f),Cool,4.96f,7.4f);
            Lamp(inside,V(0,5.85f,-7.18f),Cool,6.72f,8);
        }

        void Rail(Carving c,Vector3 a,Vector3 b)
        {
            Vector3 p=(a+b)*.5f;
            int n=CeilToInt(Vector3.Distance(a,b)/.84f);
            for(int j=0;j<=n;j++)
            {
                Vector3 foot=Vector3.Lerp(a,b,(float)j/n);
                c.Block(foot+V(0,.47f,0),.122f,.94f,.122f,Oak);
                c.Block(foot+V(0,.84f,0),.17f,.068f,.17f,BrassEdge);
            }
            c.Beam(a+V(0,.94f,0),b+V(0,.94f,0),.14f,.12f,Pine);
            c.Beam(a+V(0,.27f,0),b+V(0,.27f,0),.085f,.085f,Oak);
            if(a.y==b.y)
                Solid(inside,p+V(0,.49f,0),Abs(a.x-b.x)+.14f,.98f,Abs(a.z-b.z)+.14f);
        }

        // The collision plane meets the centreline of each tread to avoid bobbing.
        void Stair(Carving c,int direction)
        {
            float x=direction*4;
            var ramp=Art.Node(direction>0?"Gallery flight":"Cistern flight",inside);
            ramp.localPosition=V(x,direction*2,0);
            ramp.localRotation=Quaternion.Euler(direction*Atan(.5f)*Rad2Deg,0,0);
            Solid(ramp,V(0,-.096f,0),2.14f,.192f,Sqrt(80));
            for(int i=0;i<24;i++)
            {
                float step=(i+.5f)/24f, y=direction*4*step;
                c.Block(V(x,y-.12f,4-8*step),2.17f,.24f,.338f,i%2==0?Oak:Pine);
                c.Block(V(x,y,4-8*step+.14f*direction),2.12f,.027f,.041f,BrassEdge);
            }
            Rail(c,V(x-direction*1.01f,0,4),V(x-direction*1.01f,4*direction,-4));
            for(int s=-1;s<=1;s+=2)
            {
                float sx=x+s*1.03f;
                Solid(inside,V(sx,2*direction+.53f,0),.122f,5.02f,7.99f);
                c.Beam(V(sx,-.17f,4),V(sx,direction*4-.17f,-4),.17f,.36f,Oak);
            }
            if(direction<0)
            {
                Rail(c,V(x+1.01f,0,-4),V(x+1.01f,0,2.64f));
                Rail(c,V(x-1,0,-4),V(x+1,0,-4));
            }
            for(int j=0;j<16;j++)
            {
                float rise=(j+.5f)*.25f;
                var p=V(x,Min(0,direction*4)+(rise-.09f)*.5f,direction*(3.75f-.5f*j));
                c.Block(p,1.95f,rise-.09f,.5f,Oak);
            }
        }

        void Chandelier(Carving c,Vector3 p)
        {
            c.Tube(p+V(0,1.52f,0),V(p.x,8.56f,p.z),.052f,Iron);
            c.Ring(p,1.18f,.079f,BrassEdge);
            c.Ring(p+V(0,.12f,0),1.18f,.051f,Iron);
            for(int k=0;k<12;k++)
            {
                var r=p+V(Cos(k*PI/6),0,Sin(k*PI/6))*1.18f;
                if(k%3==0)c.Tube(r,p+V(0,1.52f,0),.027f,Iron);
                c.Tube(r+V(0,.1f,0),r+V(0,.36f,0),.074f,Ivory);
                air.Wick(r+V(0,.353f,0),1.29f);
                c.Tube(r,r-V(0,.16f,0),.044f,BrassEdge,6);
            }
            Lamp(inside,p-V(0,.32f,0),Warm,8.1f,8.6f);
        }

        void HearthAndMap()
        {
            var c=new Carving();
            c.Ashlar(V(0,0,-8.52f),3.85f,3.7f,.65f);
            c.Block(V(0,1.11f,-8.13f),2.51f,2.22f,.23f,Tar);
            c.Block(V(0,2.84f,-7.98f),4,.27f,.88f,Oak);
            c.Arch(V(0,1.36f,-7.89f),1.15f,.27f,.44f);
            for(int s=-1;s<=1;s+=2)c.Block(V(s*1.29f,.69f,-7.89f),.29f,1.37f,.52f,Limestone);
            Solid(inside,V(0,1.8f,-8.1f),4,3.62f,1.56f);
            c.Block(V(0,.079f,-7.74f),2.37f,.156f,.896f,Slate);
            for(int i=-4;i<=4;i++)
            {
                c.Tube(V(i*.227f,.24f,-8.06f),V(i*.22f,.217f,-7.46f),.106f,Tar);
                c.Tube(V(i*.216f,.262f,-7.507f),V(i*.217f,.277f,-7.47f),.065f,Ember,7);
                c.Tube(V(i*.226f,.18f,-7.358f),V(i*.221f,.41f,-7.388f),.029f,Iron,6);
            }
            c.Tube(V(-1.03f,.279f,-7.393f),V(1.03f,.279f,-7.393f),.041f,Iron);
            air.Coals(V(0,.242f,-7.721f),.865f,1.207f);
            hearth=Lamp(inside,V(0,1.07f,-7.13f),new Color(1,.38f,.14f),4.77f,5.5f);
            Fit("Belfry/HouseCrest",inside,V(0,2.982f,-8.047f),0,.5f);
            var table=Fit("Belfry/Seamap",inside,V(0,.032f,0));
            Solid(table,V(0,.434f,0),2.684f,.88f,1.546f);
            needle=Art.Find(table,"Needle");
            bronze=Art.Find(table,"Seventh");underChart=bronze.localPosition;
            Bake(c,inside,"Fireplace and seven pins");
        }
    }
}
