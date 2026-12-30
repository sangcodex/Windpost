using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    sealed partial class TideGlint
    {
        static readonly Color Fog=new Color(.72f,.95f,1),Foam=new Color(.23f,.88f,1),
            Brass=new Color(1,.68f,.18f),Coral=new Color(1,.27f,.06f),Violet=new Color(.68f,.39f,1);

        void Star(Vector3 p,float size,Color pigment,float weight)
        {
            var x=eye.right*size;
            var y=eye.up*size;
            Strip(p+y,p+x*.135f,p-y,p-x*.135f,Color.white,weight,weight);
            Strip(p+x*.78f,p+y*.116f,p-x*.78f,p-y*.116f,pigment,weight,weight);
            Glow(p,size*1.56f,pigment,.39f*weight);
        }

        public void Prime(Vector3 p,int role,float yaw,float u,float intensity)
        {
            if((p-eye.position).sqrMagnitude>625)return;
            float weight=Clamp01(u*2.1f);
            var x=Direction(yaw+90);
            var y=Vector3.up;
            var color=role==1?Fog:role==4?Brass:Tints[role];
            float radius=.18f+.31f*Sin(PI*u);
            Slice(p,x,y,radius,.021f,role==2?7:14,color,.84f*weight,u*PI);
            Glow(p,.33f+u*.27f,color,u*.58f*intensity);
            for(int j=0;j<7;j++)
            {
                float a=(j/7f+.61f*u)*2*PI;
                var ray=x*Sin(a)+y*Cos(a);
                var q=p+ray*(radius+.18f*(1-u));
                Line(q,p+ray*radius*.77f,.027f,color,weight);
                if(role==1 && j%3==0)Bolt(q,p,.015f,color,.78f*weight*intensity,Floor(u*8)+j);
                if(role==4)Line(q,q+y*(u*.13f),.019f,Coral,weight);
                if(role==2 || j%2==1)Star(q,.077f,color,weight);
            }
            Star(p,.09f+.09f*u,color,weight*intensity);
        }

        public void Glyph(Vector3 p,int role,float u,float r,float intensity,float yaw)
        {
            if((p-eye.position).sqrMagnitude>1600)return;
            float a=SmoothStep(0,1,InverseLerp(1,.45f,u));
            float t=1-Pow(1-u,3);
            switch(role)
            {
                case 0:Covenant(p,r*t,a,u,intensity);break;
                case 1:Lightning(p,r,t,u,a,intensity);break;
                case 2:Orrery(p,r,t,u,a,intensity);break;
                case 3:Surge(p,r*t,a,u,yaw,intensity);break;
                case 4:Furnace(p,r,t,u,a,intensity);break;
            }
        }

        public void Protection(Vector3 p,float time,float alpha)
        {
            if((p-eye.position).sqrMagnitude>324)return;
            for(int j=0;j<3;j++)
            {
                float angle=j*120+time*76;
                var spot=p+Vector3.up*(.74f+.09f*Cos(time*3.51f+j*2.09f))+Direction(angle)*.54f;
                var x=Direction(angle+90)*.061f;
                var y=Vector3.up*.116f;
                Strip(spot+x,spot+y,spot-x,spot-y,Brass,alpha*.87f,.22f*alpha);
                Line(spot+y,spot-y,.017f,Fog,alpha);
            }
        }

        // Seven copper shield rims and a travelling blue veil. The central
        // wake fades first to leave both players' weapons readable.
        void Covenant(Vector3 p,float r,float alpha,float u,float intensity)
        {
            float rise=Sin(u*PI);
            Ring(p,0,360,r,.089f,Foam,.71f*alpha,42);
            Ring(p,0,360,r*.927f,.044f,Brass,alpha,42);
            for(int k=0;k<7;k++)
            {
                float a=360*k/7f+u*28;
                var ray=Direction(a);
                var center=p+ray*r*.938f;
                float h=(.23f+1.21f*rise)*alpha;
                var tip=center+Vector3.up*h-ray*.22f*rise;
                var left=p+Direction(a-24)*r*.933f;
                var right=p+Direction(a+24)*r*.933f;
                var l=Vector3.Lerp(left,tip,.27f)+Vector3.up*(.41f*h);
                var b=Vector3.Lerp(right,tip,.27f)+Vector3.up*(.41f*h);
                Strip(left,right,b,l,Foam,.27f*alpha,.045f*alpha);
                Strip(l,b,tip,tip,Foam,.06f*alpha,.24f*alpha);
                Line(l,tip,.024f,Fog,alpha);
                Line(b,tip,.024f,Fog,alpha);
                Line(Vector3.Lerp(l,b,.25f),tip,.035f,Brass,alpha);
                Line(Vector3.Lerp(l,b,.75f),tip,.035f,Brass,alpha);
                Star(tip,.104f,Brass,alpha*intensity);
                Line(center,tip,.024f,Fog,alpha*.81f);
            }
        }

        void Lightning(Vector3 p,float r,float t,float u,float a,float intensity)
        {
            float seed=Floor(u*11);
            float flash=a*InverseLerp(.61f,.2f,u);
            Color tone=new Color(.38f,.69f,1);
            Color line=new Color(.79f,1,.56f);
            var point=p+Vector3.up*.32f;
            var sky=p+Vector3.up*6+Vector3.right*.77f;
            if(flash>0)
            {
                var elbow=Vector3.Lerp(point,sky,.54f)-Vector3.right*.785f;
                Bolt(sky,elbow,.096f,tone,flash*(.46f+.54f*intensity),seed+3);
                Bolt(elbow,point,.121f,Fog,flash*(.48f+.52f*intensity),seed);
                Bolt(elbow+Vector3.right*.18f,p+Direction(9)*.93f,.035f,tone,flash,seed+2);
                Glow(point,1.58f,tone,flash*intensity*.64f);
                Star(point,.39f,line,flash*intensity);
            }
            Ring(p,0,360,r*t,.063f,line,a*.82f,12);
            for(int j=0;j<6;j++)
            {
                var ray=Direction(j*60+24);
                var edge=p+ray*(r*t);
                var spike=edge+Vector3.up*(.13f+.61f*a);
                Line(edge,spike,.025f,line,a);
                Bolt(Vector3.Lerp(p,spike,.29f),spike,.028f,tone,a*.74f,seed+j);
                Star(spike,.119f,line,flash*intensity);
            }
        }

        void Orrery(Vector3 p,float r,float t,float u,float a,float intensity)
        {
            var center=p+Vector3.up*(.56f+.37f*Sin(PI*u));
            var warm=new Color(1,.74f,.46f);
            float radius=r*Lerp(.32f,.88f,t);
            Ring(p,0,360,r*t,.091f,Violet,.81f*a,35);
            Ring(p,0,360,r*t*.914f,.037f,Fog,a,35);
            for(int j=0;j<7;j++)
            {
                float angle=(j/7f+u*.34f)*360;
                var mark=p+Direction(angle)*radius;
                Line(mark,p+Direction(angle+720/7f)*radius,.028f,warm,.78f*a);
                var star=mark+Vector3.up*(.22f+.41f*(1+Sin(angle*Deg2Rad*3)));
                Line(mark,star,.014f,Violet,.73f*a);
                Star(star,.12f+.027f*(j%3),Violet,a);
            }
            for(int j=-1;j<=1;j+=2)
            {
                float turn=PI*(.24f+u*.75f);
                var x=Direction(j*110*u);
                var y=(Direction(j*110*u+90)+Vector3.up*.74f*j).normalized;
                Slice(center,x,y,radius*.8f,.03f,34,j>0?Violet:warm,a,turn);
                var star=center+(x*Sin(turn*3)+y*Cos(turn*3))*radius*.8f;
                Star(star,.291f,warm,a);
            }
            Glow(center,r*.51f,Violet,intensity*.42f*a);
        }

        void Surge(Vector3 p,float r,float a,float u,float yaw,float intensity)
        {
            float flow=Sin(u*PI);
            for(int k=0;k<3;k++)
            {
                float start=yaw+k*120+88*u;
                Vector3 last=p,crest=p;
                for(int j=0;j<=18;j++)
                {
                    float t=j/18f;
                    var ray=Direction(start+t*104);
                    var basePoint=p+ray*r*(.66f+.34f*t);
                    var top=basePoint+Vector3.up*(.096f+1.2f*flow*Sin(t*PI*.83f))
                            +ray*(.21f*flow);
                    if(j>0)
                    {
                        Strip(last,basePoint,top,crest,Foam,.065f*a,.44f*a);
                        Line(crest,top,.046f,Fog,.96f*a);
                        Line(Vector3.Lerp(last,crest,.52f),Vector3.Lerp(basePoint,top,.52f),.032f,Foam,.75f*a);
                    }
                    if(j%3==0)Spark(top+Vector3.up*(.144f+.21f*Sin(t*PI*4)),.044f,Fog,intensity*a);
                    last=basePoint;crest=top;
                }
                Ring(p,start,92,r*.56f,.052f,Foam,.81f*a,13);
            }
        }

        void Furnace(Vector3 p,float r,float t,float u,float a,float intensity)
        {
            float radius=r*.88f*t;
            Ring(p,0,360,r*t,.155f,Coral,.72f*a,24);
            Ring(p,0,360,radius,.041f,Brass,.76f*a,24);
            for(int j=0;j<9;j++)
            {
                float yaw=j*40+14;
                var ray=Direction(yaw);
                var side=Direction(yaw+90);
                var edge=p+ray*radius;
                var point=p+ray*.27f;
                for(int k=1;k<=4;k++)
                {
                    var next=Vector3.Lerp(p,edge,.24f*k)+side*(.12f*Sin(k*1.78f+j));
                    Line(point,next,.139f,Coral,.76f*a);
                    Line(point,next,.058f,Brass,.97f*a);
                    point=next;
                }
                float rise=(.14f+1.29f*Sin(u*PI)+.31f*Cos(j*4))*a;
                var tip=edge+Vector3.up*rise+ray*.19f;
                var x=side*.131f;
                Strip(edge-x,edge+x,tip,tip,Coral,.87f*a,.17f*a);
                Line(edge,Vector3.Lerp(edge,tip,.74f),.089f,Brass,a);
                Glow(edge,.78f,Coral,.54f*a*intensity);
                for(int k=0;k<4;k++)
                {
                    var ember=edge+side*(.32f*Sin(k+j*4))+
                        Vector3.up*(.1f+(u+.11f*k)*(2.13f+.37f*k))+ray*(u-.12f*k);
                    Spark(ember,.052f,k%2==0?Coral:Brass,a*intensity);
                }
            }
        }
    }
}
