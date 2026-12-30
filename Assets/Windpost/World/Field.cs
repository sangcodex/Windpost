using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class Crossing
    {
        public Stroke road;
        public int start, end;
        public float half;
        public Vector3[] line;
        public Vector2 Center=>line[line.Length/2].Flat();
    }

    /// <summary>Heights, road costs and deck elevations share one coordinate system.</summary>
    public sealed class Field
    {
        public const int N=225, Count=N*N;
        public const float Step=.375f, Edge=(N-1)*Step*.5f;
        public readonly float[] rock=new float[Count];
        public readonly float[] bed=new float[Count];
        public readonly float[] paths=new float[Count];
        public readonly byte[] finishes=new byte[Count];
        public readonly float[] decks=new float[Count];
        public readonly float[] contact=new float[Count];
        public readonly bool[] solid=new bool[Count];
        public readonly bool[] covered=new bool[Count];
        public readonly bool[] interior=new bool[Count];
        public readonly List<Crossing> spans=new List<Crossing>();
        readonly float[] coverage=new float[Count];
        readonly List<int> marked=new List<int>(2048);
        public readonly Router routes;

        public static float Smooth(float a,float b,float v)
        {
            float t=Clamp01((v-a)/(b-a));
            return t*t*(3-2*t);
        }

        public Field(int seed,int layout)
        {
            float sx=seed%173+.237f, sy=(seed/11)%127+.911f;
            for(int k=0;k<Count;k++)
            {
                Vector2 p=Pos(k);
                float x=p.x, z=p.y, a=Atan2(z,x);
                float n=PerlinNoise(sx+x*.075f,sy+z*.075f)-.5f;
                float f=PerlinNoise(sx+x*.24f,sy+z*.24f)-.5f;
                float margin=28f+2.5f*Sin(a*3+.46f)+2.15f*Cos(a*5.0f-.9f)+1.35f*Sin(a*9)+n*5.7f+f*1.32f-
                             new Vector2(x*.965f,z*1.118f).magnitude;
                float hill=3.54f*Hill(x+15,z-2.4f,7.8f)+3.1f*Hill(x-9,z+17.8f,7.3f)+
                           3.6f*Hill(x+14,z+17,7)+2.0f*Hill(x-19,z-4.8f,4.9f);
                if(layout==1)
                {
                    margin+=2.1f+Sin(z*.25f)*3.6f;
                    hill+=Max(0,Abs(x)-13f)*.59f;
                }
                else if(layout==2)
                {
                    margin=Max(margin-3.55f,9.2f-Vector2.Distance(p,new Vector2(20,14))+n*2,
                                           7.4f-Vector2.Distance(p,new Vector2(-21,-13))+n*2);
                    hill*=1.17f;
                }
                float h=1.17f+n*.41f+f*.13f+.11f*Sin(x*.48f)*Cos(z*.3f)+hill;
                float shore=Lerp(-2.65f,.43f,Smooth(-3.8f,1.16f,margin));
                rock[k]=Lerp(shore,h,Smooth(.46f,4.6f,margin));
            }
            routes=new Router(this);
        }

        static float Hill(float x,float z,float scale)=>Exp(-(x*x+z*z)/(scale*scale));

        public static Vector2 Pos(int k)=>new Vector2((k%N)*Step-Edge,(k/N)*Step-Edge);
        static int Coord(float v)=>Clamp(RoundToInt((v+Edge)/Step),0,N-1);
        public static int Index(Vector2 p)=>Coord(p.y)*N+Coord(p.x);
        public static bool Inside(Vector2 p)=>Max(Abs(p.x),Abs(p.y))<Edge-1.5f;

        public static float Sample(float[] map, Vector2 p)
        {
            float x=Clamp((p.x+Edge)/Step,0,N-1.01f),y=Clamp((p.y+Edge)/Step,0,N-1.01f);
            int i=(int)x+N*(int)y;
            float u=x-(int)x, v=y-(int)y;
            if(u+v<=1f) return map[i]+u*(map[i+1]-map[i])+v*(map[i+N]-map[i]);
            return map[i+N+1]+(1-u)*(map[i+N]-map[i+N+1])+(1-v)*(map[i+1]-map[i+N+1]);
        }
        // An expedition can extend the playable sea without changing any
        // authored town indices, road costs, or archived foundation heights.
        internal Func<Vector2,float> Seabed;
        public float Ground(Vector2 p)=>Seabed!=null && (Abs(p.x)>Edge || Abs(p.y)>Edge)?Seabed(p):Sample(bed,p);
        public float Height(Vector2 p)=>Max(Ground(p),decks[Index(p)]);
        public Vector3 Place(Vector2 p,float add=0)=>p.Up(Height(p)+add);
        public bool CanWalk(Vector2 p)=>Inside(p) && !solid[Index(p)];
        public bool OnPath(Vector2 p)=>paths[Index(p)]>.35f;
        public bool OnBridge(Vector2 p)=>decks[Index(p)]>.02f;
        public Vector2 Nearest(Vector2 p)=>routes.Nearest(p);
        public Vector2[] Route(Vector2 a,Vector2 b)=>routes.Path(a,b);

        public void Build(Plan map)
        {
            Array.Copy(rock,bed,Count);
            Array.Clear(paths,0,Count);
            Array.Clear(decks,0,Count);
            Array.Clear(finishes,0,Count);
            spans.Clear();
            foreach(var s in map.strokes) if(s.Sculpt) Paint(s);
            foreach(var o in map.lots) if(o.kind.House()) Pad(o);
            foreach(var s in map.strokes) if(s.Water) Paint(s);
            foreach(var s in map.strokes)
            {
                if(s.ink!=Ink.Path) continue;
                Paint(s);
                Trace(s);
            }
            Occupy(map);
        }

        void Paint(Stroke s)
        {
            float inner=s.width*(s.Sculpt?.195f:s.Water?.31f:.36f);
            float outer=s.width*.5f+(s.Water?1.6f:s.Sculpt?1.32f:.43f);
            foreach(var p in s.points)
            {
                int xa=Coord(p.x-outer),xb=Coord(p.x+outer),ya=Coord(p.y-outer),yb=Coord(p.y+outer);
                for(int z=ya;z<=yb;z++)
                for(int x=xa;x<=xb;x++)
                {
                    int i=z*N+x;
                    float d=(Pos(i)-p).sqrMagnitude;
                    if(d>=outer*outer)continue;
                    float a=1f-Smooth(inner,outer,Sqrt(d));
                    if(a<=coverage[i]) continue;
                    if(coverage[i]==0)marked.Add(i);
                    coverage[i]=a;
                }
            }
            foreach(int i in marked)
            {
                float weight=coverage[i];
                coverage[i]=0;
                switch(s.ink)
                {
                    case Ink.Path:
                        if(weight>=paths[i])
                        {
                            paths[i]=weight;
                            finishes[i]=(byte)s.style;
                        }
                        break;
                    case Ink.Stream: case Ink.Pond:
                        bed[i]=Min(bed[i],Lerp(bed[i],-.84f,weight)); break;
                    default:
                        bed[i]=Clamp(bed[i]+weight*(s.ink==Ink.Raise?.86f:-.86f),-2.85f,9.4f); break;
                }
            }
            marked.Clear();
        }

        void Pad(Lot o)
        {
            float r=o.Radius+4.55f;
            float level=Ground(o.at);
            int xa=Coord(o.at.x-r),xb=Coord(o.at.x+r),za=Coord(o.at.y-r),zb=Coord(o.at.y+r);
            for(int z=za;z<=zb;z++)
            for(int x=xa;x<=xb;x++)
            {
                int i=z*N+x;
                float d=Footprint.BoxDistance((Pos(i)-o.at).Turn(-o.yaw),o.size*.5f);
                if(d<=4.4f) bed[i]=Lerp(level,bed[i],Smooth(.62f,4.38f,d));
            }
        }

        void Trace(Stroke road)
        {
            var pts=road.points;
            int i=0;
            while(i<pts.Length)
            {
                if(Ground(pts[i])>.18f) { i++;continue; }
                int low=i;
                while(i<pts.Length && Ground(pts[i])<.36f)i++;
                if(low==0 || i==pts.Length) continue;
                int left=Max(0,low-7),right=Min(pts.Length-1,i+6);
                if(Ground(pts[left])<.13f || Ground(pts[right])<.13f) continue;
                var span=new Crossing { road=road,start=left,end=right,half=Clamp(road.width*.5f,1.03f,1.8f) };
                int n=right-left;
                var profile=new Vector2[n+1];
                Array.Copy(pts,left,profile,0,n+1);
                for(int j=0;j<4;j++)
                {
                    Vector2 prev=profile[0];
                    for(int s=1;s<n;s++)
                    {
                        var temp=profile[s];
                        profile[s]=(prev+2*temp+profile[s+1])*.25f;
                        prev=temp;
                    }
                }
                float ya=Ground(profile[0]),yb=Ground(profile[n]),h=Clamp(.023f*n,.23f,.78f);
                span.line=new Vector3[n+1];
                for(int s=0;s<=n;s++)
                {
                    float t=s/(float)n;
                    Vector2 p=profile[s];
                    float deck=Max(Ground(p),Lerp(ya,yb,t)+Sin(PI*t)*h)+.037f;
                    span.line[s]=p.Up(deck);
                    Vector2 tangent=(profile[Min(n,s+1)]-profile[Max(0,s-1)]).normalized;
                    int edges=CeilToInt((span.half-.22f)/.12f);
                    for(int j=-edges;j<=edges;j++)
                    {
                        int k=Index(p+tangent.Side()*(j*.12f));
                        decks[k]=deck;
                    }
                }
                spans.Add(span);
                i=right+1;
            }
        }

        public float LotBase(Lot o)
        {
            if(o.kind==Kind.Waterwheel) return 0;
            if(o.kind==Kind.Dock) return Max(.19f,Ground(o.at-o.Forward*(o.size.y*.5f)))+.045f;
            return Ground(o.at);
        }

        public void Occupy(Plan map)
        {
            Array.Clear(solid,0,Count);
            Array.Clear(contact,0,Count);
            Array.Clear(covered,0,Count);
            Array.Clear(interior,0,Count);
            foreach(var o in map.lots)
            {
                o.altitude=LotBase(o);
                if(o.kind!=Kind.Dock && o.kind!=Kind.Waterwheel && o.altitude<.06f) continue;
                float r=o.Radius+1.15f;
                int xa=Coord(o.at.x-r),xb=Coord(o.at.x+r),za=Coord(o.at.y-r),zb=Coord(o.at.y+r);
                bool soft=o.kind.Soft();
                float shadeRadius=soft?.36f:o.kind.Tree()?1.25f:.73f;
                for(int z=za;z<=zb;z++)
                for(int x=xa;x<=xb;x++)
                {
                    int k=z*N+x;
                    float d=o.Distance(Pos(k));
                    if(o.kind==Kind.Dock)
                    {
                        if(d<-.08f) decks[k]=o.altitude;
                        continue;
                    }
                    if(!soft && d<.275f)solid[k]=true;
                    if(!soft && d<.08f)covered[k]=true;
                    if(o.kind.House() && d<.17f)interior[k]=true;
                    contact[k]=Max(contact[k],(1-Smooth(-.18f,shadeRadius,d))*(soft?.28f:1f));
                }
            }
            for(int k=0;k<Count;k++)
            {
                if(k<N || k>=Count-N || k%N==0 || k%N==N-1){solid[k]=true;continue;}
                if(decks[k]>.01f) continue;
                float dx=bed[k+1]-bed[k-1],dz=bed[k+N]-bed[k-N];
                if(bed[k]<.156f || dx*dx+dz*dz>.755f)solid[k]=true;
            }
        }

        public string Validate(Lot o,Plan map)
        {
            if(!Inside(o.at)) return "bounds";
            if(o.kind==Kind.Waterwheel)
            {
                if(Ground(o.at)>.03f || Ground(o.at-o.Forward*1.6f)<.05f)return "wheel_hint";
            }
            else if(o.kind==Kind.Dock)
            {
                if(Ground(o.at-o.Forward*(o.size.y*.5f))<.24f || Ground(o.at+o.Forward*(o.size.y*.5f))>.05f) return "dock_hint";
            }
            else if(Ground(o.at)<.18f || OnBridge(o.at))return "blocked";
            if(o.kind.House())
            {
                for(int i=0;i<8;i++)
                {
                    float angle=i*PI*.25f;
                    Vector2 d=new Vector2(Sign(Cos(angle))*Round(Abs(Cos(angle))*1.15f),Sign(Sin(angle))*Round(Abs(Sin(angle))*1.15f));
                    var p=o.at+(o.size*d*.5f).Turn(o.yaw);
                    if(!Inside(p) || Ground(p)<.13f || Abs(Ground(p)-Ground(o.at))>2.92f) return "slope";
                }
                foreach(var s in map.strokes)
                {
                    if(!s.Water)continue;
                    foreach(var p in s.points) if(o.Distance(p)<s.width*.5f+.23f) return "blocked";
                }
            }
            else if(o.kind==Kind.Bench || o.kind==Kind.Well || o.kind.Soft())
            {
                float span=o.size.x*.46f;
                for(int sign=-1;sign<=1;sign+=2)
                {
                    Vector2 p=o.at+(Vector2.right*span*sign).Turn(o.yaw);
                    if(Abs(Ground(p)-Ground(o.at))>.38f)return "slope";
                }
            }
            foreach(Lot other in map.lots)
            {
                if(other.id==o.id || (other.kind.Soft() && !o.kind.Soft()) || other.altitude<0)continue;
                float margin=other.kind==Kind.Fence && o.kind==Kind.Fence?-.012f:o.kind.House()&&other.kind.House()?.75f:.065f;
                if(o.Overlaps(other,margin))return "blocked";
            }
            return "";
        }
    }
}
