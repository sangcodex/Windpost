using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        internal TideGlint PierLight=>lines;
    }

    internal sealed partial class Roadstead
    {
        static readonly Color[] SealingWax=
        {
            new Color32(255,171,123,255),new Color32(251,197,105,255),new Color32(139,231,160,255),
            new Color32(229,138,242,255),new Color32(255,209,108,255),new Color32(116,193,246,255)
        };

        int notified=-1;
        void ShowConsignments()
        {
            var b=Book;
            var lines=g.Tides.PierLight;
            if(notified<0)notified=b.sealedAt;
            for(int i=0;i<Berths;i++)
            {
                var booth=booths[i];
                if((booth.root.position-Me.pos).sqrMagnitude>13*13)continue;
                int bit=1<<i;
                var where=booth.Joint("Grip").position;
                var color=SealingWax[i];
                if((b.sealedAt&bit)==0)
                {
                    if(b.Cargo(g.Local)!=i+1)continue;
                    if(i==0 && Valve(Now)<.54f || i==5 && Abs(Balance(Now))>4.87f || i==2 && !Me.tide)continue;
                    float pulse=.73f+.22f*Cos(Now*4.16f);
                    lines.Glow(where,.128f,color,pulse*.6f);
                    continue;
                }
                float age=Now-b.signedAt[i];
                if(age<0 || age>1.481f)continue;
                float t=Clamp01(age/1.393f);
                var dye=booth.Joint("Seal").position+booth.root.forward*.062f;
                if(i==0)where=booth.Joint("Pearl").position;
                else if(i==4)where=booth.Joint("Clap").position;
                else if(i==5)where=booth.Joint("Fish").position;
                if((notified&bit)==0 && age<.33f)
                    lines.Burst(where,color,9,.51f,i==2?Impact.Water:i==1?Impact.Sand:Impact.Steel);
                var target=Vector3.Lerp(where,dye,Clamp01(t*2));
                target.y+=.32f*Sin(PI*Clamp01(t*2));
                lines.Glow(target,.167f+.272f*Sin(PI*t),color,.92f*(1-t));
                if(t>.36f)
                {
                    float ring=InverseLerp(.36f,1,t);
                    var p=dye+booth.root.right*.17f;
                    for(int j=1;j<=18;j++)
                    {
                        float a=j*PI/9;
                        var q=dye+(.17f+.093f*ring)*(booth.root.right*Cos(a)+Vector3.up*Sin(a));
                        lines.Line(p,q,.017f,color,Sin(PI*ring)*.84f);
                        p=q;
                    }
                }
                int who=(b.deliveryHands&bit)==0?0:1;
                var body=g.Bodies[who];
                var worker=S.players[who];
                if(i!=3 || t>.66f || !worker.active || worker.hands<=0 || worker.gesture!=Chore.Lever ||
                    !body.root.gameObject.activeSelf || (where-worker.pos).sqrMagnitude>9)continue;
                var a0=g.Combat.Stance(who).Primary.Center;
                float tug=Clamp01(t*3);
                var end=Vector3.Lerp(a0,where,tug);
                var from=a0;
                for(int j=1;j<=17;j++)
                {
                    float u=j/17f;
                    var to=Vector3.Lerp(a0,end,u);
                    to.y-=4*u*(1-u)*(.245f-.21f*tug);
                    lines.Line(from,to,.022f,j%4>0?color:Color.white,.978f);
                    from=to;
                }
            }
            notified=b.sealedAt;
        }
    }
}
