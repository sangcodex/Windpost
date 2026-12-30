using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    sealed partial class TideGlint
    {
        public static Color Tone(Engraving pattern)=>pattern switch {
            Engraving.Tide=>new Color(.027f,.54f,.96f),
            Engraving.Ember=>new Color(1,.223f,.015f),
            Engraving.Storm=>new Color(.31f,.511f,1),
            Engraving.Star=>new Color(.81f,.21f,1),
            Engraving.Grove=>new Color(.27f,.92f,.086f),
            _=>Color.white
        };

        void Spark(Vector3 p,float radius,Color tone,float alpha)
        {
            var x=eye.right*radius;
            var y=eye.up*radius;
            Strip(p+x,p+y,p-x,p-y,tone,alpha,.32f*alpha);
        }

        void Bolt(Vector3 a,Vector3 b,float width,Color tone,float alpha,float seed)
        {
            var prev=a;
            var side=Vector3.Cross(b-a,eye.position-a).normalized;
            for(int j=1;j<=8;j++)
            {
                float u=j*.125f;
                var p=Vector3.Lerp(a,b,u);
                p+=side*(width*3.7f*Sin(seed+11*j)*Sin(u*PI));
                Line(prev,p,width*1.9f,tone,alpha*.34f);
                Line(prev,p,width,Color.white,alpha);
                prev=p;
            }
        }

        public void Inlay(Transform weapon,int w,Engraving mark,float time,float pulse)
        {
            if(mark==Engraving.Plain || (weapon.position-eye.position).sqrMagnitude>441)return;
            var tone=Tone(mark);
            var start=weapon.position;
            var along=weapon.up;
            var across=weapon.right;
            var normal=weapon.forward;
            float reach=w==Staff?.855f:w==Bow?.278f:Length[w]*.92f;
            float seed=Floor(time*18)*1.15f;
            float shine=.41f+.26f*pulse+.12f*Sin(time*6);
            float hilt=w==Heavy?.265f:.14f;
            float rim=w==Heavy?.112f:w==Spear?.039f:.073f;
            var edge=normal*rim;
            Line(start+edge+along*hilt,start+edge*.33f+along*reach,.035f,tone,shine);
            Line(start-edge+along*hilt,start-edge*.33f+along*reach,.035f,tone,shine);
            Glow(start+along*reach,.136f,tone,shine*.73f);
            if(mark==Engraving.Storm)
            {
                if(Repeat(time,.72f)<.15f || pulse>.15f)
                    Bolt(start+along*.155f,start+along*reach,.012f,tone,shine,seed);
                else Spark(start+along*.182f,.046f,tone,shine);
                return;
            }
            int count=w==Twins?5:8;
            Vector3 last=default;
            for(int j=0;j<count;j++)
            {
                float u=Repeat(j/(float)count+time*(mark==Engraving.Star?.16f:.51f),1);
                float angle=u*PI*3+time*1.69f;
                float height=Lerp(.16f,reach,u);
                var ring=across*Cos(angle)+normal*Sin(angle);
                Vector3 point=start+along*height+ring*(mark==Engraving.Star?.104f:.058f);
                if(mark==Engraving.Ember)
                {
                    point+=Vector3.up*(.137f*Repeat(time*1.73f+.31f*j,1));
                    Line(point,point+Vector3.up*.042f,.022f,tone,shine*Sin(PI*u));
                }
                else if(mark==Engraving.Grove)
                {
                    if(j>0 && (point-last).sqrMagnitude<.137f)Line(last,point,.019f,tone,shine);
                    var leaf=point+ring*.061f;
                    Strip(point,leaf+along*.032f,leaf+ring*.048f,leaf-along*.021f,tone,shine,shine*.31f);
                }
                else
                {
                    if(mark==Engraving.Tide && j>0 && (point-last).sqrMagnitude<.14f)Line(last,point,.023f,tone,shine);
                    Spark(point,.017f+.018f*Sin(u*PI),tone,shine);
                }
                last=point;
            }
        }

        public void Flourish(Engraving mark,Vector3 p,Vector3 arc,float u,float scale)
        {
            if(scale<=0 || u>=1)return;
            var tone=Tone(mark);
            float open=Sqrt(u);
            float alpha=scale*(1-u);
            Vector3 up=Vector3.up;
            var lift=up*(open*.69f);
            switch(mark)
            {
                case Engraving.Tide:
                    for(int j=0;j<3;j++)
                    {
                        float yaw=j*120+open*155;
                        var center=p+lift*.46f;
                        Ring(center,yaw,109,.16f+1.04f*open,.15f,tone,alpha*.92f,14);
                        Ring(center+up*.042f,yaw,86,.217f+1.04f*open,.03f,Fog,alpha,14);
                        var end=center+Direction(yaw+54)*(.157f+1.04f*open);
                        Glow(end,.17f,tone,alpha);
                        for(int n=1;n<=4;n++)
                        {
                            var start=Vector3.Lerp(p,end,n*.25f);
                            var drop=start+up*(u*(3.1f-n*.25f)-2.1f*u*u);
                            Line(drop,drop+up*(.095f*alpha),.055f,tone,alpha);
                        }
                    }
                    break;
                case Engraving.Storm:
                    if(u>=.63f)break;
                    var top=p+up*1.76f;
                    var high=arc==default?top:arc+up*1.12f;
                    float seed=Floor(u*27);
                    Bolt(p,top,.057f,tone,alpha,seed);
                    if(arc!=default)
                    {
                        Bolt(top,high,.046f,tone,alpha,seed+3);
                        Bolt(high,arc,.052f,tone,alpha,seed+5);
                    }
                    for(int j=0;j<3;j++)
                    {
                        var a=p+up*(.38f+j*.383f);
                        var b=a+Direction(j*115+seed*32)*(.5f+.22f*j)+up*(.5f-j*.2f);
                        Bolt(a,b,.02f,tone,.83f*alpha,seed+j);
                    }
                    Star(top,.193f,tone,alpha);
                    break;
                case Engraving.Star:
                    var centerStar=p+lift*1.06f;
                    var right=eye.right;
                    var vertical=(eye.up+Direction(22+u*165)*.49f).normalized;
                    for(int j=0;j<7;j++)
                    {
                        float a=(j/7f+u*.36f)*2*PI;
                        float b=a+PI*4/7;
                        float r=.124f+.978f*open;
                        var v=centerStar+(right*Cos(a)+vertical*Sin(a))*r;
                        var w=centerStar+(right*Cos(b)+vertical*Sin(b))*r;
                        Line(v,w,.029f,tone,alpha);
                        Star(v,.11f*alpha,tone,alpha);
                    }
                    break;
                case Engraving.Ember:
                    for(int j=0;j<14;j++)
                    {
                        float size=.087f+.038f*(j%3);
                        var side=Direction(j*137+31*u);
                        var spark=p+side*open*(.724f+.15f*(j%4));
                        spark.y+=u*(2.81f+j%3*.782f)-3.31f*u*u;
                        var tail=spark-side*size-up*(.154f*alpha);
                        Glow(spark,.212f,Coral,alpha*.68f);
                        Line(spark,tail,.062f,Coral,alpha);
                        Spark(spark,size*.45f,Brass,alpha*.88f);
                    }
                    break;
                case Engraving.Grove:
                    for(int j=0;j<5;j++)
                    {
                        var last=p;
                        for(int n=1;n<=7;n++)
                        {
                            float growth=open*n/7;
                            var side=Direction(j*72+85*growth);
                            var tip=p+side*(.973f*Sin(growth*PI*.68f))+up*(growth*growth*1.37f);
                            Line(last,tip,.048f,tone,alpha);
                            if(n>=3 && n%2==1)
                            {
                                var vein=side*.217f+up*.128f;
                                var blade=Vector3.Cross(vein,eye.forward)*.28f;
                                var mid=tip+vein*.64f;
                                Strip(tip,mid+blade,tip+vein,mid-blade,tone,alpha,alpha*.76f);
                                Line(tip,tip+vein,.018f,Fog,alpha);
                            }
                            last=tip;
                        }
                    }
                    break;
            }
        }
        public void Affliction(QuayEnemy enemy,float radius,float time)
        {
            if(enemy.burning>0)
            {
                for(int j=0;j<9;j++)
                {
                    float age=Repeat(time*1.47f+j*.447f,1);
                    var at=enemy.pos+Direction(j*40+17*time)*radius+Vector3.up*(age+.214f);
                    Line(at,at+Vector3.up*.195f,.067f,Tone(Engraving.Ember),1-age);
                    Glow(at,.16f,Coral,.77f*(1-age));
                }
            }
            if(enemy.rooted<=0)return;
            var green=Tone(Engraving.Grove);
            for(int j=0;j<3;j++)
            {
                var last=enemy.pos+Direction(120*j)*radius*1.21f;
                for(int i=1;i<9;i++)
                {
                    var point=enemy.pos+Direction(120*j+i*15)*radius*(1.26f-.052f*i)+Vector3.up*(i*.101f);
                    Line(last,point,.051f,green,Min(1,enemy.rooted*5));
                    if(i%3==0)Spark(point,.082f,green,Min(1,enemy.rooted*4));
                    last=point;
                }
            }
        }
    }
}
