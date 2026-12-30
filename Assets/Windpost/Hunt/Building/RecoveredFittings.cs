using System;
using System.Collections.Generic;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class TideState
    {
        // Dismantling returns all the timber. A worn mechanism goes back
        // into the shared workshop and is reused before making a new one.
        // Each row counts fittings by wear, with the least worn first.
        const int BinCount=4*Wharf.Service;
        public int[] fittings;

        static int Row(Works type)=>type switch
        {
            Gate=>0,
            ChainGate=>Wharf.Service,
            Drawbridge=>2*Wharf.Service,
            TidePump=>3*Wharf.Service,
            _=>-1
        };

        bool ValidFittings()
        {
            if(fittings==null || fittings.Length==0)return true;
            if(fittings.Length!=BinCount)return false;
            for(int row=0;row<BinCount;row+=Wharf.Service)
            {
                int count=0;
                for(int i=row;i<row+Wharf.Service;i++)
                {
                    if((uint)fittings[i]>Limit)return false;
                    count+=fittings[i];
                }
                if(count==0)continue;
                foreach(var w in works)if(Row(w.type)==row)count++;
                if(count>Limit)return false;
            }
            return true;
        }

        internal int AvailableWear(Works type)
        {
            if(fittings==null || fittings.Length==0)return 0;
            int row=Row(type);
            if(row>=0)
                for(int i=0;i<Wharf.Service;i++)if(fittings[row+i]>0)return i+1;
            return 0;
        }

        internal int Reused(List<Wharf> pattern)
        {
            if(fittings==null || fittings.Length==0)return 0;
            int reused=0;
            for(int row=0;row<BinCount;row+=Wharf.Service)
            {
                int spares=0;
                for(int i=row;i<row+Wharf.Service;i++)spares+=fittings[i];
                if(spares==0)continue;
                foreach(var w in pattern)
                {
                    if(Row(w.type)!=row)continue;
                    reused++;
                    if(--spares==0)break;
                }
            }
            return reused;
        }

        internal void Refit(Wharf w,bool returning,ref int[] previous)
        {
            int row=Row(w.type);
            if(row<0)return;
            int wear=returning?w.wear:AvailableWear(w.type);
            if(wear==0)return;
            if(previous==null)
            {
                previous=fittings??Array.Empty<int>();
                fittings=previous.Length==0?new int[BinCount]:(int[])previous.Clone();
            }
            fittings[row+wear-1]+=returning?1:-1;
            if(!returning)w.wear=wear;
        }
    }
}
