using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Carving;

namespace Windpost
{
    sealed partial class WharfArt
    {
        static void Gauge(Carving face,Wharf part)
        {
            float zero=-part.lift*.18f-(part.type==Works.Gate?.83f:0);
            float z=part.type==Works.Gate?.312f:.455f;
            var ivory=Color(0xf0d593,Paint);
            var strong=Color(0xe66634,Paint);
            var backing=Color(0x164957,Paint);
            for(int side=-1;side<=1;side+=2)
            {
                float x=side*1.832f;
                face.Beam(V(x,zero-.53f,z*side),V(x,zero+1.035f,z*side),.245f,.077f,backing,.012f);
                for(int mark=-5;mark<=10;mark++)
                {
                    float width=mark==0?.19f:Abs(mark)%2==0?.149f:.091f;
                    face.Block(V(x+(.098f-width*.5f)*side,zero+mark*.1f,(z+.045f)*side),
                        width,mark==0?.041f:.023f,.017f,mark==0 || mark>=6?strong:ivory);
                }
                face.Tube(V(x,zero+1.015f,z*side),V(x,zero+1.015f,(z+.093f)*side),.048f,bronze);
            }
        }
    }

    public sealed partial class HuntTides
    {
        static readonly Color Foam=new Color(.75f,.96f,.96f);
        static readonly Color Bob=new Color(1,.67f,.28f);

        void Whitewater()
        {
            var eye=game.Eye.transform.position;
            if(eye.y>80)return;
            Windcaps();
            float time=game.State.time;
            int remaining=200;
            foreach(var w in State.works)
            {
                if(!w.Barrier || (w.at-eye.Flat()).sqrMagnitude>1024)continue;
                Vector2 across=w.Axis,front=w.Forward;
                if(w.Sluice)
                {
                    for(int s=-1;s<=1;s+=2)
                    {
                        var probe=w.at+(across*1.83f+front*.66f)*s;
                        if(grid.Depth(probe)<.08f)continue;
                        var line=w.at+(across*1.83f+front*(w.type==Works.Gate?.39f:.534f))*s;
                        var p=line.Up(Level(probe)+.051f);
                        lines.Line(p-across.Up(0)*.124f,p+across.Up(0)*.124f,.039f,Bob,.98f);
                    }
                    if(w.aperture==0 && w.Crest>=grid.Ceiling)continue;
                }
                else if(w.Crest>=grid.Ceiling)continue;
                var left=w.at-front*.77f;
                var right=w.at+front*.77f;
                float h=Level(left),other=Level(right);
                float speed=Abs(Vector2.Dot(Current(left)+Current(right),front))*.5f;
                if(speed<.015f || Abs(h-other)<.004f || Max(h,other)<w.Sill && w.type!=Works.ChainGate)continue;
                int sign=h>other?1:-1;
                float low=Min(h,other);
                float start=w.Sluice?.34f:.43f;
                float surge=Clamp01(speed*2.4f);
                int count=Min(remaining,5+CeilToInt(surge*23));
                for(int i=0;i<count;i++)
                {
                    float phase=Repeat(time*(.88f+speed*1.73f+(i%3)*.17f)+i*.72f,1);
                    float x=Sin(17.71f*i+3*w.id)*(w.Sluice?1.32f:1.83f);
                    var center=w.at+across*x+front*(sign*(start+phase*(.51f+surge*.79f)));
                    if(Terrain.Ground(center)>low+.04f)continue;
                    var a=center.Up(Lerp(low,Level(center),phase)+.038f+Sin(7*phase+i)*.019f);
                    var b=a+front.Up(0)*(.079f+surge*.157f)*sign+across.Up(0)*(.057f*Sin(time*2+i));
                    lines.Line(a,b,.018f+.035f*surge,Foam,Sin(PI*phase)*(.51f+.45f*surge));
                }
                remaining-=count;
                if(remaining<=0)break;
            }
        }
    }
}
