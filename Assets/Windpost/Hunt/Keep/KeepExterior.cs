using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Transform bell,wind,doorL,doorR;

        void Fortress()
        {
            outside=Art.Node("Tidemark • bell guard",root);
            outside.position=V(0,1.2f,-6);
            var c=new Carving();
            Solid(outside,V(0,4,-2.22f),22.4f,9,13.36f);
            Solid(outside,V(0,5.79f,6.678f),22.4f,5.418f,4.444f);
            foreach(int s in new[]{-1,1})
            {
                Solid(outside,V(s*6.318f,1.286f,6.69f),9.764f,3.682f,4.46f);
                Elevation(c,null,s,true);
                c.Ashlar(V(s*10.94f,-.45f,0),17.6f,8.55f,.48f,true);
                c.Block(V(s*6.45f,.31f,8.71f),9.58f,.64f,.65f,Slate);
                c.Block(V(s*7.45f,4.18f,8.71f),6.95f,.24f,.76f,Limestone);
                c.Block(V(s*6.45f,7.98f,8.71f),9.6f,.27f,.88f,Oak);
                for(int j=0;j<2;j++)
                {
                    Tower(c,outside,V(s*10.25f,0,j==0?7.4f:-7.4f),j==0?9.1f:10.9f);
                }
                c.Banner(V(s*5.07f,6.78f,9.16f),1.55f);
                for(int j=0;j<7;j++)c.Block(V(s*1.71f,.23f+j*.46f,8.96f),.45f,.44f,.68f,Limestone);
                c.Block(V(s*1.72f,3.16f,8.95f),.69f,.27f,.84f,Slate);
                c.Block(V(s*1.97f,1.96f,9.32f),.13f,.62f,.34f,Oak);
                c.Tube(V(s*1.97f,2.02f,9.52f),V(s*1.97f,2.51f,9.52f),.155f,Ember);
                for(int j=0;j<2;j++)c.Block(V(s*1.97f,2.02f+.49f*j,9.52f),.39f,.095f,.39f,BrassEdge);
                for(int j=0;j<12;j++)c.Block(V(s*(.5f+.94f*j),8.29f,8.92f),.49f,.58f,.64f,Limestone);
            }
            c.Block(V(0,-.066f,8.981f),3.12f,.168f,.837f,Limestone);
            c.Block(V(0,.024f,9.151f),2.362f,.026f,.439f,Red);
            c.Arch(V(0,3.13f,9.0f),1.51f,.45f,.62f);
            for(int j=0;j<20;j++)
            {
                float a=j*PI/20,b=(j+1)*PI/20;
                c.Triangle(V(0,3.13f,9.04f),V(Cos(a)*1.52f,3.13f+Sin(a)*1.52f,9.04f),
                    V(Cos(b)*1.52f,3.13f+Sin(b)*1.52f,9.04f),Tar);
            }
            Grille(c);
            c.Pane(V(0,5.56f,8.97f),1.45f,1.44f);
            for(int j=-1;j<=1;j+=2)
            {
                Vector3 a=V(-11.42f,8,j*9),b=V(-11.42f,11.1f,0),span=V(22.84f,0,0);
                c.Quad(a,a+span,b+span,b,Sea);
                for(int i=1;i<=9;i++)
                {
                    var p=Vector3.Lerp(a,b,i*.1f);
                    c.Beam(p,p+span,.125f,.095f,Carving.Color(0x387886,7));
                }
                c.Triangle(V(11.39f*j,8,-9),V(11.39f*j,11.1f,0),V(11.39f*j,8,9),Slate);
            }
            c.Beam(V(-11.42f,11.1f,0),V(11.42f,11.1f,0),.31f,.27f,BrassEdge);
            c.Ashlar(V(0,8,6),4.46f,3.6f,4.46f);
            c.Block(V(0,11.52f,6),5,.36f,5,Limestone);
            PrepareChimes();
            Bake(c,outside,"The two lights • salt weathered walls");
            foreach(var renderer in outside.GetComponentsInChildren<MeshRenderer>(true))
                renderer.gameObject.layer=Ramparts;
            doorL=Door(outside,-1);
            doorR=Door(outside,1);
        }

        static Transform Door(Transform outside,int sign)
        {
            var c=new Carving();
            for(int i=0;i<6;i++)c.Block(V(-sign*(.125f+i*.25f),1.56f,0),.237f,3.12f,.13f,
                i%2==0?Oak:Pine);
            for(int s=-1;s<=1;s+=2)
            {
                for(int i=0;i<3;i++)
                {
                    c.Block(V(-sign*.74f,.32f+i*1.21f,s*.082f),1.47f,.14f,.059f,Iron);
                    for(int j=0;j<5;j++)
                    {
                        var bolt=V(-sign*(.127f+j*.299f),.32f+i*1.21f,s*.103f);
                        c.Tube(bolt,bolt+V(0,0,s*.03f),.036f,BrassEdge,6);
                    }
                }
                c.Ring(V(-sign*1.29f,1.38f,s*.132f),.135f,.034f,BrassEdge,true,12);
                c.Tube(V(-sign*1.29f,1.506f,s*.053f),V(-sign*1.29f,1.506f,s*.158f),.051f,Gilt);
            }
            var leaf=Bake(c,outside,"Oak leaf");
            leaf.localPosition=V(sign*1.51f,0,9.095f);
            Solid(leaf,V(-sign*.751f,1.536f,0),1.501f,3.075f,.161f);
            return leaf;
        }

        static void Tower(Carving c,Transform outside,Vector3 p,float h)
        {
            var cap=outside.gameObject.AddComponent<CapsuleCollider>();
            cap.center=p+Vector3.up*h*.5f;
            cap.height=h+3.5f;
            cap.radius=1.98f;
            c.Tube(p-Vector3.up*.46f,p+Vector3.up*h,1.96f,Slate,16);
            for(int row=0;row<18;row++)
            {
                float angle=row%2==0?0:PI/16;
                for(int j=0;j<16;j++)
                {
                    float a=angle+j*PI/8;
                    Vector3 At(float r)=>p+V(Cos(r)*2.02f,h*(row+.5f)/18,Sin(r)*2.02f);
                    c.Beam(At(a),At(a+.387f),.14f,h/18-.024f,(row+j)%7==0?Slate:Mortar,.018f);
                }
            }
            foreach(float y in new[]{.36f,h*.45f,h-.26f,h+.01f})c.Ring(p+Vector3.up*y,2.08f,.13f,Limestone,false,16);
            if(p.x<0 && p.z>0)return;
            for(int j=0;j<8;j++)
            {
                var a=Quaternion.Euler(0,j*45,0);
                Vector3 top=p+V(0,h,0);
                c.Beam(top+a*V(-.5f,.35f,1.97f),top+a*V(.5f,.35f,1.97f),.38f,.72f,Limestone);
                c.Beam(top+a*V(0,-3.23f,2.1f),top+a*V(0,-1.49f,2.1f),.11f,.36f,Glass,.01f,a*Vector3.right);
                c.Triangle(top+a*V(-.96f,.24f,2.29f),top+a*V(.96f,.24f,2.29f),top+V(0,4.8f,0),Sea);
                c.Beam(top+a*V(-.96f,.24f,2.29f),top+V(0,4.8f,0),.075f,.075f,BrassEdge);
            }
            c.Tube(p+V(0,h+4.41f,0),p+V(0,h+5.17f,0),.125f,BrassEdge);
        }
    }
}
