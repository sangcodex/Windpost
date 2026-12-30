using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        struct Swell
        {
            public Vector2 port,starboard,right;
            public float time,force;
        }
        const float WashSeconds=1.46f;
        readonly Swell[] wake=new Swell[32];
        int wakeHead,wakeCount;
        float nextSplash;
        readonly float[] nextBlade=new float[2];
        static readonly int Disturbance=Shader.PropertyToID("_Disturbance");

        void Spray(Vector3 tip,int j)
        {
            float t=game.State.time;
            if(t<nextBlade[j] || Terrain.Ground(tip.Flat())>Level(tip.Flat())-.031f)return;
            nextBlade[j]=t+.57f;
            tip.y=Level(tip.Flat())+.049f;
            lines.Burst(tip,Spume,5,.29f,Impact.Water);
            if(t<nextSplash || (tip-Rider(game.Local).pos).sqrMagnitude>130)return;
            game.Sound("splash",1.19f+.06f*Sin(t),.25f);
            nextSplash=t+.82f;
        }

        void Wake(float t)
        {
            if(wakeCount>0 && (t<wake[wakeHead].time || t-wake[wakeHead].time>WashSeconds))
                wakeCount=0;
            if(Abs(State.knots)>.16f || State.towing>0)
            {
                if(wakeCount==0 || t-wake[wakeHead].time>=.047f)
                {
                    var right=skiff.right.Flat();
                    var at=Boat+skiff.forward.Flat()*(Sign(State.knots)*.43f);
                    if(wakeCount>0 && (at-wake[wakeHead].port).sqrMagnitude>6.25f)wakeCount=0;
                    wakeHead=(wakeHead+1)%wake.Length;
                    wakeCount=Min(wakeCount+1,wake.Length);
                    wake[wakeHead]=new Swell{
                        port=at-right*.673f,starboard=at+right*.673f,right=right,time=t,force=State.towing>0?1:drive};
                    Shader.SetGlobalVector(Disturbance,new Vector4(Boat.x,Boat.y,t,.66f));
                }
            }
            if(wakeCount<=1)return;
            Strand(t,-1);
            Strand(t,1);
        }

        void Strand(float t,int sign)
        {
            Vector3 last=default;
            bool paint=false;
            for(int j=0;j<wakeCount;j++)
            {
                ref var swell=ref wake[(wakeHead-j+wake.Length)%wake.Length];
                float age=(t-swell.time)/WashSeconds;
                if(age>1){wakeCount=j;break;}
                var start=sign<0?swell.port:swell.starboard;
                float drift=age*(1.03f+swell.force*.58f);
                float riffle=Sin(swell.time*37+sign*2.18f);
                float edge=drift+(.026f+age*.079f)*riffle;
                var at=start+swell.right*(edge*sign);
                float h=Level(at)+.051f+.012f*Sin(t*11+age*31);
                if(Terrain.Ground(at)>h-.065f || ConnectedSea(start)!=ConnectedSea(at) || Roadstead.Blocked(at,.04f))
                {paint=false;continue;}
                var point=at.Up(h);
                if(paint && (point-last).sqrMagnitude<.69f)
                {
                    float alpha=(.84f+.13f*riffle)*swell.force*(1-age);
                    var rim=swell.right.Up(0)*(.159f+.083f*riffle+age*.115f)*sign;
                    lines.Froth(last,point,.14f+.17f*age,Spume,alpha);
                    if(riffle>-.72f)lines.Froth(last+rim,point+rim,.09f,Color.white,alpha*.89f);
                    if(riffle>.3f)lines.Glow(point-rim*.46f,.042f,Spume,alpha);
                }
                last=point;
                paint=true;
            }
        }
    }

    sealed partial class TideGlint
    {
        public void Froth(Vector3 a,Vector3 b,float breadth,Color tint,float alpha)
        {
            var middle=(a+b)*.5f;
            var along=(b-a)*1.13f;
            var side=Vector3.Cross(along,Vector3.up).normalized*breadth;
            Strip(middle-along-side,middle+along-side,middle+along+side,middle-along+side,tint,alpha,alpha,true);
        }
    }
}
