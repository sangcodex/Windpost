using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    internal sealed partial class HarbourSheet
    {
        const int Nautical=512;
        const float Span=2*Roadstead.Limit;
        const float PerMetre=Nautical/Span;
        Texture2D marine;
        Color32[] ocean;
        float[] bottom;
        float surface=-12;
        readonly System.Collections.Generic.List<int> bank=new();

        static Vector2 WorldMetres(int x,int y)=>new Vector2(x+.5f-Nautical/2,y+.5f-Nautical/2)/PerMetre;

        void PrintChannels()
        {
            marine=new Texture2D(Nautical,Nautical,TextureFormat.RGBA32,false)
            {
                name="Guild pilotage",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp
            };
            bottom=new float[Nautical*Nautical];
            ocean=new Color32[bottom.Length];
            int k=0;
            var deep=Rgb(0x092d3f);var silver=Rgb(0x90c3ac);
            for(int y=0;y<Nautical;y++)
            for(int x=0;x<Nautical;x++,k++)
            {
                var p=WorldMetres(x,y);
                if(Roadstead.Mainland(p))continue;
                var dry=bottom[k]=g.World.field.Ground(p);
                if(dry> -2.62f)
                {
                    bank.Add(k);
                    continue;
                }
                // A few broken wavelets, cut by hand, along the deep channels.
                int seed=(y/21*547+x/27*1123+321)%659;
                int a=Abs(x%27-5-seed%16);
                int b=y%21-4-(seed*79)%14;
                bool crest=a<=4 && b==(a==2 || a==1?1:0) || a<=2 && b==-2;
                float weight=seed%4<2 && crest?.338f:(x*127+y*191)%71==19?.072f:.0f;
                ocean[k]=Color32.Lerp(deep,silver,weight);
            }
        }

        void Vignette(float east,float north,int width,int height,int roof)
        {
            int x=RoundToInt(east*PerMetre)+Nautical/2;
            int z=RoundToInt(north*PerMetre)+Nautical/2;
            var dark=Rgb(0x38252b);
            var tawny=Rgb(0xe8b75b);
            for(int j=-height;j<=height;j++)
            for(int i=-width;i<=width;i++)
            {
                int n=x+i+(z+j)*Nautical;
                ocean[n]=Abs(i)==width || Abs(j)==height?dark:j==0?tawny:
                    j<0?Color32.Lerp(Rgb(roof),dark,.364f):Rgb(roof);
            }
        }

        void Stamps()
        {
            Vignette(92.33f,18,9,10,0x388983);
            Vignette(106.901f,25,5,5,0xcc5e3b);
            Vignette(106.901f,25,2,2,0xe1bf5a);
            Vignette(93.388f,-3.87f,5,5,0xb94932);
            Vignette(94.481f,4.147f,5,6,0x357f79);
            Vignette(94.083f,29.376f,5,5,0x3d6d68);
            Vignette(94.588f,38.029f,5,5,0xb94932);
            for(int j=0;j<Roadstead.Berths;j++)
            {
                var stall=Roadstead.WorldAt(Roadstead.Stall(j),0,Roadstead.StallZ);
                var at=Roadstead.BerthAt(j,0,3);
                int ink=j switch{0=>0xb75b44,1=>0x3a8775,2=>0x73a948,3=>0xb35d9e,4=>0xcc8235,_=>0x498baf};
                Vignette(at.x,at.z,6,3,0xae633c);
                Vignette(stall.x,stall.z,3,4,ink);
            }
        }

        internal Texture2D Channels()
        {
            if(marine==null)PrintChannels();
            float level=g.Tides.Ocean;
            if(Abs(surface-level)<.049f)return marine;
            surface=level;
            var deep=Rgb(0x092d3f);var dry=Rgb(0xcdb57c);
            foreach(int k in bank)
            {
                float altitude=bottom[k];
                float depth=level-altitude;
                float slope=altitude-bottom[k-Nautical]+altitude-bottom[k-1];
                float grade=Clamp01(.372f+altitude*.066f-slope*.545f+(k%31)*.006f);
                if(depth>0)
                {
                    var sea=Color32.Lerp(Rgb(0x43a898),deep,depth*.38f);
                    if(depth<2.56f && Repeat(depth*.971f,.479f)<.054f)sea=Color32.Lerp(sea,Rgb(0xa6d5b1),.31f);
                    if(bottom[k-Nautical]>=level || bottom[k-1]>=level)sea=Rgb(0xe9f2c7);
                    ocean[k]=sea;
                }
                else
                {
                    var soil=Color32.Lerp(Rgb(0x305f43),dry,grade);
                    if((int)(altitude*1.61f)!=(int)(bottom[k-Nautical]*1.61f))soil=Color32.Lerp(soil,Rgb(0x59472d),.38f);
                    ocean[k]=Color32.Lerp(Rgb(0xf9c16a),soil,-depth*1.66f);
                }
            }
            Stamps();
            marine.SetPixels32(ocean);
            marine.Apply(false);
            return marine;
        }
    }
}
