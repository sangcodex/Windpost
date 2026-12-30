using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;
using static Windpost.Carving;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        // The inner plateau and the six quay heads are level. A rocky eastern
        // spine rises behind the hall, with a path climbing over the saddle.
        internal static SeaShelf.Survey Island(Vector2 p)
        {
            Vector2 q=Lane(p);
            float x=q.x,z=q.y,side=Abs(x);
            float weather=PerlinNoise(45+x*.15f,53+z*.12f)-.5f;
            float grit=PerlinNoise(15+x*.39f,47+z*.44f)-.5f;
            float shore=Min(34-side+weather*7+Sin(z*.55f)*2,25+z+weather*7+Sin(x*.37f)*2);
            shore=Min(shore,Line+weather*5+1.76f*Cos(x*.61f)+.45f*Sin(x*.98f)-z);
            float mainland=1.9f+weather*.92f+grit*.31f;
            float rise=Exp(-Pow((z+16.75f)*.147f,2));
            mainland+=rise*(3.73f+Sin(x*.34f)*1.21f+weather*2.43f);
            float trail=Abs(x-2.7f*Sin(z*.24f)-7);
            float lane=Field.Smooth(1.62f,.4f,trail)*Field.Smooth(-6,-10,z);
            float summit=(q-new Vector2(7,-16.9f)).magnitude;
            mainland=Lerp(mainland,5.33f,Field.Smooth(6.3f,3.71f,summit));
            float deck=Lerp(Market,Deck,Field.Smooth(7.5f,Line,z));
            float wall=Field.Smooth(29,25.88f,side);
            float flat=wall*Field.Smooth(-14.73f,-8.17f,z);
            float native=Lerp(-2.65f,mainland,Field.Smooth(-3.25f,5.8f,shore));
            float y=Lerp(native,Lerp(-2.65f,deck,Field.Smooth(Line+.491f,Line,z)),flat);
            float track=1-Field.Smooth(1.6f,3.56f,Abs(z-8.63f));
            float market=1-Field.Smooth(1.072f,1.951f,Abs(z-4.73f));
            float entrance=1-Field.Smooth(3.9f,5.87f,side);
            float passage=Field.Smooth(1.66f,.841f,Abs(Repeat(x,9)-4.5f));
            float quay=Max(track,market)+Max(entrance,passage)*Field.Smooth(1,2,z);
            float hall=1-Field.Smooth(4.85f,5.86f,Max(side,Abs(z+2.28f)));
            float road=Clamp01(Max(quay,hall)*flat+grit*.12f);
            float line=Clamp01(lane+road+(.49f+weather)*Field.Smooth(1.42f,.55f,Abs(side-23.13f)));
            float contact=Clamp01(.712f*hall+.245f*passage*Field.Smooth(4,3,z))*flat;
            return new SeaShelf.Survey(y,line,contact,road);
        }

        // The retaining course faces the bay. The height rakes at every berth
        // are visible on the last boards, even during an ebb.
        void Foundations()
        {
            for(int bay=0;bay<6;bay++)
            {
                float mid=Berth(bay);
                var wall=new Carving();
                wall.Ashlar(V(mid,-2.706f,Line+.093f),8.996f,3.633f,.34f);
                for(int j=0;j<10;j++)
                {
                    float x=mid+(j-4.5f)*.9f;
                    wall.Block(V(x,.988f,Line+.026f),.891f,.156f,.624f,(j+bay)%3==1?Color(0xbcb19d,Stone):Limestone);
                }
                for(int hand=-1;hand<=1;hand+=2)
                {
                    float x=mid+3.863f*hand;
                    wall.Block(V(x,.156f,Line+.286f),.167f,1.832f,.154f,Tar);
                    wall.Block(V(x,.493f,Line+.371f),.188f,.098f,.036f,Iron);
                    wall.Block(V(x,.902f,Line+.371f),.188f,.103f,.036f,BrassEdge);
                    for(int j=0;j<11;j++)
                        wall.Block(V(x,.869f-j*.13f,Line+.374f),j%5==0?.132f:.076f,.024f,.031f,Ivory);
                }
                for(int j=0;j<30;j++)
                {
                    float x=mid-4.479f+j*.301f;
                    float depth=.672f+.237f*Sin(x*3.27f);
                    wall.Block(V(x,-.032f-depth*.5f,Line+.272f),.289f,depth,.035f,
                        Color(j%4==1?0x556d57:0x4f6553,Stone));
                }
                Bake(wall,port,"Course "+(bay+1));
            }
            Solid(port,V(0,-.807f,Line+.114f),54,3.747f,.452f);
        }
    }
}
