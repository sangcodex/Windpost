using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntPort
    {
        readonly RoseGull[] flock=new RoseGull[7];
        const float Lap=14.28f;
        internal Vector3 Perch=>g.Tides.FerryPost;
        internal float FlightHeight=>flock[0].bird.root.position.y-Perch.y;
        internal float Spread=>flock[0].spread;

        void Gulls()
        {
            for(int i=0;i<flock.Length;i++)flock[i]=new RoseGull(g.Root,i);
        }

        void DisturbGull()
        {
            if(Log.wingsAt>0 && S.time-Log.wingsAt<Lap*.896f)return;
            var guest=Visitor(Perch,2.16f);
            if(guest!=null && (guest.speed>1.74f || (guest.pos-Perch).sqrMagnitude<1.31f ||
                S.fight.duel[guest==S.players[0]?0:1].cut!=Cut.Idle))
                Log.wingsAt=S.time;
        }

        void Birds(float dt)
        {
            var eye=g.Eye.transform.position;
            bool harbor=g.Running && eye.y<88;
            for(int n=0;n<flock.Length;n++)
            {
                var bird=flock[n];
                Transform body=bird.bird.root;
                if(body.gameObject.activeSelf!=harbor)body.gameObject.SetActive(harbor);
                if(!harbor)continue;
                float t=S.time;
                if(n==0)
                {
                    float u=Log.wingsAt>0?Clamp01((t-Log.wingsAt)/Lap):0;
                    float lift=SmoothStep(0,1,Min(u,1-u)*6.1f);
                    float theta=PI*2*u;
                    Vector3 arc=Perch+new Vector3(-5.15f*Sin(theta)*lift,
                        5.81f*lift+.45f*Sin(2*theta)*lift,7.05f*(1-Cos(theta)));
                    arc.y+=1.14f*SmoothStep(0,1,Min(u,1-u)*16);
                    var heading=new Vector2(-5.15f*Cos(theta)*lift,7.05f*Sin(theta));
                    float yaw=Atan2(heading.x,heading.y)*Rad2Deg;
                    if(u<.033f || u>.969f)yaw=LerpAngle(-28,yaw,Clamp01(Min(u,1-u)*34));
                    bird.Soar(this,t,dt,arc,yaw,Min(u,1-u)*Lap,true);
                }
                else
                {
                    float offset=n*2.217f;
                    float theta=t*(.146f+.0251f*(n%3))+offset;
                    Vector3 arc=new Vector3(18.73f*Cos(theta)+4*Sin(theta*.75f+offset),
                        4.39f+n*.89f+1.72f*Sin(t*.636f+offset),28.4f+(5.68f+n*.8f)*Sin(theta));
                    float yaw=Atan2(-18.73f*Sin(theta),(5.68f+n*.8f)*Cos(theta))*Rad2Deg;
                    bird.Soar(this,t,dt,arc,yaw,6,false);
                }
            }
        }

        sealed class RoseGull
        {
            public readonly Pose bird;
            public float spread;
            readonly float phase;
            readonly Transform[] wing,tip,foot;
            float clearance,scheduled;
            int last=-1;
            public RoseGull(Transform root,int n)
            {
                const string key="Shoal/RoseGull";
                bird=new Pose(Art.Model(key,root),"Gull",n,false);
                bird.Dress(key);
                phase=n*3.78f;
                wing=new[]{bird.Joint("WingL"),bird.Joint("WingR")};
                tip=new[]{bird.Joint("TipL"),bird.Joint("TipR")};
                foot=new[]{bird.Joint("FootL"),bird.Joint("FootR")};
            }
            public void Soar(HuntPort port,float t,float dt,Vector3 point,float yaw,float leaving,bool home)
            {
                if(t>=scheduled || last!=port.S.tide.revision || t<scheduled-1)
                {
                    last=port.S.tide.revision;
                    scheduled=t+.232f;
                    clearance=0;
                    foreach(var w in port.S.tide.works)
                    {
                        if((w.at-point.Flat()).sqrMagnitude>87 || w.Distance(point.Flat())>4.52f)continue;
                        float roof=w.Modular?w.TopExtent:WharfArt.Top(port.g.World.field,w)+w.Part.height;
                        clearance=Max(clearance,roof+1.76f);
                    }
                    var ship=port.S.tide.freight;
                    if(ship.Present && (ship.at-point.Flat()).sqrMagnitude<67)clearance=Max(clearance,6);
                }
                float departure=home?SmoothStep(0,1,leaving):1;
                float altitude=Max(point.y,clearance);
                if(altitude>point.y || bird.root.position.y>point.y+.06f)
                    altitude=MoveTowards(bird.root.position.y,altitude,dt*8);
                point.y=Lerp(point.y,altitude,departure);
                spread=SmoothStep(0,1,leaving*3.7f);
                float tucked=SmoothStep(0,1,(leaving-.12f)*3.78f);
                float tilt=Cos(t*1.11f+phase)*6;
                float power=leaving<1.53f?1:Max(.12f,SmoothStep(0,1,Sin(t*.71f+phase)));
                float cycle=t*13.68f+phase;
                bird.root.SetPositionAndRotation(point,Quaternion.Euler((tilt-2)*spread,yaw,(home?11:6+tilt)*spread));
                bird.Detail(13);
                bird.Turn("Head",Lerp(-13+Sin(t*4)*7,6,spread),Lerp(32*Cos(t*1.9f),5,spread),6*(1-spread));
                for(int n=0;n<2;n++)
                {
                    float sign=n*2-1;
                    var flap=Quaternion.Euler(0,0,sign*(-7+24*Sin(cycle)*power));
                    wing[n].localRotation=Quaternion.Slerp(Quaternion.Euler(-77,-9*sign,-75*sign),flap,spread);
                    tip[n].localRotation=Quaternion.Euler(0,0,sign*Lerp(-23,21-16*Sin(cycle-1.23f)*power,spread));
                    foot[n].localRotation=Quaternion.Euler(118*tucked,0,0);
                }
            }
        }
    }

    public sealed partial class HuntTides
    {
        internal Vector3 FerryPost=>post.parent.TransformPoint(0,.623f,0);
    }
}
