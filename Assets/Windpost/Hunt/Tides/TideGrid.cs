using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Each cell holds one square metre. A wall occupies an edge, never a volume.
    sealed partial class TideGrid
    {
        public const int N=(int)Field.Edge*2, Count=N*N;
        public const float Step=.125f, High=.39f, Period=96;
        const float Shore=.0015f, Deep=-.74f;
        const int Rim=N/2, MaxPass=6;
        readonly float[] ground=new float[Count], crest=new float[Count*2], gap=new float[Count*2];
        readonly float[] delta=new float[Count],builtHeight=new float[Count*2];
        readonly int[] surfaceMm=new int[Count],sillMm=new int[Count*2],wetAtMm=new int[Count];
        readonly bool[] boundary=new bool[Count], reserved=new bool[Count], gate=new bool[Count*2];
        readonly int[] queue=new int[Count], basin=new int[Count], active=new int[Count];
        readonly byte[] data=new byte[3*Count];
        readonly int[] neighbors={-1,1,-N,N};
        int cells;
        public readonly float[] level=new float[Count];
        public readonly List<int> pools=new List<int>();
        public float Sea {get; private set;}
        public float Ceiling {get; private set;}
        public int Area{get; private set;}
        public int Largest{get; private set;}=-1;
        public int LockArea{get; private set;}
        public int LockBasin{get; private set;}=-1;
        public int MovingCells=>cells;
        public static int Index(Vector2 p)=>Clamp(FloorToInt(p.x)+Rim,0,N-1)+N*Clamp(FloorToInt(p.y)+Rim,0,N-1);
        public static Vector2 At(int k)=>new Vector2(k%N-Rim+.5f,k/N-Rim+.5f);
        public static float Ocean(float clock)=>High*Cos(clock*PI*2/Period);
        public float Level(Vector2 p)=>VisibleLevel(Index(p));
        public float VisibleLevel(int k)=>!WetCell(k)?Min(Sea,ground[k]-.15f):level[k];
        bool WetCell(int k)=>surfaceMm[k]>=wetAtMm[k];
        public bool Inside(Vector2 p)=>basin[Index(p)]>1;
        public int Basin(Vector2 p)=>basin[Index(p)];
        public float Depth(Vector2 p)=>level[Index(p)]-ground[Index(p)];
        public TideGrid(Func<Vector2,float> elevation,TideState state)
        {
            Sea=state.storm.Surface(state.clock);
            for(int i=0;i<Count;i++)
            {
                ground[i]=elevation(At(i));
                wetAtMm[i]=CeilToInt((ground[i]+Shore)*1000);
                level[i]=ground[i];
            }
            // Seed only water connected at creation, never on later edits.
            Flood(true);
            for(int i=0;i<Count;i++)if(boundary[i])level[i]=Sea;
            if(!string.IsNullOrEmpty(state.levels))Read(state);
            Rebuild(state);
        }

        static bool Border(int i)=>i<N || i>=Count-N || i%N==0 || i%N==N-1;
        static int Edge(int i,int j)=>Min(i,j)+(Abs(i-j)==1?0:Count);

        // Only broad, unobstructed water reaching the map edge is a tidal reservoir.
        void Flood(bool initial)
        {
            Array.Clear(boundary,0,Count);
            int head=0, tail=0;
            for(int i=0;i<Count;i++)if(Border(i))Visit(i);
            while(head<tail)
            {
                int i=queue[head++];
                if(i%N>0)Visit(i-1);
                if(i%N<N-1)Visit(i+1);
                if(i>=N)Visit(i-N);
                if(i<Count-N)Visit(i+N);
            }
            void Visit(int k)
            {
                if(boundary[k] || ground[k]>=(initial?Sea:Deep) || (!initial && reserved[k]))return;
                boundary[k]=true;
                queue[tail++]=k;
            }
        }

        public void Rebuild(TideState state)
        {
            // A closed pond can hold the crest long after the tide has fallen.
            Ceiling=state.storm.serial>0?StormWatch.Limit:High;
            Array.Fill(crest,float.NegativeInfinity);
            Array.Fill(sillMm,int.MinValue);
            Array.Fill(builtHeight,float.NegativeInfinity);
            Array.Clear(gap,0,gap.Length);
            Array.Clear(reserved,0,Count);
            Array.Clear(gate,0,gate.Length);
            foreach(var w in state.works)
                if(w.Barrier)Raster(w);
            Flood(false);
            cells=0;
            for(int i=N+1;i<Count-N-1;i++)
                if(!Border(i) && !boundary[i] && ground[i]<Ceiling+.01f)active[cells++]=i;
            Detect();
        }

        // Reuse the exact edge traversal to find a sluice facing the largest retained body.
        public Wharf Winch(TideState state,Vector2 position,bool continuing)
        {
            Wharf best=null;
            float lowest=float.PositiveInfinity;
            foreach(var w in state.works)
            {
                if(!w.Sluice)continue;
                if(continuing && w.id==state.winch)return w;
                float score=w.Distance(position);
                if(LockBasin>=0 && !Raster(w,basin[LockBasin]))score+=500;
                if(score<lowest){lowest=score;best=w;}
            }
            return best;
        }

        internal bool SetOpenings(TideState state)
        {
            // Between solver ticks a moving gate can cross a surface. Rebuild
            // connectivity only when an edge changes its hydraulic behaviour.
            bool changed=false;
            foreach(var w in state.works)if(w.Sluice)changed|=Raster(w,0,true);
            return changed;
        }

        bool Raster(Wharf w,int inspect=0,bool motion=false)
        {
            bool adjacent=false;
            Vector2 a=w.Axis,b=w.Forward;
            int start=Index(w.at-Vector2.one*4), end=Index(w.at+Vector2.one*4);
            for(int y=start/N;y<=end/N;y++)
            for(int x=start%N;x<=end%N;x++)
            {
                int i=y*N+x;
                // Use the same submillimetre tie-break on every segment. A line through
                // cell centres must cut one bank, never isolate a fictitious third pool.
                Vector2 p=At(i)-w.at+new Vector2(.000419f,.000731f);
                if(inspect==0 && p.sqrMagnitude<=16)reserved[i]=true;
                if(x<N-1)Test(i,i+1,p,Vector2.right);
                if(y<N-1)Test(i,i+N,p,Vector2.up);
            }
            return adjacent;
            void Test(int i,int j,Vector2 p,Vector2 d)
            {
                float denom=Vector2.Dot(d,b);
                if(Abs(denom)<.0001f)return;
                float t=-Vector2.Dot(p,b)/denom;
                if(t<0 || t>=1 || Abs(Vector2.Dot(p+t*d,a))>2.000006f)return;
                if(inspect!=0){adjacent|=basin[i]==inspect || basin[j]==inspect;return;}
                int k=Edge(i,j);
                if(w.Crest<builtHeight[k])return;
                bool surface=motion && Pass(k,i,j,false);
                bool water=motion && Pass(k,i,j,true);
                builtHeight[k]=w.Crest;
                crest[k]=w.Sill;
                sillMm[k]=RoundToInt(crest[k]*1000);
                // Downward weir gates release only the head above the blade. Rising
                // chain gates draw from the bed, with a dry sill if buried in sand.
                float bed=Max(ground[i],ground[j]);
                float top=bed<High?High:Ceiling;
                gap[k]=w.type==Works.ChainGate && bed<top?InverseLerp(bed,top,w.Lip):0;
                gate[k]=w.Sluice;
                if(motion)adjacent|=surface!=Pass(k,i,j,false) || water!=Pass(k,i,j,true);
            }
        }

        public void Advance(TideState state)
        {
            state.clock=Repeat(state.clock+Step,Period);
            state.storm.Advance();
            Sea=state.storm.Surface(state.clock);
            foreach(var part in state.works)if(part.type==Works.TidePump)DrawOff(part);
            for(int i=0;i<Count;i++)
                if(boundary[i])level[i]=MoveTowards(level[i],Sea,.03125f);
            // Jacobi flux is bounded below 1/4 of the donor head for each of four edges.
            for(int pass=0;pass<MaxPass;pass++)
            {
                for(int j=0;j<cells;j++)
                {
                    int i=active[j];
                    float h=level[i];
                    delta[i]=Flux(i,i-1,i-1,h)+Flux(i,i+1,i,h)
                        +Flux(i,i-N,i-N+Count,h)+Flux(i,i+N,i+Count,h);
                }
                for(int j=0;j<cells;j++)level[active[j]]+=delta[active[j]];
            }
            Detect();
        }

        float Flux(int i,int other,int edge,float h)
        {
            float stop=Max(ground[i],ground[other]);
            float wall=Max(stop,crest[edge]);
            float over=Max(wall,level[other])-Max(wall,h);
            if(gap[edge]>0)over=Lerp(over,Max(stop,level[other])-Max(stop,h),gap[edge]);
            return over*.23f;
        }

        public void Detect()
        {
            Area=LockArea=0; Largest=LockBasin=-1; pools.Clear();
            for(int k=0;k<Count;k++)
            {
                basin[k]=boundary[k]?1:0;
                surfaceMm[k]=RoundToInt(level[k]*1000);
            }
            for(int n=0;n<cells;n++)
            {
                int start=active[n];
                if(basin[start]!=0 || !WetCell(start))continue;
                int head=0,tail=1;
                bool tidal=false, gated=false,retained=false;
                Vector2 sum=default;
                basin[start]=-1;
                queue[0]=start;
                while(head<tail)
                {
                    int i=queue[head++];
                    sum+=At(i);
                    foreach(int d in neighbors)
                    {
                        int j=i+d;
                        if(basin[j]==-1)continue;
                        int e=Edge(i,j);
                        if(!Pass(e,i,j,true))
                        {
                            gated|=gate[e];
                            retained=true;
                            continue;
                        }
                        if(!WetCell(j))continue;
                        if(basin[j]==1 || Border(j)){tidal=true;continue;}
                        if(basin[j]==0){basin[j]=-1;queue[tail++]=j;}
                    }
                }
                bool enclosed=!tidal && retained && tail>=3;
                if(enclosed)
                {
                    Vector2 center=sum/tail;
                    int label=start;
                    float best=float.MaxValue;
                    for(int j=0;j<tail;j++)
                    {
                        int k=queue[j];
                        float d=(At(k)-center).sqrMagnitude;
                        if(d<best){best=d;label=k;}
                    }
                    pools.Add(label);
                    if(tail>Area){Area=tail;Largest=label;}
                    if(gated && tail>LockArea){LockArea=tail;LockBasin=label;}
                }
                int region=enclosed?pools.Count+1:1;
                for(int i=0;i<tail;i++)basin[queue[i]]=region;
            }
        }

        // Animals cross one edge per axis. At a corner require both clear edges,
        // including a submerged opening wide enough for the body to pass.
        internal bool Swimmable(Vector2 from,Vector2 to,float body)
        {
            int i=Index(from),j=Index(to);
            if(basin[i]==0 || basin[j]!=basin[i])return false;
            if(i==j)return true;
            bool Wet(int a,int b)
            {
                int e=Edge(a,b);
                float head=Min(level[a],level[b]);
                return head>Max(ground[a],ground[b])+body &&
                    (gap[e]>.58f || crest[e]+body<head);
            }
            int x=j%N-i%N,y=j/N-i/N;
            if(Abs(x)>1 || Abs(y)>1)return false;
            if(x==0 || y==0)return Wet(i,j);
            return Wet(i,i+x) && Wet(i,j-x) && Wet(i+x,j) && Wet(j-x,j);
        }

        // Signed, local horizontal flow. The same four fluxes choose both the amount
        // exchanged by the water solver and the drift of a swimmer at the surface.
        public Vector2 Current(Vector2 position)
        {
            int i=Index(position);
            if(Border(i) || boundary[i] || level[i]-ground[i]<.04f)return default;
            float h=level[i];
            float x=Flux(i,i-1,i-1,h)-Flux(i,i+1,i,h);
            float z=Flux(i,i-N,i-N+Count,h)-Flux(i,i+N,i+Count,h);
            float gain=.5f*MaxPass/Step/Clamp(h-ground[i],.19f,.77f);
            var raw=new Vector2(x,z)*gain;
            return raw/Sqrt(1+raw.sqrMagnitude/(1.72f*1.72f));
        }

        // Millimetre water heights. Runs of dry cells use a sentinel, preserving the actual bed.
        public string Pack()
        {
            int used=0;
            for(int i=0;i<Count;)
            {
                int value=Code(i);
                int start=i++;
                while(i<Count && i-start<255 && Code(i)==value)i++;
                data[used++]=(byte)(i-start);
                data[used++]=(byte)(value&255);
                data[used++]=(byte)(value>>8);
            }
            return Convert.ToBase64String(data,0,used);
        }

        int Code(int k)=>level[k]-ground[k]<.0005f?0:Clamp(RoundToInt(level[k]*1000)+10000,1,65535);
        public void Read(TideState state)
        {
            if(!Convert.TryFromBase64String(state.levels,data,out int length) || length%3!=0)
                throw new FormatException("Invalid tide encoding");
            int k=0,limit=10000+RoundToInt(1000*(state.storm.serial>0?StormWatch.Limit:High+.01f));
            for(int p=0;p<length;p+=3)
            {
                int runs=data[p], value=data[p+1]+256*data[p+2];
                if(runs==0 || runs+k>Count || value>limit)throw new FormatException("Invalid tide run");
                for(int j=0;j<runs;j++,k++)level[k]=value==0?ground[k]:Max(ground[k],(value-10000)*.001f);
            }
            if(k!=Count)throw new FormatException("Incomplete tide grid");
            Sea=state.storm.Surface(state.clock);
        }
    }
}
