using System.Collections.Generic;
using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Store locations only once. The world clock drives every ember, plume and wick.
    sealed class KeepAir
    {
        readonly List<Vector3> at=new List<Vector3>();
        readonly List<Vector4> card=new List<Vector4>(),shape=new List<Vector4>();
        readonly List<int> indices=new List<int>();
        readonly System.Random rng=new System.Random(90777);
        float Draw(float a,float b)=>Lerp(a,b,(float)rng.NextDouble());

        void Patch(Vector3 p,float half,float height,int kind,float power)
        {
            int k=at.Count;
            float key=Draw(.001f,.999f);
            float variant=Draw(0,1);
            for(int j=0;j<4;j++)
            {
                at.Add(p);
                card.Add(new Vector4(j==1 || j==2?1:-1,j>1?1:0,kind,key));
                shape.Add(new Vector4(half,height,variant,power));
            }
            indices.Add(k);indices.Add(k+1);indices.Add(k+2);
            indices.Add(k+2);indices.Add(k+3);indices.Add(k);
        }

        public void Coals(Vector3 p,float spread,float height)
        {
            int n=CeilToInt(9*spread);
            for(int i=-n;i<=n;i++)
            {
                float x=i*spread/n;
                float h=height*(1-.52f*Abs(x/spread));
                var start=p+V(x,Draw(0,.038f),Draw(-.092f,.105f));
                Patch(start,Draw(.135f,.273f)*height,Draw(.72f,1.17f)*h,0,1);
                Patch(start,Draw(.008f,.024f),Draw(.017f,.041f),2,Draw(1.08f,2.4f)*height);
                if(i%2==0)Patch(start,.23f*height,.44f*height,1,2.11f*height);
            }
        }
        public void Wick(Vector3 p,float scale=1)=>Patch(p,.041f*scale,.167f*scale,0,.47f);
        public void Vapour(Vector3 p,float amount=1)
        {
            for(int n=0;n<17;n++)
                Patch(p+V(Draw(-.127f,.127f),.014f,Draw(-.053f,.053f)),.092f*amount,.198f*amount,3,amount);
        }
        public void Dust(Vector3 center,Vector3 radius,int count)
        {
            for(int n=0;n<count;n++)
            {
                var p=V(Draw(-1,1),Draw(-1,1),Draw(-1,1));
                float grain=Draw(.005f,.0156f);
                Patch(center+Vector3.Scale(radius,p),grain,grain*1.94f,4,1);
            }
        }
        public Material Finish(Transform space)
        {
            var m=new Mesh{name="Lamps and lifting dust"};
            m.SetVertices(at);m.SetUVs(0,card);m.SetUVs(1,shape);m.SetTriangles(indices,0);
            m.bounds=new Bounds(Vector3.up*2,V(28,16,23));
            m.UploadMeshData(true);
            var ink=new Material(Resources.Load<Shader>("KeepWarmth"));
            Art.Surface(space,m,ink,false);
            return ink;
        }
    }

    sealed partial class HuntKeep
    {
        KeepAir air=new KeepAir();
        Material warmth;

        void WatchHall(Carving c)
        {
            for(int s=-1;s<=1;s+=2)
            {
                var armor=Fit("Hearth/WatchArmor",inside,V(s*2.74f,.009f,-8.27f),-s*16);
                Solid(armor,V(0,.94f,0),.844f,1.88f,.625f);
                Fit("Belfry/HouseCrest",inside,V(4.84f*s,s<0?1.51f:3.18f,1.18f),-90*s,.897f);
                for(int j=0;j<2;j++)
                {
                    float z=j==0?3.67f:-3.71f;
                    var p=V(4.693f*s,s<0?2.02f:j==0?2.18f:5.92f,z);
                    c.Block(p+V(.17f*s,0,0),.171f,.54f,.17f,Iron);
                    c.Tube(p+V(.24f*s,-.165f,0),p-V(.18f*s,0,0),.042f,BrassEdge,6);
                    c.Tube(p-V(.164f*s,-.018f,0),p+V(-.164f*s,.199f,0),.072f,Ivory,9);
                    c.Tube(p+V(-.164f*s,-.009f,0),p+V(-.164f*s,.024f,0),.126f,BrassEdge);
                    air.Wick(p+V(-.164f*s,.197f,0),1.14f);
                }
                // A continuous sill and paired inlays give a scale to the gallery.
                c.Beam(V(s*4.84f,3.84f,-4.21f),V(s*4.84f,3.84f,4.21f),.215f,.296f,Oak);
                c.Beam(V(s*4.711f,3.841f,-4.21f),V(s*4.711f,3.841f,4.21f),.05f,.047f,BrassEdge);
                c.Beam(V(s*4.82f,4.002f,-4.21f),V(s*4.82f,4.002f,4.21f),.272f,.068f,Pine);
                c.Beam(V(s*4.874f,.284f,-4.21f),V(s*4.874f,.284f,4.21f),.21f,.58f,Slate);
                if(s>0)Fit("Belfry/HouseCrest",inside,V(2.889f,.809f,-2.11f),-90,.766f);
            }
            for(int n=0;n<6;n++)
            {
                float x=-2.144f+n*.858f;
                float l=n%2==1?.598f:.742f;
                var p=V(x,3.95f,-3.933f);
                c.Tube(p-V(.346f,0,0),p+V(.346f,0,0),.015f,BrassEdge,6);
                var dye=(n%2==0?Flag:Red);
                c.Quad(p+V(-.264f,0,0),p+V(.264f,0,0),p+V(.264f,-l,.037f),p+V(-.264f,-l,.037f),dye);
                c.Triangle(p-V(.264f,l,-.037f),p+V(.264f,-l,.037f),p+V(0,-l-.188f,.029f),dye);
                c.Ring(p+V(0,-l*.54f,.033f),.106f,.015f,Gilt,true,12);
                for(int i=0;i<=n;i++)
                {
                    float a=(i-n*.5f)*.048f;
                    c.Block(p+V(a,-l+.024f,.041f),.023f,.088f,.022f,BrassEdge);
                }
            }
            air.Dust(V(0,3.9f,.77f),V(4.8f,3.66f,7.75f),315);
            air.Dust(V(0,1.48f,6.22f),V(10.6f,1.25f,2.28f),148);
        }
    }
}
