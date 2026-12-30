using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    internal static class Atolls
    {
        internal const int Horn=0,Post=1,Eye=2,Count=3;
        internal static readonly Vector2[] At={new(35,82),new(-61,62),new(-68,-35)};
        internal static readonly string[] Names={"LastWhistle","DeadLetter","TideEye"};
        internal static readonly string[] Titles={"cays.beacon","cays.post","cays.arch"};
        internal static int Bearing(int i)=>i==Horn?180:i==Post?90:0;
        internal static Vector2 Local(Vector2 p,int i)
        {
            var q=p-At[i];
            return i==Horn?-q:i==Post?new Vector2(-q.y,q.x):q;
        }

        internal static Vector3 World(int i,float x,float y,float z)
        {
            var delta=i==Horn?new Vector2(-x,-z):i==Post?new Vector2(z,-x):new Vector2(x,z);
            return (At[i]+delta).Up(y);
        }

        internal static Vector2 Berth(int i)=>World(i,0,0,6.274f).Flat();

        internal static int Near(Vector2 p,float margin=8)
        {
            int i=p.x>0?Horn:p.y>11?Post:Eye;
            var d=p-At[i];
            return Abs(d.x)<=margin && Abs(d.y)<=margin?i:-1;
        }

        // Collision envelopes are read in each landing's local frame. A
        // mast is not seabed and the roof is not a shallow above the arch.
        internal static bool Unsafe(Vector2 p,float beam)
        {
            int i=Near(p);
            if(i<0)return false;
            Vector2 q=Local(p,i);
            if(Footprint.BoxDistance(q-new Vector2(0,2.85f),new Vector2(.912f,1.173f))<beam)return true;
            var half=i==Horn?new Vector2(3.286f,2.86f):i==Post?new Vector2(2.744f,3.23f):new Vector2(3.92f,3.679f);
            float south=i==Eye?.116f:i==Post?.67f:.519f;
            if(Footprint.BoxDistance(q+Vector2.up*south,half)<beam)return true;
            return i==Eye && q.y<3.769f+beam && Abs(q.x)<2.47f+beam;
        }

        // The upper face of each wet tread is also sampled by the footstep,
        // sounding and shoal code. There is no additional pond on these rocks.
        internal static bool Ground(Vector2 p,out float height)
        {
            height=-2.65f;
            int i=Near(p,4.15f);
            if(i<0)return false;
            Vector2 q=Local(p,i);
            float x=Abs(q.x),z=q.y;
            if(x<=.861f && z>=1.60f && z<4 && (i!=Eye || z>=2.8f))
                height=.60f-.21f*(1+FloorToInt((z-1.6f)/.30f));
            else if(i==Eye)
            {
                if(x<=1.246f && z>=-3.76f && z< -1.70f)height=.18f;
                else if(x<=1 && z>=-1.7f && z<2.80f)height=z< -1.30f?-.03f:-.24f;
                else if(x>1.13f && x<3.136f && Abs(z)<1.047f)height=.663f;
                else return false;
            }
            else if(i==Horn && x<1.52f && z>=-.017f && z<=1.602f ||
                    i==Post && x<1.20f && z>=-1.75f && z<=1.602f)height=.60f;
            else if(i==Horn && (q+Vector2.up*.78f).sqrMagnitude<=1.306f)height=.448f;
            else return false;
            return true;
        }

        internal static SeaShelf.Survey Shelf(Vector2 p)
        {
            int i=Near(p,13);
            if(i<0)return new SeaShelf.Survey(-2.65f);
            var q=Local(p,i);
            float grit=PerlinNoise(68+p.x*.51f,17+p.y*.42f);
            float depth=Field.Smooth(9.014f,2.178f,q.magnitude+1.301f*(grit-.5f)+.195f*Sin(q.y*4));
            return new SeaShelf.Survey(-2.65f+depth*(1.047f+.38f*grit),grit*.071f,depth*.31f,grit*.721f*depth);
        }
    }
}
