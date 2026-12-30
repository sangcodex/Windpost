using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        struct Detour
        {
            public Vector3 destination,corner;
            public float expires;
        }
        readonly Detour[] routes=new Detour[Foes.Length];
        readonly TrailSearch trail=new TrailSearch();
        const int SolidMask=Physics.DefaultRaycastLayers & ~(1<<8);

        bool Footing(int k,Vector3 from,Vector2 at,out Vector3 point)
        {
            if(NightWatch.Visitor(k))return PatrolGround(k,at,out point) && Abs(point.y-from.y)<=.43f;
            float y=game.World.field.Height(at);
            point=at.Up(y);
            if(!Field.Inside(at) || y<-.7f || Abs(y-from.y)>.43f)return false;
            float depth=game.Tides.Level(at)-y;
            return depth<=(Foes[k].kind==Fauna.Jelly?.87f:k==2?.56f:.246f);
        }

        bool Lane(int k,Vector3 from,Vector3 to,out RaycastHit hit)
        {
            float radius=Clamp(Range(k)*.695f,.303f,.68f);
            var delta=to-from;
            hit=default;
            float length=delta.magnitude;
            if(length<.0001f)return true;
            if(NightWatch.Visitor(k) && !PatrolLane(k,from,to))return false;
            return !Physics.SphereCast(from+Vector3.up*(radius+.23f),radius,delta/length,
                out hit,length,SolidMask,QueryTriggerInteraction.Ignore);
        }

        bool MoveEnemy(QuayEnemy e,Vector3 shift,int k)
        {
            if(e.stop>0)
            {
                // Include elemental pushes in the same local impact pause.
                e.repel=Vector2.ClampMagnitude(e.repel+shift.Flat(),3.5f);
                return true;
            }
            if(NightWatch.Visitor(k))shift=VisitorStep(k,e,shift);
            if(shift.sqrMagnitude<.0000001f ||
                !Footing(k,e.pos,(e.pos+shift).Flat(),out var next) || !Lane(k,e.pos,next,out _))return false;
            e.pos=next;
            e.gait=Repeat(e.gait+shift.magnitude*6.1f,PI*2);
            return true;
        }

        // The grid is centred on the caller. Only blocked animals borrow it, at most once per turn.
        sealed class TrailSearch
        {
            const int Span=43,Count=Span*Span,Center=Count/2,Limit=116;
            const float Grid=.295f;
            readonly Vector3[] points=new Vector3[Count];
            readonly int[] prev=new int[Count];
            readonly float[] cost=new float[Count];
            readonly float[] priority=new float[Count];
            readonly int[] open=new int[Count];
            static readonly int[] Directions={1,-1,Span,-Span,Span+1,Span-1,-Span+1,-Span-1};
            int count;

            void Push(int index,float key)
            {
                priority[index]=key;
                int slot=count++;
                while(slot>0)
                {
                    int before=(slot-1)/2;
                    if(priority[open[before]]<=key)break;
                    open[slot]=open[before];
                    slot=before;
                }
                open[slot]=index;
            }

            int Pop()
            {
                int index=open[0],next=open[--count],slot=0;
                while(slot*2+1<count)
                {
                    int child=slot*2+1;
                    if(child+1<count && priority[open[child+1]]<priority[open[child]])child++;
                    if(priority[next]<=priority[open[child]])break;
                    open[slot]=open[child];
                    slot=child;
                }
                open[slot]=next;
                return index;
            }

            public Vector3 Trace(HuntCombat combat,int k,Vector3 start,Vector3 goal)
            {
                System.Array.Clear(prev,0,Count);
                points[Center]=start;
                prev[Center]=-1;
                int best=Center;
                float score=(start-goal).Flat().sqrMagnitude;
                count=0;
                cost[Center]=0;
                Push(Center,0);
                for(int pos=0;count>0 && pos<Limit && score>.049f;pos++)
                {
                    int cell=Pop();
                    int x=cell%Span,z=cell/Span;
                    if(x==0 || z==0 || x==Span-1 || z==Span-1)continue;
                    foreach(int delta in Directions)
                    {
                        int next=cell+delta;
                        if(prev[next]!=0)continue;
                        Vector2 at=start.Flat()+new Vector2(next%Span-Span/2,next/Span-Span/2)*Grid;
                        if(!combat.Footing(k,points[cell],at,out var p) || !combat.Lane(k,points[cell],p,out _))continue;
                        points[next]=p;
                        prev[next]=cell;
                        float distance=(p-goal).Flat().sqrMagnitude;
                        cost[next]=cost[cell]+(points[cell]-p).magnitude;
                        Push(next,cost[next]+1.42f*Sqrt(distance));
                        if(distance<score){score=distance;best=next;}
                    }
                }
                while(best!=Center)
                {
                    if(combat.Lane(k,start,points[best],out _))return points[best];
                    best=prev[best];
                }
                return start;
            }
        }
        void Pursue(int k,QuayEnemy e,Vector3 goal,float dt,bool patrol)
        {
            var spec=Foes[k];
            ref var route=ref routes[k];
            float t=game.State.time;
            if(route.expires>t && route.expires<t+1 && (route.corner-e.pos).sqrMagnitude<.001f)return;
            bool fresh=route.expires>t && route.expires<t+1 && (route.destination-goal).sqrMagnitude<3;
            if(NightWatch.Visitor(k) && fresh && (route.corner-e.pos).sqrMagnitude<=.078f &&
               (route.corner-route.destination).sqrMagnitude>.078f && route.expires>t+.21f)return;
            bool reuse=fresh &&
                (route.corner-e.pos).sqrMagnitude>.078f;
            if(!reuse)
            {
                route.destination=goal;
                route.expires=t+.45f;
                route.corner=Lane(k,e.pos,goal,out _)?goal:trail.Trace(this,k,e.pos,goal);
            }
            var dir=(route.corner-e.pos).Flat().Up(0);
            if(dir.sqrMagnitude<.001f)return;
            float heading=Angle(dir);
            e.yaw=MoveTowardsAngle(e.yaw,heading,dt*(k==2?86:245));
            float turn=Abs(DeltaAngle(e.yaw,heading));
            float speed=spec.Pace*(patrol?.45f:1)*InverseLerp(99,28,turn);
            if(speed<=0)return;
            if(spec.kind==Fauna.Jelly)speed*=.42f+Abs(Sin(e.gait))*.99f;
            var shift=dir.normalized*Min(dir.magnitude,dt*speed);
            for(int i=0;i<Fight.enemies.Length;i++)
            {
                if(i==k)continue;
                var other=Fight.enemies[i];
                if(other.hp<=0)continue;
                var delta=(e.pos-other.pos).Flat();
                float space=.81f*(spec.radius+Foes[i].radius);
                if(delta.sqrMagnitude>=space*space)continue;
                var side=delta.sqrMagnitude<.001f?Direction(k*126):delta.normalized.Up(0);
                shift+=side*(dt*Min(2.3f,5*(space-delta.magnitude)));
            }
            if(!MoveEnemy(e,shift,k))
            {
                // A low shoreline or a new building can invalidate a clear sight line.
                if(route.expires>t+.4f)
                {
                    route.expires=t+.37f;
                    route.corner=trail.Trace(this,k,e.pos,goal);
                }
            }
        }
    }
}
