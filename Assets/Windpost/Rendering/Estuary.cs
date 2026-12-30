using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static Windpost.Carving;

namespace Windpost
{
    public sealed class Estuary
    {
        readonly Transform root;
        readonly Material enamel;
        readonly System.Random rng=new System.Random(12845);
        public Transform beacon;
        readonly List<Matrix4x4> firs=new List<Matrix4x4>();
        readonly List<Matrix4x4> snowFirs=new List<Matrix4x4>();
        readonly List<(Mesh model,Matrix4x4[] matrices)> forest=new List<(Mesh,Matrix4x4[])>();
        public Estuary(Transform owner,bool openSea=false)
        {
            root=Art.Node("Alpine rim",owner);
            enamel=Art.Finish("Enamel");
            Mountains(openSea);
            Islands(openSea);
            AddFirBatches("Fir_Distant",firs);
            AddFirBatches("FirB_Distant",snowFirs);
        }
        void AddFirBatches(string name,List<Matrix4x4> list)
        {
            Mesh tree=Art.Prefab("Botany/"+name).GetComponentInChildren<MeshFilter>().sharedMesh;
            for(int i=0;i<list.Count;i+=192)
                forest.Add((tree,list.GetRange(i,Min(192,list.Count-i)).ToArray()));
        }
        public void Draw(Camera camera)
        {
            var settings=new RenderParams(enamel) {
                camera=camera,receiveShadows=false,shadowCastingMode=ShadowCastingMode.Off,
                lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
                motionVectorMode=MotionVectorGenerationMode.ForceNoMotion
            };
            foreach(var entry in forest)Graphics.RenderMeshInstanced(settings,entry.model,0,entry.matrices);
        }

        float Range(float a,float b)=>Lerp(a,b,(float)rng.NextDouble());
        float Ridge(float x,float z)
        {
            float h=0,amp=1;
            for(int i=0;i<5;i++)
            {
                float value=1-Abs(2*PerlinNoise(x,z)-1);
                h+=value*value*amp;
                x=x*2.11f+17; z=z*2.03f+3.04f; amp*=.46f;
            }
            return h;
        }
        void Mountains(bool openSea)
        {
            const int around=570,steps=78;
            var v=new Vector3[around*steps];
            var cs=new Color32[v.Length]; var uv=new Vector4[v.Length];
            var faces=new int[(steps-1)*around*6]; int q=0;
            for(int a=0;a<around;a++)
            {
                float angle=a*2*PI/around;
                float coast=90+17*Sin(angle*4f)+9*Cos(angle*7)+11*Sin(angle*2)+3.5f*Cos(angle*17);
                if(openSea)
                {
                    float margin=Max(Abs(Cos(angle)),Abs(Sin(angle)));
                    coast=(157+8*Sin(angle*3)+4*Cos(angle*8))/margin;
                }
                for(int j=0;j<steps;j++)
                {
                    int i=j*around+a;
                    float f=j/(float)(steps-1);
                    float d=coast+j*1.82f;
                    float x=d*Cos(angle), z=d*Sin(angle);
                    float ridge=Ridge(112.1f+x*.0155f,85.9f+z*.0155f);
                    float baseHeight=Lerp(4.75f,40,SmoothStep(0,1,f*1.55f));
                    float cliff=Pow(PerlinNoise(25.79f+.011f*x,73.14f+.011f*z)+.3f,1.3f);
                    float y=baseHeight*cliff*(ridge*.41f+.63f)*SmoothStep(0,1,f*6.3f)-.91f;
                    y+=.47f*Sin(angle*31)*SmoothStep(0,1,f*21);
                    v[i]=new Vector3(x,y,z);
                    var pine=UnityEngine.Color.Lerp(new Color32(54,87,78,255),new Color32(87,128,109,255),ridge*.57f);
                    var crag=UnityEngine.Color.Lerp(new Color32(88,103,118,255),new Color32(142,145,152,255),ridge*.4f);
                    var c=UnityEngine.Color.Lerp(pine,crag,Field.Smooth(10,21,y+ridge*.63f));
                    cs[i]=UnityEngine.Color.Lerp(c,new Color32(242,245,247,255),Field.Smooth(29,39,y+9.5f*PerlinNoise(.18f*x,.18f*z)));
                    cs[i].a=6;
                    uv[i]=new Vector4(x,z,.94f,.68f);
                    if(j==0)continue;
                    int right=j*around+(a+1)%around;
                    faces[q++]=i-around; faces[q++]=right-around; faces[q++]=i;
                    faces[q++]=right-around; faces[q++]=right; faces[q++]=i;
                }
            }
            var mesh=new Mesh { name="Ridges",vertices=v,colors32=cs,triangles=faces };
            mesh.SetUVs(0,uv);
            mesh.RecalculateNormals();
            var t=Art.Surface(root,mesh,Art.Finish("Enamel"),false);
            t.gameObject.layer=2;
            var pines=new Carving();
            for(int i=0;i<2020;i++)
            {
                int idx=rng.Next(around*3,around*13);
                var p=v[idx];
                if(p.y<-.25f || p.y>10.5f || p.y<.54f && i%3==0) continue;
                Silhouette(pines,p-Vector3.up*.65f,Range(1.55f,4.15f),true);
                if(i%175==0 && !pines.Empty)
                {
                    Art.Surface(root,pines.Mesh("Pines"),Art.Finish("Enamel"),false).gameObject.layer=2;
                    pines=new Carving();
                }
            }
            if(!pines.Empty)Art.Surface(root,pines.Mesh("Pines"),Art.Finish("Enamel"),false).gameObject.layer=2;
        }

        void Silhouette(Carving b,Vector3 origin,float h,bool distant)
        {
            if(!distant || rng.Next(11)==0)
            {
                bool light=rng.Next(3)==0;
                (light?snowFirs:firs).Add(Matrix4x4.TRS(origin,Quaternion.Euler(0,Range(0,360),0),Vector3.one*(h/(light?6.817f:7.907f))));
                return;
            }
            Vector3 p=origin;
            int c=rng.Next(4);

            const int tierCount=3;
            for(int s=0;s<tierCount;s++)
            {
                float f=s/(float)tierCount;
                const int count=6;
                var shade=Color(new[]{0x295348,0x345e50,0x396350,0x325348}[c],21);
                var high=Color(new[]{0x416f59,0x547962,0x597e5a,0x456b58}[c],21);
                var crown=p+Vector3.up*h*Min(1,.58f+f*.73f);
                var foot=p+Vector3.up*h*(.18f+f*.73f);
                float start=Range(0,2*PI);
                for(int i=0;i<count;i++)
                {
                    float a=start+2*PI*i/count;
                    float radius=h*(.21f-.141f*f);
                    var side=new Vector3(Cos(a),0,Sin(a));
                    Vector3 left=foot+side*radius*.45f;
                    Vector3 right=foot+new Vector3(Cos(a+2*PI/count),0,Sin(a+2*PI/count))*radius*.75f;
                    var tip=foot+new Vector3(Cos(a+PI/count),0,Sin(a+PI/count))*radius*Range(.69f,1.32f)-Vector3.up*Range(.05f,.55f);
                    b.Triangle(left,crown,tip,i%3==0?high:shade);
                    b.Triangle(tip,crown,right,i%4==1?shade:high);
                }
            }
        }

        void Islands(bool openSea)
        {
            var islands=new Carving();
            void Islet(Vector3 center,float rx,float rz,float h,int trees)
            {
                const int count=35;
                Vector3[] prev=null;
                for(int i=0;i<6;i++)
                {
                    var ring=new Vector3[count];
                    float r=1-i*.196f;
                    for(int j=0;j<count;j++)
                    {
                        float a=j*2*PI/count;
                        float wobble=1+.117f*Sin(j*.8976f)+.063f*Cos(j*2.15f);
                        var p=center+new Vector3(rx*Cos(a)*r*wobble,0,rz*Sin(a)*r*wobble);
                        p.y=i==0?-1.1f:Min(1,.44f+(i-1)*.43f)*h+Range(-.076f,.076f);
                        ring[j]=p;
                    }
                    if(prev!=null)
                    {
                        for(int j=0;j<count;j++)
                        {
                            int k=(j+1)%count;
                            var dye=i<2?Color(j%3==0?0x8f8776:0xb6a589,6):
                                i==2?Color(j%2==0?0x918573:0x978d77,6):Color(j%3==1?0x749655:0x88aa66,0);
                            islands.Quad(prev[j],prev[k],ring[k],ring[j],dye);
                        }
                    }
                    prev=ring;
                }
                for(int i=0;i<trees;i++)
                {
                    float a=Range(0,2*PI), r=Range(.07f,.52f);
                    Silhouette(islands,center+new Vector3(Cos(a)*r*rx,h-.31f,Sin(a)*r*rz),Range(2.6f,6.8f),false);
                }
            }
            var lampPos=new Vector3(22.78f,0,-28.82f);
            if(openSea)lampPos*=141/Abs(lampPos.z);
            Islet(lampPos,8.5f,6.94f,1.25f,0);
            if(Resources.Load<GameObject>("Models/Architecture/Beacon"))
            {
                beacon=Art.Model("Architecture/Beacon",root);
                beacon.localPosition=lampPos+Vector3.up*1.24f;
                beacon.localRotation=Quaternion.Euler(0,-29,0);
            }
            for(int i=0;i<7;i++)
            {
                float angle=new[]{.35f,1.47f,1.87f,2.55f,3.87f,4.03f,4.64f}[i];
                var point=new Vector3(Cos(angle),0,Sin(angle))*Range(42.7f,56);
                // Keep purely decorative silhouettes clear of every navigable approach.
                if(openSea)point*=(142+(point.magnitude-43)*.39f)/Max(Abs(point.x),Abs(point.z));
                Islet(point,Range(4.7f,9.6f),Range(4.4f,7.8f),Range(1.45f,3.1f),rng.Next(5,20));
            }
            Art.Surface(root,islands.Mesh("Outlying woods and rock"),Art.Finish("Enamel"),false).gameObject.layer=2;
        }
    }
}
