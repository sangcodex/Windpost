using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntPort
    {
        sealed class Watchman
        {
            readonly HuntPort quay;
            readonly Pose pose;
            readonly Transform haft,palm,clothA,clothB;
            readonly int side;
            readonly Vector3 grip;
            readonly Vector3[] route;
            readonly float[] length;
            readonly float total;

            internal Watchman(HuntPort owner,int place)
            {
                quay=owner;
                side=place==0?-1:1;
                route=new[]
                {
                    new Vector3(side*2.11f,1.2f,4.71f),new Vector3(side*1.92f,1.2f,6.97f),
                    new Vector3(side==1?3.51f:-1.85f,1.2f,8.76f),
                    new Vector3(side==1?3.18f:-1.78f,1.2f,12.74f)
                };
                length=new float[route.Length];
                for(int i=1;i<route.Length;i++)
                    length[i]=length[i-1]+Vector3.Distance(route[i],route[i-1]);
                total=length[^1];
                pose=KeepKit.Resident("Sentry",quay.g.Root,route[0],-side*17,.97f+place*4.22f);
                palm=pose.Joint("HandR");grip=HuntGrip.Palm(true);
                haft=Art.Model("Tidearms/Breaker",pose.root);
                clothA=Art.Find(haft,"PennonA");clothB=Art.Find(haft,"PennonB");
            }

            Vector3 Position(float d)
            {
                d=Clamp01(d)*total;
                for(int j=1;j<length.Length;j++)
                    if(length[j]>=d)return Vector3.Lerp(route[j-1],route[j],InverseLerp(length[j-1],length[j],d));
                return route[^1];
            }

            public void Update(float time,float dt)
            {
                // One guard always remains on the doorstep. The route is a pair of
                // distance-parametrised walks, with a turn before the return leg.
                float minute=Repeat(time+(side<0?26.6f:0),53.2f);
                float t=minute-5.6f;
                bool back=t>9.26f;
                float leg=back?t-9.26f:t;
                const float duration=6.19f;
                float u=Clamp01(leg/duration);
                float distance=back?1-u:u;
                float speed=leg>=0 && leg<=duration?total/duration:0;
                var foot=Position(distance);
                var delta=(Position(distance+.034f)-Position(distance-.034f))*(back?-1:1);
                float target=Atan2(delta.x,delta.z)*Rad2Deg;
                bool rest=back && u>=1 || !back && t<0;
                if(rest)target=-side*15;
                else if(!back && u==1)target=side*64;
                float yaw=MoveTowardsAngle(pose.root.eulerAngles.y,target,dt*189);
                var nearby=quay.Visitor(foot,2.63f);
                if(nearby!=null)
                {
                    var away=foot-nearby.pos;
                    float distanceToGuest=away.Flat().magnitude;
                    foot.x+=Sign(away.x+.011f)*SmoothStep(0,.532f,1-distanceToGuest/.81f);
                }
                pose.root.SetPositionAndRotation(foot,Quaternion.Euler(0,yaw,0));
                pose.Person(time,dt,speed);
                if(nearby!=null)Attend(pose,nearby.pos+Vector3.up*1.33f);
                pose.Turn("ArmR",4,19,-12);
                pose.Turn("ElbowR",-72);
                float tilt=2+speed*5+1.17f*Sin(time*3.5f);
                Quaternion shaft=pose.root.rotation*Quaternion.Euler(-tilt,19,7);
                palm.rotation=shaft*Quaternion.Euler(-90,0,0);
                haft.SetPositionAndRotation(palm.TransformPoint(grip),shaft);
                clothA.localRotation=Quaternion.Euler(21+13*speed,0,8*Sin(time*4));
                clothB.localRotation=Quaternion.Euler(16+11*speed,7,5*Sin(time*4+.96f));
            }
        }
    }
}
