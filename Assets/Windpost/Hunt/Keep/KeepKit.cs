using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Carving;

namespace Windpost
{
    // Dimensions are metres. Shared finish indices are from the WPM3 Enamel palette.
    static class KeepKit
    {
        internal static Pose Resident(string label,Transform parent,Vector3 at,float yaw=0,float offset=0,
            string folder="Harborfolk")
        {
            string key=folder+"/"+label;
            var actor=new Pose(Art.Model(key,parent),label,offset,false);
            actor.Dress(key);
            actor.root.localPosition=at;
            actor.root.localRotation=Quaternion.Euler(0,yaw,0);
            return actor;
        }

        public static readonly Color32
            Mortar=Color(0x514e54,Stone), Limestone=Color(0xdfc7a4,Stone), Slate=Color(0x495260,Stone),
            Oak=Color(0x653a2a,Timber), Pine=Color(0xad7141,Timber), Tar=Color(0x432831,Timber),
            BrassEdge=Color(0xe4ac59,Brass), Iron=Color(0x424455,9), Ember=Color(0xff9b3a,Glow),
            Red=Color(0xaf3532,Fabric), Flag=Color(0x196269,Fabric), Gilt=Color(0xffcd69,15),
            Sea=Color(0x24616f,7), Glass=Color(0x83bfc5,12), Ivory=Color(0xffedca,11);
        static readonly Color32[] Blocks={
            Color(0xb2aaa0,Stone), Color(0xc2b5a0,Stone), Color(0xaf9e8c,Stone),
            Color(0xa39991,Stone), Color(0x9c9792,Stone), Color(0xb9abab,Stone)
        };
        public static Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);
        public static Transform Bake(Carving c,Transform root,string name,bool shadow=true)
        {
            Mesh mesh=c.Mesh(name);
            mesh.UploadMeshData(true);
            return Art.Surface(root,mesh,Art.Finish("Enamel"),shadow);
        }

        public static BoxCollider Solid(Transform node,Vector3 p,float w,float h,float d)
        {
            var box=node.gameObject.AddComponent<BoxCollider>();
            box.center=p;
            box.size=V(w,h,d);
            return box;
        }

        public static void Block(this Carving c,Vector3 p,float w,float h,float d,Color32 color)
        {
            Vector3 r=Vector3.right*(w*.5f),u=Vector3.up*(h*.5f),f=Vector3.forward*(d*.5f);
            c.Quad(p-r-u+f,p+r-u+f,p+r+u+f,p-r+u+f,color);
            c.Quad(p+r-u-f,p-r-u-f,p-r+u-f,p+r+u-f,color,.91f);
            c.Quad(p-r-u-f,p-r-u+f,p-r+u+f,p-r+u-f,color,.92f);
            c.Quad(p+r-u+f,p+r-u-f,p+r+u-f,p+r+u+f,color,.92f);
            c.Quad(p-r+u+f,p+r+u+f,p+r+u-f,p-r+u-f,color);
            c.Quad(p-r-u-f,p+r-u-f,p+r-u+f,p-r-u+f,color,.67f);
        }

        public static void Ashlar(this Carving c,Vector3 foot,float width,float height,float depth,bool side=false)
        {
            int rows=Max(1,RoundToInt(height/.47f));
            float pitch=height/rows;
            c.Block(foot+Vector3.up*height*.5f,side?depth-.06f:width,height,side?width:depth-.06f,Mortar);
            for(int row=0;row<rows;row++)
            {
                int i=0;
                for(float x=0;x<width-.001f;i++)
                {
                    int hash=(row*17+i*91+row*i*59+RoundToInt(Abs(foot.x+foot.z)*23))%139;
                    float w=Min(width-x,i==0 && row%2==0?.52f:.9f+.24f*(hash%7)/6);
                    if(width-x-w<.3f)w=width-x;
                    float thick=depth+.021f*(hash%5)*.25f;
                    float y=(row+.5f)*pitch,mid=x+(w-width)*.5f;
                    c.Block(foot+(side?V(0,y,mid):V(mid,y,0)),side?thick:w-.018f,
                        pitch-.019f,side?w-.018f:thick,Blocks[hash%Blocks.Length]);
                    x+=w;
                }
            }
        }

        public static void Arch(this Carving c,Vector3 center,float radius,float rim,float depth,bool side=false)
        {
            Vector3 Point(float a)=>center+(side?V(0,Sin(a),Cos(a)):V(Cos(a),Sin(a),0))*(radius+rim*.5f);
            for(int i=0;i<13;i++)
            {
                Vector3 a=Point(i*PI/13),b=Point((i+1)*PI/13);
                c.Beam(a,b,i==6?depth+.055f:depth,i==6?rim+.11f:rim,i==6?Limestone:Blocks[i%5],.014f,
                    (a+b)*.5f-center);
            }
        }

        public static void Ring(this Carving c,Vector3 p,float r,float gauge,Color32 mat,bool vertical=false,int n=20)
        {
            Vector3 Point(float a)=>p+(vertical?V(Cos(a),Sin(a),0):V(Cos(a),0,Sin(a)))*r;
            for(int k=0;k<n;k++)c.Tube(Point(k*2*PI/n),Point((k+1)*2*PI/n),gauge,mat,5);
        }

        public static void Banner(this Carving c,Vector3 p,float s,float face=1)
        {
            Vector3 P(float x,float y,float z=0)=>p+V(x,y,z*face)*s;
            c.Tube(P(-.78f,0,0),P(.78f,0,0),.056f*s,BrassEdge);
            for(int i=-1;i<=1;i+=2)
            {
                c.Quad(P(0,0),P(i*.57f,0),P(i*.57f,-1.84f),P(0,-2.43f,.07f),i<0?Flag:Color(0x204651,Fabric));
                c.Beam(P(i*.55f,0,.04f),P(i*.55f,-1.84f,.04f),.04f*s,.04f*s,Gilt);
                c.Beam(P(i*.55f,-1.84f,.04f),P(0,-2.43f,.095f),.04f*s,.04f*s,Gilt);
                c.Beam(P(0,-1.62f,.115f),P(i*.41f,-1.15f,.115f),.045f*s,.045f*s,Gilt);
                c.Beam(P(i*.41f,-1.15f,.115f),P(0,-.68f,.115f),.045f*s,.045f*s,Gilt);
                c.Triangle(P(i*.36f,-1.75f,.115f),P(0,-1.86f,.115f),P(0,-2.06f,.115f),Red);
            }
            c.Beam(P(0,-.34f,.128f),P(0,-1.48f,.128f),.06f*s,.06f*s,Gilt);
            c.Ring(P(0,-.69f,.142f),.21f*s,.031f*s,Gilt,true,12);
        }

        public static Light Lamp(Transform parent,Vector3 p,Color tint,float intensity,float range)
        {
            var node=Art.Node("Lantern",parent);
            node.localPosition=p;
            Light l=node.gameObject.AddComponent<Light>();
            l.type=LightType.Point;
            l.color=tint;
            l.intensity=intensity;
            l.range=range;
            return l;
        }

        public static void Pane(this Carving c,Vector3 sill,float width,float height)
        {
            float r=width*.5f;
            var midpoint=sill+Vector3.up*height*.5f;
            c.Block(midpoint,width+.24f,height+.22f,.12f,Tar);
            c.Block(midpoint,width,height,.16f,Glass);
            c.Block(sill,width+.5f,.18f,.45f,Limestone);
            c.Block(midpoint,.087f,height,.25f,Oak);
            for(int i=1;i<4;i++)c.Block(sill+Vector3.up*height*i/4,width,.062f,.245f,Oak);
            c.Arch(sill+Vector3.up*height,r,.17f,.28f);
            var origin=sill+Vector3.up*height;
            for(int i=0;i<12;i++)
            {
                float a=i*PI/12,b=(i+1)*PI/12;
                var start=origin+V(Cos(a),Sin(a),0)*r;
                c.Triangle(origin,start,origin+V(Cos(b),Sin(b),0)*r,i%3==0?Gilt:Glass);
                if(i%2==0)c.Tube(origin,start,.032f,Oak,5);
            }
        }
    }
}
