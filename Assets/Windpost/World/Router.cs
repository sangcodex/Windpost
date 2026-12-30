using System;
using System.Collections.Generic;
using UnityEngine;
using static Windpost.Field;

namespace Windpost
{
    public sealed class Router
    {
        readonly Field field;
        readonly int[] opened=new int[Count], done=new int[Count], cameFrom=new int[Count];
        readonly int[] heap=new int[Count+1], location=new int[Count];
        readonly float[] score=new float[Count], estimate=new float[Count];
        int end, stamp, size;

        public Router(Field source) {field=source;}

        public Vector2 Nearest(Vector2 p)
        {
            int k=Index(p);
            if(!field.solid[k]) return Pos(k);
            var x=k%N; var y=k/N;
            for(int r=1;r<N;r++)
            {
                int a=Math.Max(1,x-r),b=Math.Min(N-2,x+r);
                int c=Math.Max(1,y-r),d=Math.Min(N-2,y+r);
                float best=float.MaxValue;
                int winner=-1;
                for(int i=a;i<=b;i++){Consider(i,c); Consider(i,d);}
                for(int j=c+1;j<d;j++){Consider(a,j); Consider(b,j);}
                if(winner>=0)return Pos(winner);

                void Consider(int u,int v)
                {
                    int id=v*N+u;
                    if (field.solid[id])return;
                    float dist=(Pos(id)-p).sqrMagnitude;
                    if(dist<best){best=dist;winner=id;}
                }
            }
            return p;
        }

        void Swap(int a,int b)
        {
            int u=heap[a],v=heap[b];
            heap[a]=v; heap[b]=u;
            location[u]=b; location[v]=a;
        }

        void Push(int k,float cost)
        {
            int dx=Math.Abs(k%N-end%N),dy=Math.Abs(k/N-end/N);
            estimate[k]=cost+Math.Max(dx,dy)+.41421f*Math.Min(dx,dy);
            score[k]=cost;
            int i=location[k];
            if(opened[k]!=stamp)
            {
                opened[k]=stamp;
                i=++size;
                heap[i]=k;
                location[k]=i;
            }
            while(i>1 && estimate[k]<estimate[heap[i/2]]){Swap(i,i/2); i/=2;}
        }

        int Pop()
        {
            int k=heap[1];
            Swap(1,size--);
            int i=1;
            while(i*2<=size)
            {
                int child=i*2;
                if(child+1<=size && estimate[heap[child+1]]<estimate[heap[child]]) child++;
                if(estimate[heap[i]]<=estimate[heap[child]])break;
                Swap(i,child);
                i=child;
            }
            done[k]=stamp;
            return k;
        }

        public Vector2[] Path(Vector2 from,Vector2 to)
        {
            if(!field.CanWalk(from) || !field.CanWalk(to))return Array.Empty<Vector2>();
            stamp++;
            size=0;
            int start=Index(from);
            end=Index(to);
            Push(start,0);
            while(size>0)
            {
                int k=Pop();
                if(k==end)
                {
                    var result=new List<Vector2>();
                    for(int i=k;i!=start;i=cameFrom[i])result.Add(Pos(i));
                    result.Add(Pos(start));
                    result.Reverse();
                    return result.ToArray();
                }
                for(int dy=-1;dy<=1;dy++)
                for(int dx=-1;dx<=1;dx++)
                {
                    int next=k+dy*N+dx;
                    if(field.solid[next] || done[next]==stamp)continue;
                    bool diagonal=dx*dy!=0;
                    if(diagonal && (field.solid[k+dx] || field.solid[k+dy*N]))continue;
                    float slope=Math.Abs(Math.Max(field.bed[k],field.decks[k])-Math.Max(field.bed[next],field.decks[next]));
                    if(slope>.54f)continue;
                    float cost=(diagonal?1.414214f:1);
                    cost*=field.decks[next]>.01f?1:1.0f+1.52f*(1-field.paths[next]);
                    cost+=slope*1.42f+field.contact[next]*.15f;
                    float g=score[k]+cost;
                    if(opened[next]==stamp && g>=score[next]) continue;
                    cameFrom[next]=k;
                    Push(next,g);
                }
            }
            return Array.Empty<Vector2>();
        }
    }
}
