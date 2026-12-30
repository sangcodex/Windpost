using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Windpost
{
    /// <summary>Stable world-space samples keep grass and shore details in place while painting.</summary>
    public sealed class Understory
    {
        sealed class Patch
        {
            public Matrix4x4[] plants;
            public Mesh near,far;
            public Bounds bounds;
            public bool grass;
        }
        readonly List<Patch> patches=new List<Patch>();
        readonly Plane[] planes=new Plane[6];
        readonly Dictionary<string,Mesh> meshes=new Dictionary<string,Mesh>();
        readonly Material mat;
        public int Samples {get;private set;}

        public Understory()
        {
            mat=Art.Finish("Enamel");
        }

        Mesh Source(string name)
        {
            if(!meshes.TryGetValue(name,out var m))
                meshes[name]=m=Art.Prefab("Botany/"+name).GetComponentInChildren<MeshFilter>().sharedMesh;
            return m;
        }

        public void Scatter(Field f,int seed)
        {
            Samples=0;
            patches.Clear();
            for(int iz=0;iz<8;iz++)
            for(int ix=0;ix<8;ix++)
            {
                var data=new Dictionary<string,List<Matrix4x4>>();
                var rng=new System.Random(4427+seed+ix*531+iz*5295);
                float R(float a,float b)=>a+(b-a)*(float)rng.NextDouble();
                for(int i=0;i<742;i++)
                {
                    Vector2 p=new Vector2((ix-4)*8+R(0,8),(iz-4)*8+R(0,8));
                    int k=Field.Index(p);
                    float h=f.Ground(p);
                    float angle=R(-180,180), scale=R(.64f,1.33f), roll=R(0,1);
                    if(h<-.44f || f.decks[k]>0 || f.paths[k]>.21f || f.covered[k])continue;
                    float patch=Mathf.PerlinNoise(p.x*.29f+41,p.y*.28f+72);
                    string key="Grass";
                    if(h>.69f)
                    {
                        if(patch<.205f || f.contact[k]>.83f) continue;
                        if (patch>.58f && roll<.065f || roll<.0037f)
                        {
                            key=patch>.73f?"Lupine":Mathf.Cos(p.x*.78f+p.y*.59f)>.17f?"Daisies":"Meadow";
                            scale*=.51f;
                        }
                        else scale*=.59f+patch*.32f;
                        h-=.032f;
                    }
                    else if(roll<.104f && h<.44f && patch>.46f)
                    {
                        key="Rush";
                        h-=.066f;
                        scale*=.73f;
                    }
                    else if(roll<.078f && h<-.13f && patch<.45f)
                    {
                        key="Lotus";
                        h=0;
                        scale*=.87f;
                    }
                    else if(roll<.35f && patch>.26f)
                    {
                        key=roll>.14f?"RockC":roll>.066f?"RockB":"RockA";
                        scale*=.16f+.29f*patch;
                        h-=.092f;
                    }
                    else continue;
                    if(!data.TryGetValue(key,out var group))
                        data.Add(key,group=new List<Matrix4x4>());
                    group.Add(Matrix4x4.TRS(p.Up(h),Quaternion.Euler(0,angle,0),Vector3.one*scale));
                    Samples++;
                }
                foreach(var entry in data)
                {
                    bool grass=entry.Key=="Grass";
                    for(int i=0;i<entry.Value.Count;i+=450)
                    {
                        int count=Mathf.Min(450,entry.Value.Count-i);
                        var instances=new Matrix4x4[count];
                        entry.Value.CopyTo(i,instances,0,count);
                        var area=new Bounds(new Vector3((ix-3.5f)*8,3,(iz-3.5f)*8),new Vector3(10,14,10));
                        patches.Add(new Patch {plants=instances,bounds=area,grass=grass,
                            near=Source(entry.Key+"_Mid"),far=Source(entry.Key+"_Far")});
                    }
                }
            }
        }

        public void Draw(Camera eye,int level,int season)
        {
            GeometryUtility.CalculateFrustumPlanes(eye,planes);
            var args=new RenderParams(mat) {
                camera=eye,receiveShadows=true,shadowCastingMode=ShadowCastingMode.Off,
                lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
                motionVectorMode=MotionVectorGenerationMode.ForceNoMotion
            };
            float range=level==2?18f:level==1?12:5;
            float rangeSq=range*range;
            Vector3 camPos=eye.transform.position;
            foreach(var batch in patches)
            {
                if (!GeometryUtility.TestPlanesAABB(planes,batch.bounds)) continue;
                float sq=batch.bounds.SqrDistance(camPos);
                if(batch.grass && (sq>4450 || season==3 && sq>100))continue;
                Mesh mesh=sq<rangeSq?batch.near:batch.far;
                args.worldBounds=batch.bounds;
                Graphics.RenderMeshInstanced(args,mesh,0,batch.plants);
            }
        }
    }
}
