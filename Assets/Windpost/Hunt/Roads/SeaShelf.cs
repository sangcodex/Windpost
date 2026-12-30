using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Fixed terrain outside the local hydraulic grid. Only the survey and
    // fishing shaders need the full depth atlas. Physics cooks island tiles once.
    internal sealed class SeaShelf : IDisposable
    {
        const int Middle=352,N=Middle*2+1;
        const float Step=Field.Step,Floor=-2.65f;
        readonly float[] bed=new float[N*N];
        readonly Texture2D map;
        readonly World world;

        internal readonly struct Survey
        {
            internal readonly float altitude;
            readonly float path,wear,paving;
            internal Survey(float y,float path=0,float ambient=0,float stone=0)
            {
                altitude=y;this.path=path;wear=ambient;paving=stone;
            }

            static byte Pack(float f)=>(byte)RoundToInt(Clamp01(f)*255);
            internal Color32 Texel=>new Color32(Pack((4+altitude)/16),Pack(path),Pack(wear),Pack(paving));
        }

        internal SeaShelf(World world)
        {
            this.world=world;
            Array.Fill(bed,Floor);
            map=new Texture2D(N,N,TextureFormat.RGBA32,false,true)
            {
                name="Chart of the tide runners",wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear
            };
            var pixels=new Color32[N*N];
            Array.Fill(pixels,new Survey(Floor).Texel);
            MakeCoast("Stamp quay",pixels,69,123,-24,60,Roadstead.Island);
            for(int i=0;i<Atolls.Count;i++)
            {
                int x=(int)Atolls.At[i].x,z=(int)Atolls.At[i].y;
                MakeCoast(Atolls.Names[i],pixels,x-11,x+11,z-11,z+11,Atolls.Shelf,true);
            }
            map.SetPixels32(pixels);
            map.Apply(false,true);
            Shader.SetGlobalTexture("_IslandMap",map);
            Shader.SetGlobalFloat("_IslandSpan",N*Step);
            world.field.Seabed=Sound;
        }

        float Sound(Vector2 p)
        {
            if(Abs(p.x)>=131 || Abs(p.y)>=131)return Floor;
            if(Roadstead.SaltTread(p,out float tread) || Atolls.Ground(p,out tread))return tread;
            float a=p.x/Step+Middle,b=p.y/Step+Middle;
            int k=(int)a+N*(int)b;
            a-=(int)a;b-=(int)b;
            // Identical diagonal to the mesh and the existing shore sampler.
            if(a+b<=1)return bed[k]+a*(bed[k+1]-bed[k])+b*(bed[k+N]-bed[k]);
            return bed[k+N+1]+(1-a)*(bed[k+N]-bed[k+N+1])+(1-b)*(bed[k+1]-bed[k+N+1]);
        }

        void MakeCoast(string label,Color32[] pixels,int west,int east,int south,int north,Func<Vector2,Survey> survey,
            bool tread=false)
        {
            int x0=FloorToInt(west/Step),z0=FloorToInt(south/Step);
            int width=CeilToInt(east/Step)-x0+1,rows=CeilToInt(north/Step)-z0+1;
            var points=new Vector3[rows*width];
            var indices=new int[(width-1)*(rows-1)*6];
            int triangle=0;
            for(int z=0;z<rows;z++)
            for(int x=0;x<width;x++)
            {
                int k=(z0+z+Middle)*N+x0+x+Middle;
                Vector2 p=new Vector2((x+x0)*Step,(z+z0)*Step);
                var s=survey(p);
                bed[k]=s.altitude;
                pixels[k]=tread && Atolls.Ground(p,out float surface)?new Survey(surface).Texel:s.Texel;
                int i=z*width+x;
                points[i]=p.Up(s.altitude);
                if(x==0 || z==0)continue;
                indices[triangle++]=i-1-width;
                indices[triangle++]=i-1;
                indices[triangle++]=i-width;
                indices[triangle++]=i-width;
                indices[triangle++]=i-1;
                indices[triangle++]=i;
            }
            var patch=new Mesh {name=label,vertices=points,triangles=indices};
            patch.RecalculateNormals();
            patch.RecalculateBounds();
            var shape=Art.Surface(world.root,patch,Art.Finish("Meadow"));
            var collider=shape.gameObject.AddComponent<MeshCollider>();
            collider.cookingOptions=MeshColliderCookingOptions.UseFastMidphase;
            collider.sharedMesh=patch;
            patch.UploadMeshData(true);
        }

        public void Dispose()
        {
            world.field.Seabed=null;
            Shader.SetGlobalFloat("_IslandSpan",0);
            Shader.SetGlobalTexture("_IslandMap",null);
            if(Application.isPlaying)UnityEngine.Object.Destroy(map);
            else UnityEngine.Object.DestroyImmediate(map);
        }
    }
}
