using System.Collections.Generic;
using UnityEngine;

namespace Windpost
{
    public sealed class Airborne
    {
        readonly World world;
        readonly List<Vector3> points=new List<Vector3>();
        readonly List<Vector4> uv=new List<Vector4>();
        readonly List<Vector4> attrs=new List<Vector4>();
        readonly List<int> ids=new List<int>();
        readonly Mesh mesh;
        System.Random rng;

        readonly bool rain;
        public Airborne(World scene,bool localRain=false)
        {
            rain=!localRain;
            world=scene;
            mesh=new Mesh { name="Blossom, pollen, embers and mist" };
            var t=Art.Surface(scene.root,mesh,Art.Finish("Drift"),false);
            t.gameObject.layer=8;
            world.Changed+=Build;
            Shader.SetGlobalVector("_BayBrush",new Vector4(0,0,0,-10));
            Shader.SetGlobalVector("_Purr",Vector4.zero);
            Build();
        }
        float R(float lo=0,float hi=1)=>Mathf.Lerp(lo,hi,(float)rng.NextDouble());
        void Card(Vector3 p,float w,float h,int type,float seed)
        {
            int k=points.Count;
            var a=new Vector4(w,h,R(),R());
            for(int j=0;j<4;j++)
            {
                points.Add(p);
                uv.Add(new Vector4(j==0 || j==3?-1:1,j<2?-1:1,seed,type));
                attrs.Add(a);
            }
            ids.Add(k); ids.Add(k+1); ids.Add(k+2);
            ids.Add(k); ids.Add(k+2); ids.Add(k+3);
        }
        void Build()
        {
            rng=new System.Random(589+world.town.seed);
            points.Clear(); uv.Clear(); attrs.Clear(); ids.Clear();
            for(int j=0;j<2290;j++)
            {
                var p=new Vector2(R(-27,27),R(-25,24));
                float y=Mathf.Max(0,world.field.Height(p));
                if(j<195 && y>.44f)Card(p.Up(y),.057f,.059f,0,R());
                else
                {
                    float size=R(.014f,.051f);
                    Card(p.Up(y),size,size,2,R());
                }
            }
            for(int j=0;j<(rain?2060:0);j++)
            {
                var p=new Vector2(R(-31,31),R(-27,29));
                Card(p.Up(Mathf.Max(world.field.Ground(p),0)),.006f,R(.051f,.16f),3,R());
            }
            foreach(Transform flue in world.models.Chimneys)
                for(int i=0;i<12;i++)Card(flue.position,.396f,.42f,1,i/12f);
            for(int j=0;j<38;j++)
                Card(new Vector3(R(-1,1),R(),R(-1,1)),.031f,.062f,4,R());
            Card(Vector3.zero,.185f,.171f,5,0);
            mesh.Clear();
            mesh.SetVertices(points);mesh.SetUVs(0,uv);mesh.SetUVs(1,attrs);
            mesh.SetTriangles(ids,0);
            mesh.bounds=new Bounds(Vector3.up*9,new Vector3(96,31,96));
        }
        public void FloatHeart(Vector3 p,float seconds)=>Shader.SetGlobalVector("_Purr",new Vector4(p.x,p.y,p.z,seconds));
    }
}
