using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HarbourSheet
    {
        int X(float x)=>RoundToInt((x-Start)*Steps);
        void Dot(int x,int y,Color32 color)
        {
            if((uint)x<Width && (uint)y<Width)tint[x+y*Width]=color;
        }
        void Disc(int x,int y,int r,Color32 color)
        {
            for(int j=-r;j<=r;j++)
            for(int i=-r;i<=r;i++)
                if(i*i+j*j<=r*r)Dot(x+i,y+j,color);
        }
        void Woodcut(int x,int y,int dx,int dy,Color32 color,int gauge=0)
        {
            int count=Max(1,Max(Abs(dx),Abs(dy)));
            for(int i=0;i<=count;i++)
                Disc(x+RoundToInt((float)i*dx/count),y+RoundToInt((float)i*dy/count),gauge,color);
        }

        void Engrave()
        {
            var dark=Rgb(0x392925);
            var straw=Rgb(0xecbd68);
            var sandstone=Rgb(0xbd8342);
            var verdigris=Rgb(0x135858);
            var tile=Rgb(0x8e4931);
            var pin=Rgb(0xfce6a9);
            // Hollow the ward and pick out the two gallery roofs, four round towers and the stair flights.
            int left=X(-11),right=X(11),top=X(3),bottom=X(-15);
            for(int j=bottom;j<=top;j++)
            for(int i=left;i<=right;i++)
            {
                int x=Abs(i-X(0)),z=Abs(j-X(-6));
                int course=Min(Min(i-left,right-i),Min(j-bottom,top-j));
                bool gable=x>18 || j<bottom+19;
                Color32 c=course<2?dark:course<4?straw:course<5?tile:
                    gable?((i+j)%9==6?Rgb(0x216663):verdigris):Rgb(0xc39656);
                if(x>10 && x<19 && z<16)c=j%2==0?sandstone:tile;
                if(course>4 && (x==19 || j==bottom+19))c=dark;
                if(x<=5 && j>X(-3))c=Rgb(0xd2b273);
                Dot(i,j,c);
            }
            for(int n=0;n<4;n++)
            {
                int x=n%2==0?left+4:right-4,y=n<2?bottom+5:top-5;
                Disc(x,y,8,dark);Disc(x,y,7,straw);Disc(x,y,6,verdigris);
                Disc(x-1,y,3,Rgb(0x22786d));Disc(x-1,y+1,1,straw);
            }
            Disc(X(0),X(1),6,dark);Disc(X(0),X(1),5,tile);
            Disc(X(0),X(1),3,straw);Disc(X(0),X(1),1,dark);
            foreach(var lot in g.World.town.map.lots)
            {
                int x=X(lot.at.x),y=X(lot.at.y);
                if(lot.kind.House())
                {
                    for(int k=-5;k<=5;k++)Woodcut(x-5,y+k,11,0,k==-5 || k==5?dark:k==0?straw:k<0?tile:sandstone);
                    Woodcut(x-5,y-5,0,10,dark);Woodcut(x+6,y-5,0,10,dark);
                    if(lot.kind==Kind.Windmill)
                    {
                        Disc(x,y+2,5,verdigris);
                        Woodcut(x-7,y-4,14,12,pin);Woodcut(x+6,y-5,-12,14,pin);
                    }
                }
                else if(lot.kind.Tree())
                {
                    int n=lot.kind==Kind.Cherry?4:3;
                    Woodcut(x,y-2,0,4,dark);
                    Disc(x,y+3,n,verdigris);
                    Disc(x-1,y+4,n-1,lot.kind==Kind.Cherry?Rgb(0xc6775f):Rgb(0x46755a));
                    Dot(x-1,y+6,straw);
                }
                else if(lot.kind==Kind.Well)
                {
                    Disc(x,y,4,verdigris);Disc(x,y,3,pin);Disc(x,y,2,tile);
                }
                else if(lot.kind==Kind.Lamp)Disc(x,y,1,tile);
            }
            for(int n=0;n<2;n++)
            {
                int x=X(n==0?-7.6f:-5.3f),y=X(n==0?14.4f:9.8f);
                for(int j=0;j<9;j++)Woodcut(x+j-4,y-2,0,4,j%3==0?verdigris:pin);
                Woodcut(x-4,y-2,8,0,tile);
            }
        }
    }
}
