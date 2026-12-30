using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        Texture2D joinery;
        const float Belt=1120,CardWidth=Belt/8;
        const int FirstTab=8,FirstSwitch=16;
        int over=-1;
        readonly string[] moduleNames=new string[Wharf.KitSize];
        readonly string[] costs=new string[Wharf.KitSize];
        readonly int[] prices=new int[Wharf.KitSize];
        readonly string[] benchKeys=new string[9];
        readonly string[] shelves=new string[Wharf.Pages];
        readonly string[] benchNumbers={"1","2","3","4","5","6","7","8"};
        static readonly Color Canvas=new Color32(245,232,193,250);
        static readonly Color Muted=new Color32(178,212,200,255);

        internal void Advise(string key)=>Toast(T(key));

        // One definition for both input and paint, including non-16:9 windows.
        internal static Rect BenchRect(int i,float wide,float tall)
        {
            float x=(wide-Belt)*.5f;
            if(i<FirstTab)return new Rect(x+i*CardWidth+3,tall-141,CardWidth-6,97);
            if(i<FirstSwitch)return new Rect(x+(i-FirstTab)*(Belt/Wharf.Pages)+3,tall-181,Belt/Wharf.Pages-6,34);
            return new Rect(28,tall*.5f-151+(i-FirstSwitch)*39,134,34);
        }

        internal bool BenchPointer(Vector2 pixel,bool click)
        {
            if(CleanFrame || HidePrompts){over=-1;return false;}
            float s=Min(Screen.width/1440f,Screen.height/860f)*TideScale;
            if(s<=0)return true;
            float w=Screen.width/s,h=Screen.height/s;
            var pointer=new Vector2(pixel.x/s,h-pixel.y/s);
            over=-1;
            if(Tides.Album && TurnLeaf(w,h,pointer,click))return true;
            for(int i=0;i<FirstSwitch+9;i++)
            {
                if(i>=FirstTab+Wharf.Pages && i<FirstSwitch)continue;
                if(Tides.Instructions && i!=FirstSwitch)continue;
                if(!BenchRect(i,w,h).Contains(pointer))continue;
                over=i;
                if(click)
                {
                    Sound("click",.97f);
                    if(i<FirstTab)Tides.Pick(Tides.PageIndex*8+i);
                    else if(i<FirstSwitch)Tides.Pick((i-FirstTab)*8);
                    else Tides.Toggle(i-FirstSwitch);
                }
                return true;
            }
            return Tides.Instructions || pointer.y>h-187 && Abs(pointer.x-w*.5f)<Belt*.5f+8 ||
                pointer.x<168 && pointer.y>h*.5f-156 && pointer.y<h*.5f+202;
        }

        void BindBench()
        {
            joinery=Resources.Load<Texture2D>("Hunt/Joinery");
            for(int i=0;i<Wharf.KitSize;i++)
            {
                moduleNames[i]=T("works.tool"+i);
                prices[i]=new Wharf{type=(Works)i}.Cost;
                costs[i]=T("craft.cost",prices[i]);
            }
            for(int i=0;i<Wharf.Pages;i++)shelves[i]=T("craft.shelf"+i);
            for(int i=0;i<benchKeys.Length;i++)benchKeys[i]=T("craft.key"+i);
        }

        void BuildPalette()
        {
            if(!joinery)BindBench();
            var guide=Tides.Guide;
            float mid=width*.5f;
            if(Me.boat)
            {
                var lockGate=Tides.LivePreview?Tides.Selected:null;
                bool selectedGate=lockGate!=null && (lockGate.Sluice || lockGate.type==Works.Drawbridge);
                string readout=selectedGate?T("ship.opening",moduleNames[(int)lockGate.type],
                    RoundToInt(lockGate.aperture*100),RoundToInt(lockGate.Goal*100)):T("ship.seek");
                Bar(mid-350,height-112,700,84,Midnight,4);
                Bar(mid-338,height-112,676,1,BrassLine);
                Impression(soundings,new Rect(mid-345,height-109,202,79),Etching);
                Text(readout,mid-350,height-107,700,38,21,selectedGate?Gold:Paper,true);
                Text(T("ship.lock"),mid-350,height-69,700,34,16,Green,true);
                return;
            }
            int active=(int)guide.type;
            float edge=mid-Belt*.5f;
            Bar(edge-5,height-188,Belt+10,182,Midnight,4);
            Bar(edge+3,height-187,Belt-6,1,BrassLine);
            Bar(edge+3,height-146,Belt-6,1,CoolLine);
            Bar(23,height*.5f-156,144,357,Midnight,4);
            Bar(23,height*.5f-151,1,347,BrassLine);
            Impression(soundings,new Rect(24,height*.5f+109,142,90),Etching);
            void ButtonFace(int i,string label,bool chosen)
            {
                var r=BenchRect(i,width,height);
                bool hot=i==over,tab=i<FirstSwitch;
                if(hot || chosen)Bar(r.x,r.y,r.width,r.height,hot?Paper:Teal,2);
                if(tab)
                {
                    if(chosen)
                    {
                        Bar(r.x,r.yMax-2,r.width,2,Gold);
                        Impression(star,new Rect(r.x+7,r.y+6,22,22),hot?Teal:Gold);
                    }
                    else if(i!=FirstTab)Bar(r.x-3,r.y+9,1,r.height-18,CoolLine);
                }
                else
                {
                    if(chosen)Bar(r.x,r.y+3,3,r.height-6,Green);
                    if(i!=FirstSwitch)Bar(r.x+9,r.y-3,r.width-18,1,CoolLine);
                }
                Text(label,r.x,r.y,r.width,r.height,tab?17:16,hot?Teal:chosen?Gold:Paper,true);
            }
            for(int i=0;i<Wharf.Pages;i++)ButtonFace(FirstTab+i,shelves[i],Tides.PageIndex==i);
            ButtonFace(FirstSwitch+8,benchKeys[8],Tides.Album);
            for(int i=0;i<8;i++)
            {
                bool on=i==0?Tides.Instructions:i==1?Tides.Grid:i==2?Tides.LowOnly:i==6 && Tides.Printing;
                string key=i==1 && !on?T("craft.free"):benchKeys[i];
                if(!guide.CanRise && (i==3 || i==4))key=T(i==3?"craft.minus":"craft.plus");
                ButtonFace(FirstSwitch+i,key,on);
                var r=BenchRect(i,width,height);
                int index=Tides.PageIndex*8+i;
                bool selected=index==active && !Tides.Printing && !Tides.Selecting;
                bool hot=over==i;
                bool costly=!State.freeCraft && prices[index]>State.wood;
                Bar(r.x,r.y,r.width,r.height,selected?Gold:hot?Green:Teal,3);
                Bar(r.x+2,r.y+2,r.width-4,r.height-4,selected?Canvas:Teal,2);
                if(selected || hot)Impression(soundings,new Rect(r.x+2,r.y+2,r.width-4,r.height-4),
                    selected?new Color(.17f,.28f,.29f,.14f):Etching);
                GUI.DrawTextureWithTexCoords(new Rect(r.center.x-50,r.y+4,100,64),joinery,
                    new Rect(i*.125f+.0009f,1-(Tides.PageIndex+1f)/Wharf.Pages+.0013f,
                        .125f-.0018f,1f/Wharf.Pages-.0026f),true);
                Bar(r.x+5,r.y+5,20,20,Midnight,2);
                Text(benchNumbers[i],r.x+5,r.y+4,20,21,14,selected?Gold:Paper,true);
                Bar(r.x+8,r.y+68,r.width-16,1,selected?BrassLine:CoolLine);
                Text(moduleNames[index],r.x+8,r.y+68,r.width-48,26,16,selected?Teal:Paper);
                if(costly)Bar(r.xMax-44,r.y+71,38,20,Brick,2);
                Text(State.freeCraft?T("craft.grant"):costs[index],r.xMax-44,r.y+68,38,26,14,costly?Paper:selected?Teal:Gold,true);
            }
            Text(T("craft.shortcuts"),mid-Belt*.5f,height-41,Belt,35,16,Paper,true);
            if(Tides.Instructions){BenchGuide();return;}
            int item=over>=0 && over<FirstTab?8*Tides.PageIndex+over:-1;
            string hint=item>=0?T("craft.item"+item):Tides.Instruction;
            string info=item>=0?T("craft.hover",moduleNames[item],State.freeCraft?0:prices[item]):
                Tides.Printing?T("craft.group",State.tide.pattern.Count,State.freeCraft?0:Tides.PlanCost,guide.yaw):
                Tides.Selecting?T("craft.blueprint",Tides.InArea):
                T("craft.part",moduleNames[active],Tides.Moving || State.freeCraft?0:guide.Cost,guide.yaw,
                    guide.CanRise?T("craft.story",guide.tier+1):T("craft.lift",guide.lift));
            float y=online?73:25;
            float cx=mid-40;
            float span=Min(568,Max(360,Max(MeasureText(info,18),MeasureText(hint,17))+62));
            bool reason=item<0 && Tides.Blocked && Tides.LivePreview && !Tides.Selecting;
            Bar(cx-span*.5f,y,span,74,Midnight,3);
            Bar(cx-span*.5f+8,y,span-16,2,reason?Saltspray:BrassLine);
            Text(info,cx-span*.5f,y+4,span,32,18,Paper,true);
            Text(hint,cx-span*.5f+8,y+34,span-16,34,17,reason?Saltspray:Green,true);
            if(!Tides.Printing && !Tides.Selecting)
            {
                var dye=WharfArt.DyeTint(guide.dye);
                Bar(cx-span*.5f+8,y+12,14,14,Paper,7);
                Bar(cx-span*.5f+9,y+13,12,12,dye,6);
            }
            if(Tides.Album)ShowLeaves();
            else if(Tides.LivePreview && !Tides.Selecting && !Tides.Printing)
            {
                Bar(width-367,110,339,35,Dark,7);
                Text(T("craft.survey",guide.at.x,guide.at.y,WharfArt.Top(World.field,guide)),
                    width-367,110,339,35,16,Muted,true);
                var target=Tides.Selected;
                if(target!=null)
                {
                    Bar(width-367,148,339,56,Dark,7);
                    string usage=target.Sluice?T("locks.operate",RoundToInt(target.aperture*100)):
                        target.Hinged?T("craft.operate",RoundToInt(target.aperture*100)):
                        target.Serviceable?T("craft.care"):T("craft.edit");
                    Text(T("craft.aim",moduleNames[(int)target.type],RoundToInt(target.Efficiency*100)),
                        width-367,149,339,26,16,Gold,true);
                    Text(usage,width-367,174,339,26,15,Paper,true);
                    if(target.Serviceable)
                    {
                        Bar(width-367,208,339,31,Dark,7);
                        Text(T("dockfix.return"),width-367,208,339,31,15,Gold,true);
                    }
                }
            }
        }

        void BenchGuide()
        {
            float x=width*.5f-526,y=height*.5f-288;
            Bar(x-26,y-16,1104,565,NightInk,4);
            Bar(x-18,y-15,1088,1,BrassLine);
            Impression(soundings,new Rect(x+602,y-11,425,199),Etching);
            Sigil(x+22,y+26,45,Gold);
            Text(T("craft.title"),x+57,y,950,56,33,Gold,false,true);
            Text(T("craft.dismiss"),x+738,y,307,56,18,Muted,true);
            for(int col=0;col<2;col++)
            {
                float left=x+col*537;
                for(int row=0;row<11;row++)
                {
                    int i=col*11+row;
                    float top=y+66+row*42;
                    if(row%2==0)Bar(left-6,top,512,40,Teal,4);
                    Text(T("craft.chord"+i),left+6,top,165,40,17,Gold);
                    Text(T("craft.detail"+i),left+168,top,336,40,17,Paper);
                }
            }
        }
    }
}
