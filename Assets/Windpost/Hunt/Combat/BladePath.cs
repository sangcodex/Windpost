using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    // Separate left and right ribbons. Samples remain in world space while
    // the wrist advances, so movement after a strike cannot drag its trail.
    sealed class BladePath
    {
        public struct Sample
        {
            public Vector3 tip,basePoint;
            public float time;
        }

        const int Capacity=48;
        readonly Sample[] trace=new Sample[Capacity];
        public int Count {get;private set;}
        int head,series=-1;
        float last,stamp;
        Vector3 origin;

        public Sample Read(int ago)=>trace[(head-ago+Capacity)%Capacity];

        public void SampleArc(Transform blade,Vector3 foot,Duel d,StrokeTime span,bool other,float now)
        {
            int w=d.strike;
            float first=span.start,lastEdge=span.end;
            if(w==Twins)
            {
                if(other)first=Lerp(first,lastEdge,.22f);
                else lastEdge=Lerp(first,lastEdge,.78f);
            }
            float age=d.age;
            if(d.series!=series || age<last || (origin-foot).sqrMagnitude>2.56f)
            {
                series=d.series;
                Count=0;
                origin=foot;
                last=stamp=0;
            }
            if(last<lastEdge && age>=first && age>last)
            {
                var facing=Quaternion.Euler(0,d.aim,0);
                float begin=Max(first,last),end=Min(lastEdge,age);
                float length=span.Flow(end)-span.Flow(begin);
                int samples=Max(1,CeilToInt(length*(d.cut==Cut.Turn || d.cut==Cut.Counter?37:22)));
                for(int j=Count==0?0:1;j<=samples;j++)
                {
                    float point=Lerp(begin,end,j/(float)samples);
                    float mix=InverseLerp(last,age,point);
                    head=(head+1)%Capacity;
                    Count=Min(Capacity,Count+1);
                    ref var sample=ref trace[head];
                    sample.time=stamp>0?Lerp(stamp,now,mix):now+point-age;
                    if(point==age)
                    {
                        sample.tip=blade.position+blade.up*Length[w];
                        sample.basePoint=blade.position;
                        continue;
                    }
                    Blade(d.cut,w,span.Flow(point),out var grip,out var tip,other,d.tilt);
                    Vector3 p=Vector3.Lerp(origin,foot,mix);
                    sample.basePoint=p+facing*grip;
                    sample.tip=p+facing*tip;
                }
            }
            origin=foot;
            last=age;
            stamp=now;
        }
    }

    sealed partial class TideGlint
    {
        public void Wake(BladePath path,Transform blade,Vector3 foot,Duel d,StrokeTime span,
            bool mirrored,float now,Engraving mark,int appearance)
        {
            path.SampleArc(blade,foot,d,span,mirrored,now);
            if(path.Count<2 || (blade.position-eye.position).sqrMagnitude>676)return;
            int w=d.strike;
            float life=w==Twins?.084f:w==Heavy?.113f:.112f;
            var prev=path.Read(0);
            if(now-prev.time>.069f)return;
            Color tint=mark!=Engraving.Plain?Tone(mark):d.cut==Cut.Crush?Tints[Heavy]:
                d.cut==Cut.Finish?Tints[0]:Tints[w];
            if(mark==Engraving.Plain)
            {
                if(appearance==StarfallWardrobe.MoonRose)tint=new Color(1,.095f,.275f);
                if(appearance==StarfallWardrobe.Meteor)tint=new Color(1,.283f,.05f);
                if(appearance==StarfallWardrobe.Evelyn || appearance==StarfallWardrobe.Drift)tint=new Color(.056f,.82f,1);
                if(appearance==StarfallWardrobe.Kael || appearance==StarfallWardrobe.Strand)tint=new Color(.94f,.186f,.091f);
            }
            float width=w==Twins?.25f:w==Heavy?.278f:w==Spear?.28f:.41f;
            float release=(1-SmoothStep(0,1,(now-prev.time)/.069f))*(appearance>=StarfallWardrobe.LegacyCount?.66f:1);
            Glow(prev.tip,.146f,tint,.33f*release);
            for(int j=1;j<path.Count;j++)
            {
                var next=path.Read(j);
                float age=InverseLerp(now-life,now,next.time);
                float weight=release*age*age;
                float taper=width*Lerp(.16f,1,age);
                if(weight<=0)break;
                var a=Vector3.Lerp(prev.tip,prev.basePoint,.038f);
                var b=Vector3.Lerp(next.tip,next.basePoint,.038f);
                Strip(prev.tip,next.tip,b,a,Color.white,weight,.76f*weight);
                var low=Vector3.Lerp(prev.tip,prev.basePoint,taper);
                var far=Vector3.Lerp(next.tip,next.basePoint,taper);
                Strip(a,b,far,low,tint,.76f*weight,0);
                var inner=Vector3.Lerp(prev.tip,prev.basePoint,taper*.61f);
                var tail=Vector3.Lerp(next.tip,next.basePoint,taper*.61f);
                Line(inner,tail,.013f,tint,.58f*weight);
                if(w==Heavy || d.cut==Cut.Turn)
                {
                    var away=Vector3.LerpUnclamped(prev.basePoint,prev.tip,1.064f);
                    var end=Vector3.LerpUnclamped(next.basePoint,next.tip,1.064f);
                    Line(away,end,.025f,Color.white,.37f*weight);
                }
                prev=next;
            }
        }
    }
}
