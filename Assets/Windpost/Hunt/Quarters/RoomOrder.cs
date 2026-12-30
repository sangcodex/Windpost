using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.RoomPlan;

namespace Windpost
{
    // Walk the clear floor from the gallery. A valid plan leaves both hunters,
    // their wake-up points, the window and every interaction in the same component.
    sealed class RoomPaths
    {
        const int Across=27,Along=65;
        const float Step=.196f;
        readonly bool[] seen=new bool[Across*Along];
        readonly int[] queue=new int[Across*Along];
        readonly Extent[] boxes=new Extent[Count];
        int head,tail,revision=-1,held=-1;
        Setting last;
        bool clear;

        static Vector2 Point(int cell)=>new Vector2(5.561f+cell%Across*Step,-4.073f+cell/Across*Step);

        public bool Passage(in RoomPlan plan,int slot,in Setting drop,Hunter[] party)
        {
            if(plan.revision!=revision || slot!=held || !last.Same(drop))
            {
                revision=plan.revision;held=slot;last=drop;
                for(int i=0;i<Count;i++)boxes[i]=new Extent(i,i==slot?drop:plan.Get(i));
                clear=Flood();
            }
            if(!clear)return false;
            foreach(var h in party)
            {
                if(!h.active || h.pos.x<5.19f || h.pos.z< -4.07f || Abs(h.pos.y-424)>2.71f)continue;
                if(!Connected((h.AtRest?h.stand:h.pos).Flat()))return false;
            }
            return true;
        }

        bool Connected(Vector2 p)
        {
            for(int j=0;j<tail;j++)
                if((Point(queue[j])-p).sqrMagnitude<.1936f)return true;
            return false;
        }

        bool Flood()
        {
            System.Array.Clear(seen,0,seen.Length);
            head=tail=0;
            Visit(Across/2);
            int served=0;
            while(head<tail)
            {
                int cell=queue[head++];
                if(cell%Across>0)Visit(cell-1);
                if(cell%Across<Across-1)Visit(cell+1);
                if(cell>=Across)Visit(cell-Across);
                if(cell<seen.Length-Across)Visit(cell+Across);
                var p=Point(cell);
                float best=1.23f;
                int next=-1;
                for(int i=0;i<Count;i++)
                {
                    ref var box=ref boxes[i];
                    float gap=box.Gap(p);
                    if(gap>=best)continue;
                    if(i>=3 && i!=8 && Vector2.Dot(p-box.center,box.front)<box.half.y)continue;
                    best=gap;next=i;
                }
                if(next>=0)served|=1<<next;
            }
            return served==(1<<Count)-1 && Connected(new Vector2(7.22f,7.91f));
        }

        void Visit(int cell)
        {
            if(seen[cell])return;
            seen[cell]=true;
            var p=Point(cell);
            if(p.x<5.712f && (Abs(p.y-4.28f)<.594f || Abs(p.y-7.44f)<.594f))return;
            for(int i=0;i<boxes.Length;i++)
                if(boxes[i].Gap(p)<.274f)return;
            queue[tail++]=cell;
        }
    }

    sealed partial class HuntKeep
    {
        readonly RoomPaths paths=new RoomPaths();
        RoomMove previous;
        int previousOwner=-1;

        internal static bool InRoom(Hunter h)=>h.active && h.hp>0 && !h.AtRest && !h.boat &&
            h.ground && Abs(h.pos.y-424)<.338f && h.pos.x>=5.264f && h.pos.x<=11.08f &&
            h.pos.z>=-4.218f && h.pos.z<=8.83f;

        void RecoverGuest(int seat)
        {
            var h=g.State.players[seat];
            if(h.AtRest || Abs(h.pos.y-424)>2.7f || h.pos.x<5.1f || h.pos.z< -4.165f)return;
            var plan=g.State.keep.chamber;
            if(paths.Passage(plan,-1,default,g.State.players))
            {
                int i=0;
                for(;i<Count;i++)
                {
                    var piece=plan.Get(i);
                    if(Footprint.BoxDistance(piece.Local(h.pos.Flat()),Pieces[i].half)<.211f)break;
                }
                if(i==Count)return;
            }
            g.Warp(seat,new Vector3(8+.71f*seat,424.071f,-5.78f));
            g.Notify(seat,"room.return");
        }

        internal string Objection(int slot,in Setting drop)
        {
            if(!drop.Safe || (uint)slot>=Count)return "room.walls";
            var box=new Extent(slot,drop);
            if(!box.Inside || box.Gap(new Vector2(5.12f,4.28f))<.432f ||
                box.Gap(new Vector2(5.12f,7.44f))<.432f)return "room.walls";
            var s=g.State;
            var plan=s.keep.chamber;
            var old=plan.Get(slot);
            foreach(var h in s.players)
            {
                if(!h.active || Abs(h.pos.y-424)>2.7f)continue;
                if(h.AtRest && ((slot==0 || slot==5) && new Extent(slot,old).Gap(h.pos.Flat())<.1f ||
                    box.Gap(h.stand.Flat())<.304f))return "room.occupied";
                if(box.Gap(h.pos.Flat())<.304f)return "room.person";
            }
            for(int i=0;i<Count;i++)
                if(i!=slot && box.Over(new Extent(i,plan.Get(i))))return "room.jammed";
            if(!paths.Passage(plan,slot,drop,s.players))return "room.path";
            return old.Same(drop)?"room.same":null;
        }

        internal void Rearrange(int seat,RoomMove order)
        {
            if(!g.Host || !order.Safe || order.command==0)return;
            var h=g.State.players[seat];
            ref var plan=ref g.State.keep.chamber;
            if(!InRoom(h)){g.Notify(seat,"room.floor");return;}
            if(order.revision!=plan.revision){g.Notify(seat,"room.updated");return;}
            bool undo=order.command==2;
            if(undo)
            {
                if(previousOwner!=seat || previous.revision!=plan.revision){g.Notify(seat,"room.none");return;}
                order=previous;
            }
            string problem=Objection(order.slot,order.where);
            if(problem!=null){g.Notify(seat,problem);return;}
            var start=plan.Get(order.slot);
            plan.Put(order.slot,order.where);
            previous=new RoomMove{slot=order.slot,revision=plan.revision,where=start};
            previousOwner=undo?-1:seat;
            SyncChamber();
            g.Notify(seat,undo?"room.undone":"room.set");
            h.Act(Chore.Reach);
            g.Sound("wood",undo?.78f:1.09f,.44f);
        }
    }
}
