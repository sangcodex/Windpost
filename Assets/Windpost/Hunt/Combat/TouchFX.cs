using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    sealed partial class TideGlint
    {
        void Slice(Vector3 center,Vector3 right,Vector3 up,float radius,float band,int sides,
            Color color,float alpha,float turn)
        {
            Vector3 prev=center+(right*Cos(turn)+up*Sin(turn))*radius;
            for(int k=1;k<=sides;k++)
            {
                float t=turn+2*PI*k/sides;
                var next=center+(right*Cos(t)+up*Sin(t))*radius;
                Line(prev,next,band,color,alpha);
                prev=next;
            }
        }

        internal void Touch(Vector3 p,Impact effect,Color tone,float u,float intensity)
        {
            if(intensity<=0 || u>=1)return;
            float age=Sqrt(u);
            float alpha=intensity*(1-u);
            if(u<.21f && effect!=Impact.Dodge)
            {
                float impact=InverseLerp(.21f,0,u);
                Glow(p,.18f+.27f*impact,tone,.64f*impact*intensity);
                if(effect!=Impact.Water && effect!=Impact.Sand)Spark(p,.122f*impact,Color.white,.84f*alpha);
            }
            if(effect==Impact.Water)
            {
                Ring(p,0,360,.116f+.71f*age,.041f,tone,alpha);
                Ring(p,0,360,.04f+.51f*age,.018f,Color.white,alpha);
            }
            if(effect==Impact.Parry || effect==Impact.Finish || effect==Impact.Intercept)
            {
                float r=.06f+.62f*age;
                var right=eye.right;
                var up=eye.up;
                var point=p-eye.forward*.062f;
                int sides=effect==Impact.Finish?7:10;
                Slice(point,right,up,r,.027f*alpha,sides,tone,alpha,age);
                Slice(point,right,up,r*.74f,.014f*alpha,sides,Color.white,alpha,-age);
                for(int i=0;i<sides;i++)
                {
                    float a=i*2*PI/sides+age;
                    var ray=right*Sin(a)+up*Cos(a);
                    Line(point+ray*r*.78f,point+ray*r*(i%2==0?1.43f:1.16f),.019f*alpha,tone,alpha);
                }
                if(u<.24f)Spark(p,.16f*alpha,Color.white,alpha);
            }
            if(effect==Impact.Break || effect==Impact.Finish)
            {
                Ring(p,0,360,.13f+1.14f*age,.084f*alpha,tone,alpha*.86f,25);
                for(int j=0;j<11;j++)
                {
                    var ray=Direction(137.51f*j);
                    var at=p+ray*age*(.45f+.16f*(j%4));
                    at.y+=u*(1.75f+j%3*.31f)-2.394f*u*u;
                    var x=Quaternion.AngleAxis(j*51+u*300,ray)*Vector3.up*(.04f+.02f*(j%3))*alpha;
                    var y=Vector3.Cross(ray,x)*1.46f;
                    Strip(at+x,at+y,at-x,at-y*.67f,j%2==0?Tints[5]:new Color(.31f,.6f,.62f),alpha,.67f*alpha);
                    Line(at+x,at+y,.012f*alpha,Color.white,alpha);
                }
            }
            if(u<.34f && (effect==Impact.Steel || effect==Impact.Weak || effect==Impact.Shell))
            {
                float k=InverseLerp(.34f,0,u)*intensity;
                var a=(eye.right+eye.up*.62f).normalized;
                var b=Vector3.Cross(a,eye.forward);
                float radius=effect==Impact.Weak?.56f:.29f;
                Strip(p-a*radius,p+b*.054f,p+a*radius,p-b*.054f,tone,.03f,k);
                Spark(p,.12f*k,Color.white,k);
            }
        }
    }
}
