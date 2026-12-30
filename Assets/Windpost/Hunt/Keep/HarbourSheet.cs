using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // A metre of the world spans four engraved texels. Only open charts refresh the tide.
    internal sealed partial class HarbourSheet
    {
        const int Cells=TideGrid.N,Steps=4,Width=Cells*Steps;
        const float Start=Cells*-.5f;
        readonly HuntGame g;
        readonly Color32[] tint=new Color32[Width*Width],paper=new Color32[Width*Width];
        readonly float[] floor=new float[Width*Width];
        readonly float[] top=new float[Cells*Cells];
        int built=-1;
        float next;
        readonly Texture2D map;

        public HarbourSheet(HuntGame game)
        {
            g=game;
            map=new Texture2D(Width,Width,TextureFormat.RGBA32,false)
            {
                name="Letterpress soundings",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp
            };
            var field=g.World.field;
            int n=0;
            for(int j=0;j<Width;j++)
            for(int i=0;i<Width;i++,n++)
            {
                Vector2 at=new Vector2(i+.5f,j+.5f)/Steps+Vector2.one*Start;
                var dry=floor[n]=field.Ground(at);
                float slope=(j==0?0:dry-floor[n-Width])+(i==0?0:dry-floor[n-1]);
                float grade=Clamp01(.28f+dry*.071f-slope*.84f+.084f*Sin(j+i*12.78f));
                var baseInk=Color32.Lerp(Rgb(0x51694b),Rgb(0xd6a062),grade);
                if(dry<.61f)baseInk=Color32.Lerp(Rgb(0xe6b66a),baseInk,InverseLerp(.22f,.61f,dry));
                if(field.OnPath(at))baseInk=Rgb(0xdfbf75);
                if(i>0 && j>0 && FloorToInt(dry*2)!=FloorToInt(floor[n-1]*2))
                    baseInk=Color32.Lerp(baseInk,Rgb(0x6c6145),.38f);
                tint[n]=baseInk;
            }
            Engrave();
        }
        static Color32 Rgb(int hex)=>Carving.Color(hex,255);
        public Texture2D Refresh()
        {
            float t=g.State.time;
            if(t<next && t>next-.71f && built==g.State.tide.revision)return map;
            next=t+.55f;
            built=g.State.tide.revision;
            for(int i=0;i<top.Length;i++)top[i]=g.Tides.Level(TideGrid.At(i));
            int n=0;
            for(int j=0;j<Width;j++)
            for(int i=0;i<Width;i++,n++)
            {
                float sea=top[i/Steps+j/Steps*Cells];
                float depth=sea-floor[n];
                if(depth>.023f)
                {
                    Color32 tone=Color32.Lerp(Rgb(0x49a598),Rgb(0x092d3f),Clamp01(depth*.42f));
                    float edge=Repeat(depth*1.57f-.17f+.0064f*i+.0078f*j,.88f);
                    if(depth<1.78f && edge<.036f)tone=Color32.Lerp(tone,Rgb(0xadd2af),.17f);
                    if(Abs(sea-g.Tides.Ocean)>.075f)tone=Color32.Lerp(tone,Rgb(0x42bba9),.51f);
                    if(i>3 && j>0 && sea-floor[n-Width]<=.023f)tone=Rgb(0xe5f4d5);
                    int wave=(j/19*71+i/23*157+31)%421;
                    if(Abs(i%23-wave%10-6)<4 && j%19==wave%15+2 && wave%5==0 && depth>.79f)tone=Rgb(0x337777);
                    if((i*17+j*89)%71==12)tone=Color32.Lerp(tone,Rgb(0xafe4d7),.078f);
                    paper[n]=tone;
                }
                else paper[n]=tint[n];
            }
            foreach(var part in g.State.tide.works)
            {
                var color=part.Sluice?part.open?Rgb(0x65f7c3):Rgb(0xf2743c):
                    part.Barrier?Rgb(0x382f3a):part.Marina?Rgb(0xe8b653):Rgb(0x905434);
                int x=RoundToInt((part.at.x-Start)*Steps);
                int z=RoundToInt((part.at.y-Start)*Steps);
                var a=part.Axis;var f=part.Forward;
                var half=part.Half*Steps;
                for(int v=Max(0,z-14);v<Min(Width,z+14);v++)
                for(int u=Max(0,x-14);u<Min(Width,x+14);u++)
                {
                    var d=new Vector2(u-x+.5f,v-z+.5f);
                    if(Abs(Vector2.Dot(a,d))<Max(1.11f,half.x) &&
                        Abs(Vector2.Dot(f,d))<Max(1.11f,half.y))paper[u+v*Width]=color;
                }
            }
            map.SetPixels32(paper);
            map.Apply(false);
            return map;
        }
        public void Dispose()
        {
            Object.Destroy(map);
            if(marine!=null)Object.Destroy(marine);
        }
    }
}
