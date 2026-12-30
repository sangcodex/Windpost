using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    internal sealed partial class HuntWilds
    {
        void Place(Repair k,float x,float z,float yaw,float radius)
        {
            var s=sites[(int)k]=new Worksite {type=k,radius=radius,lift=1.21f,origin=Art.Node(k.ToString(),g.Root)};
            var root=s.origin;
            root.SetPositionAndRotation(g.World.field.Place(new Vector2(x,z)),Quaternion.Euler(0,yaw,0));
            s.cover=Art.Node("Obstacle",root);
            var c=new Carving();
            var cut=new Carving();
            switch(k)
            {
                case Repair.Driftwood:
                    Art.Model("Seafolk/TradeCrate",s.cover);
                    var top=Art.Model("Seafolk/TradeCrate",s.cover);
                    top.localPosition=V(-.09f,.488f,.035f);
                    top.localRotation=Quaternion.Euler(0,17,0);
                    s.target=Solid(s.cover,V(-.03f,.5f,0),.94f,1,.77f);
                    for(int j=-1;j<=1;j++)
                    {
                        c.Beam(V(-.41f,.091f,j*.17f),V(.45f,.126f,j*.17f),.122f,.12f,Pine,.013f);
                        c.Tube(V(j*.26f,.133f,.272f),V(j*.26f,.133f,-.272f),.032f,BrassEdge);
                    }
                    s.cargo=Bake(c,root,"Salt stained planks");
                    return;
                case Repair.Breaker:
                    Ruin(c,cut,s);
                    break;
                case Repair.Rigging:
                    Crane(c,cut,s);
                    break;
                case Repair.Powder:
                    for(int side=-1;side<=1;side+=2)
                    {
                        var end=V(.64f*side,1.13f,0);
                        cut.Beam(V(.81f*side,-.13f,0),end,.19f,.81f,Tar,.019f);
                        cut.Tube(end+V(0,0,-.44f),end+V(0,0,.44f),.074f,Iron);
                        for(int j=0;j<4;j++)cut.Beam(V(-.73f,j*.29f,side*.395f),
                            V(.73f,j*.29f+.16f,side*.395f),.221f,.102f,j%2==0?Oak:Pine,.014f);
                    }
                    for(int j=0;j<4;j++)
                        cut.Beam(V(-.68f,1.11f,j*.21f-.31f),V(.68f,1.11f,j*.21f-.31f),.196f,.14f,Oak);
                    cut.Ring(V(0,.66f,.473f),.21f,.041f,BrassEdge,true);
                    for(int i=0;i<11;i++)
                    {
                        var point=FusePoint(i/11f);
                        cut.Tube(point,FusePoint((i+1)/11f),.039f,i%2==0?Red:Gilt);
                    }
                    s.target=Solid(s.cover,V(0,.54f,0),1.59f,1.21f,1.04f);
                    break;
                case Repair.Barricade:
                    for(int side=-1;side<=1;side+=2)
                    {
                        var foot=V(side*.985f,0,0);
                        cut.Beam(foot-Vector3.up*.27f,foot+Vector3.up*1.23f,.165f,.22f,Oak,.015f);
                        cut.Ring(foot+Vector3.up*1.11f,.141f,.029f,BrassEdge);
                        cut.Beam(V(-1.13f,.689f+side*.28f,-.12f),V(1.13f,.689f+side*.28f,-.12f),.156f,.11f,Pine);
                        cut.Beam(V(-.92f,.62f+side*.4f,.06f),V(.92f,.62f-side*.4f,.06f),.128f,.1f,Red);
                        c.Block(foot,.35f,.32f,.36f,Slate);
                    }
                    s.target=Solid(s.cover,V(0,.55f,0),2.19f,1.1f,.288f);
                    Bake(c,root,"Footings");
                    Bake(cut,s.cover,"Pilots' stop");
                    return;
                case Repair.Chimes:
                    for(int side=-1;side<=1;side+=2)
                    {
                        var end=V(.51f*side,1.98f,0);
                        c.Beam(V(.53f*side,-.08f,0),end,.13f,.14f,Oak,.009f);
                        c.Tube(end,end+Vector3.up*.119f,.105f,BrassEdge);
                    }
                    c.Beam(V(-.66f,1.93f,0),V(.66f,1.93f,0),.17f,.19f,Pine);
                    c.Beam(V(-.63f,.48f,0),V(.63f,.48f,0),.11f,.13f,Pine);
                    for(int n=0;n<5;n++)
                    {
                        float u=(n-2)*.163f;
                        var a=V(u,1.81f,0);
                        var b=V(u,1.51f,0);
                        var end=V(u,.79f+.108f*Abs(n-2),0);
                        cut.Tube(a,b,.01f,Oak);
                        cut.Tube(b,end,.05f,n%2==0?Glass:Sea);
                        cut.Tube(end,end+Vector3.up*.046f,.061f,Gilt);
                    }
                    Bake(c,root,"Chime stand");
                    s.target=Solid(root,V(0,.94f,0),1.12f,2,.22f);
                    s.detail=Bake(cut,s.cover,"Fisher's chimes");
                    s.lift=2.16f;
                    return;
                case Repair.Treasury:
                    c.Ashlar(V(0,-.116f,-.46f),2.05f,2.417f,.45f);
                    for(int i=-1;i<=1;i+=2)
                    {
                        c.Ashlar(V(.977f*i,-.12f,.01f),.98f,2.43f,.33f,true);
                        Solid(root,V(.969f*i,1.09f,0),.33f,2.4f,1.074f);
                    }
                    c.Ashlar(V(0,2.177f,0),2.46f,.25f,1.25f);
                    c.Arch(V(0,1.21f,.51f),.87f,.18f,.18f);
                    cut.Block(V(0,1,.29f),1.6f,2.1f,.17f,Sea);
                    for(int i=0;i<5;i++)
                    {
                        var start=V(.22f*(i-2),1.569f,.39f);
                        cut.Tube(start,start-Vector3.up*(.35f+.134f*(2-Abs(i-2))),.044f,BrassEdge);
                    }
                    cut.Ring(V(0,1.25f,.461f),.61f,.035f,Gilt,true);
                    s.target=Solid(s.cover,V(0,1,.322f),1.6f,2.18f,.21f);
                    Solid(root,V(0,1.1f,-.48f),2,2.34f,.45f);
                    s.lift=2.46f;
                    break;
            }
            if(k!=Repair.Powder)Bake(c,root,"Quayside frame");
            Bake(cut,s.cover,"Weathered cover");
            s.cargo=Art.Model("TrailKit/Strongbox",root);
            s.cargo.localPosition=root.InverseTransformPoint(s.Pickup);
            if(k==Repair.Treasury)s.cargo.localScale=Vector3.one*.69f;
            if(k==Repair.Rigging)s.cargo.localPosition=V(0,2.08f,0);
            s.lid=Art.Find(s.cargo,"Lid");
        }

        static Vector3 FusePoint(float u)=>V(.13f*Sin(u*6.28f),.391f+u*.76f,.518f);

        static void Ruin(Carving c,Carving panel,Worksite s)
        {
            var root=s.origin;
            c.Ashlar(V(0,-.62f,-1.73f),3.68f,2.8f,.37f);
            c.Ashlar(V(0,2.25f,-.88f),3.84f,.237f,2.379f);
            Solid(root,V(0,1,-1.73f),3.68f,2.84f,.37f);
            Solid(root,V(0,2.31f,-.88f),3.84f,.27f,2.36f);
            for(int i=-1;i<=1;i+=2)
            {
                var foot=V(1.513f*i,-.55f,-.77f);
                c.Ashlar(foot,1.78f,2.887f,.64f,true);
                Solid(root,foot+Vector3.up*1.44f,.64f,2.89f,1.81f);
                c.Block(V(1.492f*i,2.38f,0),.83f,.23f,.64f,Slate);
                for(int n=0;n<4;n++)c.Block(V(1.491f*i,.264f+n*.53f,.15f),.31f,.17f,.083f,Iron);
            }
            c.Arch(V(0,1.165f,.22f),1.139f,.259f,.338f);
            panel.Ashlar(V(0,-.22f,0),2.38f,2.457f,.36f);
            s.target=Solid(s.cover,V(0,1,0),2.41f,2.41f,.354f);
            s.lift=2.76f;
            for(int j=0;j<3;j++)
            {
                Vector3 at=V(0,1.071f,.205f);
                Vector3 shift=j==0?V(-.263f,.262f,0):j==1?V(.235f,.133f,0):V(.17f,-.239f,0);
                for(int k=0;k<4;k++)
                {
                    Vector3 next=at+shift+V(.126f*(k%2==0?-1:1),0,0);
                    panel.Tube(at,next,.038f,Mortar);
                    panel.Tube(at+Vector3.forward*.02f,next+Vector3.forward*.02f,.01f,Gilt);
                    at=next;
                }
            }
        }

        static void Crane(Carving c,Carving rope,Worksite s)
        {
            for(int side=-1;side<=1;side+=2)
            {
                float x=side*1.79f;
                c.Beam(V(x,-.31f,0),V(x,4.36f,0),.216f,.24f,Oak,.018f);
                c.Block(V(x,.156f,0),.52f,.41f,.82f,Slate);
                c.Beam(V(x,3.14f,0),V(side*.81f,4.203f,0),.115f,.144f,Pine);
                for(int i=0;i<4;i++)c.Block(V(x,1.07f+i,0),.244f,.094f,.26f,BrassEdge);
                Solid(s.origin,V(x,2.02f,0),.262f,4.71f,.286f);
                for(int z=-1;z<=1;z+=2)
                    rope.Tube(V(side*.44f,2.15f,z*.29f),V(0,2.972f,0),.022f,Pine);
            }
            c.Beam(V(-2.1f,4.29f,0),V(2.1f,4.29f,0),.262f,.29f,Pine,.021f);
            c.Tube(V(0,4.046f,-.177f),V(0,4.046f,.177f),.213f,Iron);
            c.Ring(V(0,4.046f,.186f),.168f,.026f,Gilt,true);
            Solid(s.origin,V(0,4.28f,0),4.2f,.294f,.26f);
            rope.Tube(V(0,2.816f,0),V(0,4,0),.039f,Pine);
            rope.Tube(V(0,3.211f,0),V(0,3.611f,0),.071f,Red);
            rope.Ring(V(0,3.41f,0),.149f,.029f,Gilt,true);
            s.target=Solid(s.cover,V(0,3.425f,0),.31f,1.131f,.312f);
            s.lift=4.56f;
        }
    }
}
