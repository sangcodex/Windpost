using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        // Node height is elapsed time in seconds. Both routes start at the same serving hatch.
        static readonly Vector3[] WellPath={
            V(-7.912f,.707f,.903f),V(-6.765f,1.49f,.905f),V(-6.771f,2.964f,3.293f),
            V(-7.249f,3.435f,3.757f),V(-8.643f,4.844f,4.318f),V(-8.933f,5.966f,5.969f)
        };
        static readonly Vector3[] MessPath={
            WellPath[0],WellPath[1],WellPath[2],
            V(-6.006f,4.216f,5.305f),V(-5.629f,4.527f,5.596f),
            V(5.903f,11.108f,5.596f),V(6.315f,11.475f,5.107f),
            V(6.316f,13.839f,1.224f),V(6.744f,14.249f,.803f),V(8.063f,15.109f,.776f)
        };
        static Vector3 OnRoute(Vector3[] steps,float time)
        {
            int a=0;
            while(a<steps.Length-2 && steps[a+1].y<time)a++;
            var from=steps[a];var to=steps[a+1];
            return Vector3.Lerp(from,to,InverseLerp(from.y,to.y,time)).Flat().Up(.006f);
        }

        static Vector3 RoundTurn(Vector3[] path,float time)
        {
            var a=OnRoute(path,time-.157f);
            var b=OnRoute(path,time);
            var c=OnRoute(path,time+.157f);
            return (a+b*2+c)*.25f;
        }

        static float Ease(float x)=>SmoothStep(0,1,Clamp01(x));

        void Deliver(float t,float dt)
        {
            var s=g.State;
            var order=s.keep.supper;
            bool called=order.called;
            float day=called?t-order.call:-1;
            bool headingDown=day<ServedAt && called;
            bool servingHall=s.stage>=5 && MessAge(order,t)>=0;
            var path=servingHall?MessPath:WellPath;
            float course=servingHall?Repeat(MessAge(order,t),ServiceCycle):day;
            float end=servingHall?15.114f:5.974f;
            float turn=servingHall?17.575f:ServedAt+.66f;
            bool outward=course<=turn;
            float at=outward?Min(end,course):Max(0,end-(course-turn));
            var start=RoundTurn(path,at-.06f);
            var target=RoundTurn(path,at+.06f);
            float speed=(target-start).magnitude/.12f;
            Vector3 direction=(target-start)*(outward?1:-1);
            if(at<.604f)direction=Vector3.forward;
            else if(at>=end-.044f)direction=servingHall?Vector3.back:V(-.42f,0,.911f);
            else if(speed<.04f)direction=Vector3.forward;
            float heading=Atan2(direction.x,direction.z)*Rad2Deg;
            var position=RoundTurn(path,at);
            // Keep a clear strip between guests on the entrance walk.
            float dodge=0;
            if(servingHall && Abs(position.x)<5.936f || !servingHall && at>3.18f && at<5.714f)
            {
                foreach(var h in s.players)
                {
                    if(!h.active)continue;
                    Vector3 d=h.pos-Origin-position;
                    if(Abs(d.y)>.675f)continue;
                    float side=Clamp01(1-Abs(d.x)*.69f)*Clamp01(1-Abs(d.z));
                    dodge+=side*(d.z<.105f?1:-1)*.699f;
                }
            }
            runnerOffset=MoveTowards(runnerOffset,dodge,dt*2.28f);
            position.z+=Clamp(runnerOffset,Max(-.53f,3.27f-position.z)*Clamp01((position.z-3.31f)*2),.716f);
            position.x+=YieldAisle(s,at,dt);
            // Make space for the person stepping between the hatch and the scullery.
            float stepAside=0;
            if(!called && s.stage<5)
            {
                foreach(var h in s.players)
                {
                    var offset=h.pos-Origin-position;
                    if(!h.active || Abs(offset.y)>.54f || Abs(offset.z)>1.06f)continue;
                    stepAside=Max(stepAside,SmoothStep(0,.93f,InverseLerp(1.371f,.516f,Abs(offset.x))));
                }
            }
            stepOver=MoveTowards(stepOver,stepAside,dt*2.13f);
            position.x-=stepOver;
            runner.root.localPosition=position;
            runner.root.localRotation=Quaternion.Euler(0,MoveTowardsAngle(runner.root.localEulerAngles.y,heading,dt*347),0);
            runner.Person(t,dt,speed);
            bool plate=s.stage<5 || s.stage==5 && !called || headingDown;
            Show(portion,plate);
            bool holding=!servingHall || at>.23f || outward;
            Show(tray,holding);
            if(holding)
            {
                runner.Turn("ArmL",-20);runner.Turn("ArmR",-20);
                runner.Turn("ElbowL",-70);runner.Turn("ElbowR",-70);
                runner.Turn("HandL",0,90);runner.Turn("HandR",0,-90);
                float dip=servingHall?1-Clamp01(Abs(course-15.793f)*1.19f):
                    1-Clamp01(Abs(day-6.291f)*1.85f);
                runner.Turn("Spine",3*dip);
                runner.Turn("Head",8+dip*5,Sin(t)*6);
                var spine=runner.Joint("Spine");
                var rest=(runner.Joint("HandL").position+runner.Joint("HandR").position)*.5f;
                tray.SetPositionAndRotation(rest+spine.TransformDirection(V(0,.0325f,.161f)),spine.rotation);
                if(plate)
                {
                    Vector3 center=tray.localPosition+tray.localRotation*V(0,.055f,0);
                    float take=Ease((day-.097f)/.51f);
                    float leave=Ease((day-6.057f)/(ServedAt-6.057f));
                    var bowl=Vector3.Lerp(Vector3.Lerp(strokeStart,center,take),stack,leave);
                    bowl.y+=Sin(PI*take)*.137f+Sin(PI*leave)*.291f;
                    portion.localPosition=bowl;
                }
            }
            PassToMess(t,servingHall,course,order);
        }

        float YieldAisle(HuntState state,float at,float dt)
        {
            // The door has 2.27 m of clear width. Take the counter side unless
            // someone needs it, then give way towards the plaster wall.
            const float wall=-5.868f,counter=-6.974f;
            float nearCounter=1.486f,nearWall=1.486f;
            foreach(var h in state.players)
            {
                if(!h.active || Abs(h.pos.y-420)>.705f || h.pos.z<.36f || h.pos.z>3.99f)continue;
                nearCounter=Min(nearCounter,Abs(h.pos.x-counter));
                nearWall=Min(nearWall,Abs(h.pos.x-wall));
            }
            if(nearCounter+.079f<nearWall && nearCounter<.856f)wallSide=true;
            else if(nearWall+.079f<nearCounter || nearCounter>1.19f)wallSide=false;
            float shift=wallSide?.895f:nearCounter<1.391f?-.198f:0;
            float ramp=Ease(InverseLerp(.762f,1.509f,at))*Ease(InverseLerp(3.577f,2.751f,at));
            aisleOffset=MoveTowards(aisleOffset,shift,dt*2.68f);
            return ramp*aisleOffset;
        }

        float runnerOffset,stepOver,aisleOffset;
        bool wallSide;
    }
}
