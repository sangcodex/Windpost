using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        // Match the indent of each curb stone to the adjoining piece. Leaving
        // the joint open shows the submerged foundation, even from the stair.
        static void Cobbles(Carving c,float x0,float x1,float z0,float z1,float floor,int rows,int key)
        {
            var normal=Carving.Color(0x887c70,Carving.Stone);
            var pale=Carving.Color(0xa39789,Carving.Stone);
            var rust=Carving.Color(0x8d7160,Carving.Stone);
            var wet=Carving.Color(0x576766,Carving.Stone);
            float pitch=(z1-z0)/rows;
            for(int row=0;row<rows;row++)
            {
                float z=z0+pitch*row;
                for(float x=x0;x<x1-.01f;)
                {
                    key=unchecked(31*key+23749)&4095;
                    float w=.72f+(key%13)*.034f;
                    if(x1-(x+w)<.482f)w=x1-x;
                    bool tread=z>=13.96f && z<15.526f || Abs(7.66f-x)<.97f && z<8;
                    if((key%67!=0 || tread) && !(z>=10.4f && z<15.328f && Abs(x+w*.5f)<.68f))
                    {
                        float y=floor+.005f+(key%5)*.0012f;
                        float clip=.067f+(key%9)*.012f;
                        float a=x+.012f,b=x+w-.012f,d=z+.014f,e=z+pitch-.014f;
                        var tint=key%4==0?rust:key%7==1 || tread?pale:key%6==0?wet:normal;
                        var q=V(a,y,d);
                        var r=V(a,y,e);
                        var s=V(b,y,e);
                        var u=V(b,y,d+clip);
                        var v=V(b-clip,y,d);
                        c.Quad(q,r,s,v,tint);
                        c.Triangle(s,u,v,tint);
                        c.Quad(u,u-Vector3.up*.037f,v-Vector3.up*.037f,v,tint,.76f);
                        c.Quad(q,v,v-Vector3.up*.03f,q-Vector3.up*.03f,tint,.69f);
                        if(key%14==0)
                        {
                            c.Triangle(q+V(.118f,.0016f,.019f),v+V(-.12f,.0016f,.016f),
                                q+V(.194f,.0016f,.005f),Limestone);
                        }
                    }
                    x+=w;
                }
            }
        }

        void HistoricPavement(Carving c)
        {
            Cobbles(c,-10.936f,10.916f,9.241f,16.48f,Street,12,31);
            var salt=Carving.Color(0xb9d3c1,Carving.Stone);
            for(int sign=-1;sign<=1;sign+=2)
            {
                // The iron cart lines meet brass forks outside each shop.
                float z=14.716f+sign*.514f;
                c.Block(V(0,Street+.012f,z),15.46f,.008f,.072f,Iron);
                for(int j=-18;j<=18;j++)
                {
                    c.Block(V(j*.411f,Street+.017f,z),.389f,.004f,.016f,j%3==0?BrassEdge:Slate);
                    if(j%3==0)c.Tube(V(j*.411f,Street+.019f,z),V(j*.411f,Street+.024f,z),.022f,Gilt,6);
                }
                for(int j=-1;j<=1;j++)
                {
                    float x=j*5.516f+sign*.425f;
                    c.Block(V(x,Street+.015f,15.651f),.049f,.008f,1.643f,BrassEdge);
                    c.Block(V(x,Street+.017f,16.296f),.132f,.009f,.127f,Iron);
                }
                for(int j=0;j<7;j++)
                {
                    var p=V(.863f*sign,Street+.013f,10.993f+j*.496f);
                    c.Block(p,.181f,.013f,.435f,Iron);
                    for(int k=0;k<4;k++)
                        c.Block(p+V(0,.009f,.094f*(k-1.5f)),.207f,.012f,.027f,BrassEdge);
                }
                float xWall=sign*10.88f;
                for(int j=0;j<22;j++)
                {
                    var p=V(xWall,-2.429f+.013f*Sin(1.832f*j),9.529f+.478f*j);
                    c.Block(p,.053f,.062f+.027f*Cos(4.19f*j),.486f,salt);
                    c.Block(p+V(0,-.103f,0),.058f,.059f+.167f*Abs(Sin(j*2.19f)),.391f,Slate);
                }
            }
            // The crane driver left his cork floats to dry on the western beam.
            HangingNet(c,V(-7.722f,.523f,11.12f),4.123f,2.03f,false);
            HangingNet(c,V(-10.694f,.373f,15.356f),4.351f,1.838f,true);
            for(int j=0;j<3;j++)
            {
                float x=(j-1)*5.516f;
                var p=V(x,Street+.023f,15.686f);
                c.Ring(p,.279f,.016f,BrassEdge,false,16);
                c.Ring(p,.224f,.009f,Iron,false,16);
                for(int i=0;i<=j;i++)
                    c.Beam(p+V((i-j*.5f)*.087f,0,-.131f),p+V((i-j*.5f)*.087f,0,.131f),
                        .029f,.012f,Gilt,0);
            }
        }

        static void HangingNet(Carving c,Vector3 left,float span,float height,bool facing)
        {
            var line=Carving.Color(0xcdaf7e,Carving.Timber);
            Vector3 Point(int k,int j)
            {
                float u=k/16f,h=j/8f;
                float z=span*u;
                float x=.036f*Sin(k*2.12f+j)*h;
                float y=-(height*h+(.35f+.13f*h)*Sin(PI*u));
                return left+(facing?V(z,y,x):V(x,y,z));
            }
            c.Tube(left+Vector3.up*.327f,left,.026f,Oak);
            c.Tube(Point(16,0)+Vector3.up*.327f,Point(16,0),.026f,Oak);
            for(int j=0;j<=8;j++)
            for(int k=0;k<=16;k++)
            {
                var p=Point(k,j);
                if((k+j)%2==0 && j<8)
                {
                    if(k<16)c.Tube(p,Point(k+1,j+1),.009f,line,4);
                    if(k>0)c.Tube(p,Point(k-1,j+1),.009f,line,4);
                }
                if(k<16 && (j==0 || j==8))c.Tube(p,Point(k+1,j),.021f,Oak,5);
                if(j==8 && k%2==0)
                {
                    c.Tube(p,p-Vector3.up*.127f,.077f,k%4==0?Flag:Red,8);
                    c.Tube(p-V(0,.077f,0),p-V(0,.118f,0),.079f,Ivory,8);
                }
            }
        }

        static void SplicerFloor(Carving c)
        {
            Cobbles(c,4.024f,10.871f,1.22f,8.726f,-4,13,71);
            // A mended blanket, the worn patch and a seven-stroke tally distinguish the cot.
            c.Block(V(5.699f,-3.986f,5.575f),1.055f,.012f,2.433f,Red);
            for(int sign=-1;sign<=1;sign+=2)
            {
                c.Block(V(5.699f+sign*.459f,-3.978f,5.575f),.033f,.007f,2.429f,Flag);
                c.Block(V(5.699f,-3.977f,5.575f+sign*1.122f),1.05f,.007f,.026f,Gilt);
                for(int k=0;k<16;k++)
                {
                    var p=V(5.219f+k*.063f,-3.982f,5.575f+sign*1.198f);
                    c.Tube(p,p+V(.012f,0,sign*(.122f+.032f*Sin(k))),.011f,Oak,4);
                }
            }
            c.Block(V(4.048f,-2.681f,5.943f),.108f,.748f,1.441f,Oak);
            for(int i=0;i<7;i++)
            {
                var p=V(4.105f,-2.847f,5.442f+.149f*i);
                c.Tube(p,p+V(0,.266f+.063f*i,.028f),.018f,i<2?Glass:Limestone,5);
            }
            c.Block(V(4.282f,-1.797f,5.956f),.583f,.076f,1.615f,Pine);
            for(int i=0;i<3;i++)
            {
                var p=V(4.295f,-1.753f,5.64f+.258f*i);
                c.Tube(p,p+V(0,.182f,0),.074f,i==0?Gilt:Iron,8);
                c.Ring(p+V(.071f,.128f,0),.054f,.014f,BrassEdge,true,8);
            }
        }
    }
}
