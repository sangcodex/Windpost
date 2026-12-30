using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Heel anchors are world-space. The knee is solved after the torso and blade are posed.
    sealed class HuntBoot
    {
        const int FloorMask=~((1<<8)|(1<<4));
        readonly Transform leg,knee,foot,skirt,body;
        readonly float sign,a,b;
        bool planted,held,sound;
        Vector3 anchor,target,normal,lastSole;
        float toe;
        public float gap,slip;
        public int steps,prints;
        internal bool OnSupport=>planted;

        public HuntBoot(Pose pose,string side,int sign)
        {
            body=pose.root;
            leg=pose.Joint("Leg"+side);
            knee=pose.Joint("Knee"+side);
            foot=pose.Joint("Foot"+side);
            skirt=pose.Joint("Coat"+side);
            a=knee.localPosition.magnitude;
            b=foot.localPosition.magnitude;
            this.sign=sign;
        }

        public void Release()
        {
            planted=held=sound=false;
            gap=slip=0;
        }

        public static bool OnFlight(Vector3 p)=>Winding.Track(p,out _) || Abs(p.y-420)<4.45f && Abs(Abs(p.x)-4)<1.28f &&
            Abs(p.z)<4.52f && Abs(p.y-420-Sign(p.x)*(4-p.z)*.5f)<.47f;

        public void Target(Vector3 p,Vector3 dir,float t,float contact,float stride,float move,
            float run,float brace,bool sliding,bool landed,bool stairs)
        {
            float swing=InverseLerp(contact,1,t);
            float offset=t<contact?contact*.5f-t:contact*(SmoothStep(0,1,swing)-.5f);
            float lift=Sin(PI*swing)*move;
            var right=body.right;
            Vector3 goal=p+right*(sign*(.114f+.042f*Abs(brace)));
            goal+=body.forward*(sign*.142f*brace-.008f)+dir*(move*stride*offset);
            if(Vector3.Dot(goal-p,right)*sign<.056f)
                goal+=right*(sign*.056f-Vector3.Dot(goal-p,right));
            bool contactNow=!sliding && (t<=contact || move<.02f);
            held=contactNow && planted && (anchor-goal).Flat().sqrMagnitude<.0135f &&
                 Abs(brace)<.02f && move>.2f;
            sound=(landed || contactNow && !planted && move>.31f) && Abs(brace)<.3f;
            planted=contactNow;
            if(!held)anchor=goal;
            target=anchor;
            normal=Vector3.up;
            Vector3 ray=target;
            ray.y=p.y+.347f;
            if(Physics.Raycast(ray,Vector3.down,out var hit,.83f,FloorMask,QueryTriggerInteraction.Ignore) &&
                hit.normal.y>.54f)
            {
                target.y=hit.point.y;
                normal=hit.normal;
                if(Winding.Track(hit.point,out var arc,.145f))
                {
                    target.y=arc.Tread;
                    normal=Vector3.up;
                }
                if(normal.y>.78f && normal.y<.82f)
                {
                    var stair=hit.collider.GetComponentInParent<PlotAnchor>();
                    if(stair && stair.Art.source.type==Works.OakStair)
                    {
                        target.y=stair.StepY(target);
                        normal=Vector3.up;
                    }
                }
                if(Abs(target.y-420)<4.2f && Abs(Abs(target.x)-4)<1 && Abs(target.z)<4)
                {
                    float height=Sign(target.x)*(4-target.z)*.5f;
                    if(Abs(target.y-420-height)<.038f)
                    {
                        target.y=420+(Floor(height*6)+.5f)/6;
                        normal=Vector3.up;
                    }
                }
            }
            else target.y=p.y;
            target+=normal*.102f+Vector3.up*(lift*(.119f+.094f*run+(stairs?.062f:0)));
            toe=lift*(24-37*swing);
        }

        public float MaxHip()
        {
            if(!planted)return float.PositiveInfinity;
            float dx=(leg.position-target).Flat().sqrMagnitude;
            float length=a+b-.002f;
            return target.y+Sqrt(Max(.08f,length*length-dx))-(leg.position.y-leg.parent.position.y);
        }

        internal float Drop(Vector3 ankle)
        {
            var span=leg.position-ankle;
            var reach=a+b-.002f;
            return Max(0,span.y-Sqrt(Max(0,reach*reach-span.x*span.x-span.z*span.z)));
        }

        internal void Pedal(Vector3 ankle,Vector3 up)
        {
            target=ankle;
            normal=up;
            toe=0;
            Solve();
        }

        void Solve()
        {
            var hip=leg.position;
            Vector3 diff=target-hip;
            var dir=diff.normalized;
            float length=Clamp(diff.magnitude,Abs(a-b)+.002f,a+b-.001f);
            float along=(a*a-b*b+length*length)/(2*length);
            var bend=Vector3.ProjectOnPlane(body.forward+body.right*(.17f*sign),dir).normalized;
            var middle=dir*along+bend*Sqrt(Max(0,a*a-along*along));
            leg.rotation=Quaternion.FromToRotation(knee.position-hip,middle)*leg.rotation;
            knee.rotation=Quaternion.FromToRotation(foot.position-knee.position,hip+dir*length-knee.position)*knee.rotation;
            foot.rotation=Quaternion.FromToRotation(Vector3.up,normal)*body.rotation*Quaternion.Euler(toe,sign*4,0);
            skirt.localRotation=Quaternion.Slerp(Quaternion.identity,leg.localRotation,.78f);
        }

        public void Plant(HuntGame game,int i,TideGlint fx)
        {
            Solve();
            Vector3 sole=foot.position-foot.up*.101f;
            gap=planted?Abs(foot.position.y-target.y):0;
            slip=held?(sole-lastSole).Flat().magnitude:0;
            lastSole=sole;
            if(!sound)return;
            sound=false;
            steps++;
            var h=game.State.players[i];
            bool close=i==game.Local || (game.State.players[game.Local].pos-sole).sqrMagnitude<81;
            if(!close)return;
            float level=sole.y<2?game.Tides.Level(sole.Flat()):-20;
            bool water=level>sole.y+.024f && sole.y<1.55f;
            bool wood=sole.y>100 || game.World.field.OnBridge(sole.Flat()) ||
                      sole.y>game.World.field.Ground(sole.Flat())+.21f;
            float gain=(i==game.Local?1:.37f)*(h.speed<2?.135f:.209f);
            game.Sound(water?"splash":wood?"wood":"gravel",.93f+sign*.04f+Repeat(game.State.time*1.39f,.115f),gain);
            if(water)
            {
                Shader.SetGlobalVector("_Disturbance",new Vector4(sole.x,sole.z,game.State.time,.65f));
                fx.Footfall(sole.Flat().Up(level+.033f),foot.forward,normal,1,true);
            }
            else if(h.wet>.08f && sole.y<100)
            {
                prints++;
                fx.Footfall(sole+normal*.019f,foot.forward,normal,Clamp01(h.wet*.44f),false);
            }
        }
    }
}
