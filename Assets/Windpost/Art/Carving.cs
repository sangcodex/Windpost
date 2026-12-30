using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Dynamic geometry is batched by use. Alpha stores the surface index.
    public sealed class Carving
    {
        public const byte Timber=1, Paint=3, Stone=6, Brass=10, Glow=13, Fabric=15;
        readonly List<Vector3> vertices = new List<Vector3>();
        readonly List<Vector3> normals = new List<Vector3>();
        readonly List<Vector4> fibres = new List<Vector4>();
        readonly List<Color32> colors = new List<Color32>();
        readonly List<int> ids = new List<int>();
        public bool Empty=>vertices.Count==0;

        public static Color32 Color(int rgb,byte id)=>new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,id);

        void Point(Vector3 p,Vector3 n,Color32 dye,float u,float v,float ao,float code)
        {
            vertices.Add(p);
            normals.Add(n);
            colors.Add(dye);
            fibres.Add(new Vector4(u,v,ao,code));
        }

        public void Quad(Vector3 a,Vector3 b,Vector3 c,Vector3 d,Color32 dye,float ao=1)
        {
            Vector3 normal=Vector3.Cross(b-a,d-a).normalized;
            float width=Vector3.Distance(a,b), depth=Vector3.Distance(a,d);
            float seed=Repeat(a.x*.525f+b.y*.75f+a.z*.643f,1f);
            int v=vertices.Count;
            Point(a,normal,dye,0,0,ao,seed);
            Point(b,normal,dye,width,0,ao,seed);
            Point(c,normal,dye,width,depth,ao,seed);
            Point(d,normal,dye,0,depth,ao,seed);
            ids.Add(v); ids.Add(v+1); ids.Add(v+2);
            ids.Add(v); ids.Add(v+2); ids.Add(v+3);
        }

        public void Triangle(Vector3 a,Vector3 b,Vector3 c,Color32 dye)
        {
            int v=vertices.Count;
            var n=Vector3.Cross(b-a,c-a).normalized;
            Point(a,n,dye,0,0,1,.4f); Point(b,n,dye,.25f,0,1,.4f); Point(c,n,dye,.15f,.28f,1,.4f);
            ids.Add(v); ids.Add(v+1); ids.Add(v+2);
        }

        public void Beam(Vector3 from,Vector3 to,float width,float height,Color32 dye,float bevel=.015f,Vector3 up=default)
        {
            Vector3 delta=to-from;
            if(delta.sqrMagnitude<.000001f)return;
            Vector3 dir=delta.normalized;
            if(up==default) up=Abs(dir.y)>.96f?Vector3.forward:Vector3.up;
            Vector3 x=Vector3.Cross(dir,up).normalized;
            Vector3 y=Vector3.Cross(x,dir).normalized;
            float a=width*.5f,b=height*.5f,r=Min(bevel,Min(a,b)*.79f);
            var edges=new[] {
                x*(a-r)+y*b, -x*(a-r)+y*b, -x*a+y*(b-r), -x*a-y*(b-r),
                -x*(a-r)-y*b,x*(a-r)-y*b,x*a-y*(b-r),x*a+y*(b-r)
            };
            for(int i=0;i<8;i++)
            {
                int j=(i+1)%8;
                Quad(from+edges[i],to+edges[i],to+edges[j],from+edges[j],dye,i>=3&&i<=5?.84f:1);
                Triangle(from,from+edges[i],from+edges[j],dye);
                Triangle(to,to+edges[j],to+edges[i],dye);
            }
        }

        public void Tube(Vector3 from,Vector3 to,float radius,Color32 dye,int sides=8)
        {
            Vector3 dir=(to-from).normalized;
            Vector3 a=Vector3.Cross(dir,Abs(dir.y)>.94f?Vector3.forward:Vector3.up).normalized*radius;
            Vector3 b=Vector3.Cross(dir,a);
            Vector3 prev=a;
            for(int j=1;j<=sides;j++)
            {
                float t=PI*2*j/sides;
                Vector3 p=a*Cos(t)+b*Sin(t);
                Quad(from+prev,from+p,to+p,to+prev,dye);
                Triangle(to,to+prev,to+p,dye);
                Triangle(from,from+p,from+prev,dye);
                prev=p;
            }
        }

        public void Cobble(Vector3 p,float width,float depth,float angle,Color32 tone)
        {
            int sides=7;
            var rim=new Vector3[sides];
            for(int i=0;i<sides;i++)
            {
                float a=2*PI*i/sides;
                var flat=new Vector2(Cos(a)*width,Sin(a)*depth).Turn(angle);
                rim[i]=flat.Up(0)*(1+.113f*Sin(i*31.71f+width*330f));
            }
            for(int i=0;i<sides;i++)
            {
                var u=rim[i];
                var v=rim[(i+1)%sides];
                var a=p+u*.75f+Vector3.up*.026f;
                var b=p+v*.75f+Vector3.up*.026f;
                Triangle(p+Vector3.up*.038f,b,a,tone);
                Quad(a,b,p+v,p+u,tone);
                Quad(p+u,p+v,p+v-Vector3.up*.15f,p+u-Vector3.up*.15f,tone,.75f);
            }
        }

        public Mesh Mesh(string label)
        {
            var mesh=new Mesh {name=label,indexFormat=vertices.Count>65534?IndexFormat.UInt32:IndexFormat.UInt16};
            mesh.SetVertices(vertices);
            mesh.SetNormals(normals);
            mesh.SetColors(colors);
            mesh.SetUVs(0,fibres);
            mesh.SetTriangles(ids,0);
            return mesh;
        }
    }

    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public static class Art
    {
        static readonly Dictionary<string,GameObject> prefabs=new Dictionary<string,GameObject>();
        static readonly Dictionary<string,Material> materials=new Dictionary<string,Material>();
        static readonly bool InspectHems=System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"--windpost-test")>=0 &&
            System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"--hunt-nightcaps")>=0;

        public static GameObject Prefab(string path)
        {
            if(!prefabs.TryGetValue(path,out var p) || !p)
            {
                p=Resources.Load<GameObject>("Models/"+path);
                if(!p && Application.platform==RuntimePlatform.WebGLPlayer && path.StartsWith("Botany/"))
                    p=Resources.Load<GameObject>("Models/"+path+"_Mid");
                if(!p) throw new System.IO.InvalidDataException("Missing model "+path);
                // Offshore walking surfaces are cooked by PlantIslands on every chapter entry.
                bool shore=path.StartsWith("Cays/",System.StringComparison.Ordinal) && path.EndsWith("_Far",System.StringComparison.Ordinal);
                // Keep garment vertices only for the isolated cloth-clearance test.
                bool inspect=InspectHems && path.StartsWith("Hunters/",System.StringComparison.Ordinal);
                if(Application.isPlaying && !Application.isEditor && !shore && !inspect)
                    foreach(var filter in p.GetComponentsInChildren<MeshFilter>(true))
                        if(filter.sharedMesh && filter.sharedMesh.isReadable)
                            filter.sharedMesh.UploadMeshData(true);
                prefabs[path]=p;
            }
            return p;
        }

        public static Material Finish(string key)
        {
            if(!materials.TryGetValue(key,out var m) || !m)
            {
                m=Resources.Load<Material>("Materials/"+key);
                if(!m)throw new System.IO.InvalidDataException("Missing material "+key);
                materials[key]=m;
            }
            return m;
        }

        public static Transform Node(string name,Transform parent)
        {
            var t=new GameObject(name).transform;
            t.SetParent(parent,false);
            return t;
        }

        public static Transform Model(string path,Transform parent)
        {
            Transform root=Object.Instantiate(Prefab(path),parent,false).transform;
            root.name=path.Substring(path.LastIndexOf('/')+1);
            return root;
        }

        public static Transform Find(Transform root,string label)
        {
            if(!root || root.name==label)return root;
            for(int i=0;i<root.childCount;i++)
            {
                Transform result=Find(root.GetChild(i),label);
                if(result) return result;
            }
            return null;
        }

        public static Transform Surface(Transform parent,Mesh mesh,Material material,bool shadow=true)
        {
            var t=Node(mesh.name,parent);
            t.gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;
            var r=t.gameObject.AddComponent<MeshRenderer>();
            r.sharedMaterial=material;
            r.shadowCastingMode=shadow?ShadowCastingMode.TwoSided:ShadowCastingMode.Off;
            r.lightProbeUsage=LightProbeUsage.Off;
            r.reflectionProbeUsage=ReflectionProbeUsage.Off;
            var owner=t.gameObject.AddComponent<MeshOwner>();
            owner.target=mesh;
            return t;
        }

        public static void Remove(Transform item)
        {
            if(!item)return;
            item.gameObject.SetActive(false);
            if(Application.isPlaying)Object.Destroy(item.gameObject);
            else Object.DestroyImmediate(item.gameObject);
        }
    }

    public sealed class MeshOwner : MonoBehaviour
    {
        public Mesh target;
        void OnDestroy()
        {
            if(!target)return;
            if(Application.isPlaying)Destroy(target);
            else DestroyImmediate(target);
        }
    }
}
