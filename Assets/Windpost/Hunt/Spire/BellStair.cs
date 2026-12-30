using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        void BellStair(Carving hall)
        {
            // Independent headers shorten the two beams at 3.75 m and 7.50 m.
            Slab(hall,-11.095f,8.76f,0,.51f,18.2f,Tar);
            Slab(hall,2.095f,8.76f,0,18.51f,18.2f,Tar);
            Slab(hall,-9,8.76f,-2.745f,3.68f,12.71f,Tar);
            Slab(hall,-9,8.76f,8.195f,3.68f,1.81f,Tar);
            for(int s=-1;s<=1;s+=2)
            {
                var x=-9+s*1.944f;
                hall.Beam(V(x,8.16f,2.895f),V(x,8.16f,7.958f),.263f,.484f,Oak);
                float z=5.45f+s*1.956f;
                hall.Beam(V(-10.966f,8.171f,z),V(-7.016f,8.171f,z),.219f,.451f,Oak);
                var foot=V(-9,.014f+4,4.27f+s*.596f);
                hall.Block(foot+Vector3.right*.614f,1.234f,.019f,.049f,BrassEdge);
            }
            var stairs=Fit("Spire/BellStair",inside,Winding.Foot-Origin);
            var guide=new Carving();
            const int halves=2;
            float[] strips={.729f,.918f,1.132f,1.383f,1.73f};
            for(int j=0;j<Winding.Count*halves;j++)
            {
                float a=(float)j/halves,b=(float)(j+1)/halves;
                for(int i=1;i<strips.Length;i++)
                {
                    float lo=strips[i-1],hi=strips[i];
                    guide.Quad(Winding.Point(a,lo),Winding.Point(a,hi),
                        Winding.Point(b,hi),Winding.Point(b,lo),Oak);
                }
                // Vertical guard on the outer side. Following the stair rather
                // than the ground leaves the east passage underneath accessible.
                var p=Winding.Point(a,1.591f);
                var q=Winding.Point(b,1.591f);
                var h=Vector3.up*2.28f;
                var v=Vector3.down*.066f;
                guide.Quad(p+v,p+h,q+h,q+v,Iron);
                guide.Quad(q+v,q+h,p+h,p+v,Iron);
            }
            var ramp=guide.Mesh("Bell stair • tread walk and parapet");
            stairs.gameObject.AddComponent<MeshOwner>().target=ramp;
            stairs.gameObject.AddComponent<MeshCollider>().sharedMesh=ramp;
            var core=stairs.gameObject.AddComponent<CapsuleCollider>();
            core.radius=.495f;
            core.center=Vector3.up*4.557f;
            core.height=10.163f;
            Lamp(inside,V(-8.69f,6.524f,3.963f),Warm,3.802f,4.103f);
            Lamp(inside,V(-10.477f,9.557f,6.31f),Cool,3.83f,3.68f);
        }

        static Vector3 Entry=>Winding.Foot+V(.61f,0,-1.18f);
        static Vector3 ExitStep=>Winding.Foot+V(.61f,7.7f,1.18f);

        void LightSteps(Hunter h,float t)
        {
            bool climbing=Winding.Track(h.pos,out var arc,.812f);
            bool above=g.State.players[g.Local].pos.y>428;
            var at=above?ExitStep:Entry;
            if(!climbing && (h.pos-at).sqrMagnitude>2.394f)return;
            var step=above?42:0;
            if(climbing)step=Clamp(RoundToInt(arc.step),0,42);
            if(!g.Running || h.AtRest || h.hp<=0 || h.hands>0)return;
            if(climbing && step>0 && step<42)
            {
                g.Prompt=g.T("spire.turn",step);
                return;
            }
            g.Prompt=g.T(above?"spire.below":"spire.above");
            if(g.Combat!=null)
            {
                float age=Repeat(t*.74f,1);
                Vector3 p=at+V(.124f-age*.66f,.103f+.115f*Sin(age*PI),0);
                g.Combat.Glint.Glow(p,.078f,above?Cool:Warm,.65f*Sin(age*PI));
            }
        }
    }
}
