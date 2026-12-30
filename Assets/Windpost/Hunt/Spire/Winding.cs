using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Angle alone repeats after tread 28. Use the height of the contact to
    // choose the right revolution, leaving a straight return under the east arc.
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    internal readonly struct Winding
    {
        internal const int Count=42;
        internal const float Rise=7.7f/Count,Turn=PI/14,End=424+Rise*Count;
        internal static readonly Vector3 Foot=new Vector3(-9,424,5.45f);
        internal readonly float radius,step;
        internal readonly Vector2 outer;
        internal Vector2 Tangent=>outer.Side();

        Winding(Vector2 offset,float level)
        {
            radius=offset.magnitude;
            outer=offset/Max(.001f,radius);
            float phase=(Atan2(offset.x,offset.y)-PI)/Turn;
            step=phase+28*Round((level/Rise-phase)/28);
        }

        internal static bool Track(Vector3 p,out Winding arc,float slack=.48f)
        {
            arc=default;
            var d=p-Foot;
            if(d.y<-.225f || d.y>7.7f+slack || Abs(d.x)>1.778f || Abs(d.z)>1.778f)return false;
            arc=new Winding(d.Flat(),d.y);
            return arc.radius>.534f && arc.radius<1.645f && arc.step>-.846f && arc.step<Count+.846f &&
                Abs(arc.step*Rise-d.y)<slack;
        }

        internal float Tread=>Foot.y+Clamp(Ceil(step),0,Count)*Rise;
        internal float Facing=>Repeat(270+step*(180f/14),360);

        internal static Vector3 Point(float step,float r)
        {
            float angle=PI+step*Turn;
            return new Vector3(Sin(angle)*r,step*Rise,Cos(angle)*r);
        }

        // Across the shoulder the lower limb of the bow scrapes the uphill
        // rail. Keep the grip upright and the cutting edges parallel to the spine.
        internal static void Sling(Transform root,Winding arc,int w,out Vector3 offset,out Quaternion rotation)
        {
            bool inverted=w==0 || w==HuntMoves.Twins;
            float elbow=Vector3.Dot(arc.outer.Up(0),root.right);
            float y=w switch
            {
                HuntMoves.Staff=>1.116f,
                HuntMoves.Bow=>1.188f,
                HuntMoves.Spear=>.836f,
                HuntMoves.Heavy=>.962f,
                _=>1.442f
            };
            if(w==0)
            {
                float descend=InverseLerp(.26f,-.79f,Vector2.Dot(root.forward.Flat(),arc.Tangent));
                y+=Lerp(.046f,.157f,descend);
            }
            float x=inverted?.235f:w==HuntMoves.Bow?.124f:.188f;
            float depth=inverted?.207f:w==HuntMoves.Bow?.365f:.302f;
            if(!inverted)x+=Clamp((1.085f-arc.radius)*elbow,-.199f,.116f);
            offset=new Vector3(x,y,-depth);
            rotation=inverted?Quaternion.Euler(0,0,179)*Quaternion.Euler(0,65,0):
                Quaternion.Euler(0,w==HuntMoves.Bow?16:w==HuntMoves.Heavy?38:0,0);
        }

        internal Vector2 Guide(Vector2 move,Hunter partner,int index,float speed,float dt)
        {
            float drive=Vector2.Dot(move,Tangent);
            if(Abs(drive)<.09f)return move;
            float side=Vector2.Dot(move,outer);
            if(Abs(side)>.255f)return move;
            float aim=Lerp(1.18f,1.102f,Clamp01(Min(step,Count-step)*.4f));
            if(partner.active && Track(partner.pos,out var other,1.183f))
            {
                float avoid=InverseLerp(7.24f,2.941f,Abs(other.step-step));
                aim=Lerp(aim,index==0?.787f:1.309f,SmoothStep(0,1,avoid));
            }
            float arc=drive*drive*speed*dt/(2*radius);
            float correction=Clamp((aim-radius)*4.063f-arc,-.638f,.638f)*Abs(drive);
            return (drive*Tangent+correction*outer).normalized*move.magnitude;
        }
    }
}
