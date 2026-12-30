using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class Paper : IDisposable
    {
        static readonly string[] TitleWithContinue={"hunt","continue","new","load","gallery","settings"};
        static readonly string[] TitleFresh={"hunt","new","load","gallery","settings"};
        static readonly string[] TopButtons={"pause","mail","help","photo","save"};
        static readonly int[] CabinetChapters={0,9,10,18,22,31};
        static readonly string[] PauseActions={"resume","save","gallery","settings","help","home"};
        readonly BayGame game;
        readonly Font title, text;
        readonly Dictionary<string,string> strings=new Dictionary<string,string>();
        readonly Dictionary<int,GUIStyle> styles=new Dictionary<int,GUIStyle>();
        readonly Dictionary<string,Rect> hits=new Dictionary<string,Rect>();
        readonly Dictionary<string,Texture2D> icons=new Dictionary<string,Texture2D>();
        readonly Texture2D fade;
        readonly string[] titleGlyphs;
        readonly Color paper=C(0xfff2d6), dark=C(0x15373d), muted=C(0x536954), blue=C(0x224f55),
            gold=C(0xffc878), red=C(0xbb4b29), cream=C(0xf1dfb8), tea=C(0x79472f), glass=C(0x112e36,.91f);
        readonly string[] toolNames={"pan","house","road","river","raise","tree","yard","move","erase"};
        readonly string[] toolIcons={"","PostOffice","","","","Cherry","Bench","",""};
        readonly string[] hints={"hint_pan","hint_house","hint_road","hint_river","hint_raise","hint_tree","hint_bench","hint_move","hint_erase"};
        readonly string[] skyTitles={"morning","noon","dusk","night"};
        readonly string[] speeds={"frozen","normal","fast"};
        readonly string[] qualities={"low","mid","high"};
        readonly string[] options={"music","sound","quality","fog","focus","clock"};
        readonly Kind[] buildings={Kind.Cottage,Kind.Court,Kind.PostOffice,Kind.Windmill};
        readonly Kind[] plants={Kind.Cherry,Kind.Birch,Kind.Fir,Kind.Willow,Kind.Bush,Kind.Hydrangea,Kind.Meadow,Kind.Daisies,Kind.Lupine,Kind.RockA,Kind.MossStone};
        readonly Kind[] yard={Kind.Bench,Kind.Postbox,Kind.Lamp,Kind.Well,Kind.Pot,Kind.Fence,Kind.Dock,Kind.Waterwheel};
        public Vector2 Pointer;
        float scale=1,w,h,cx,cy;
        Vector2 cursor;
        static Color C(int rgb,float a=1)=>new Color((rgb>>16)/255f,((rgb>>8)&255)/255f,(rgb&255)/255f,a);
        static Rect R(float x,float y,float width,float height)=>new Rect(x-width*.5f,y-height*.5f,width,height);

        public Paper(BayGame owner)
        {
            game=owner;
            title=Resources.Load<Font>("Fonts/ink");
            text=Resources.Load<Font>("Fonts/sans");
            foreach(var line in Resources.Load<TextAsset>("zh").text.Split('\n'))
            {
                int split=line.IndexOf('=');
                if(split>0)strings[line.Substring(0,split)]=line.Substring(split+1).Trim();
            }
            fade=new Texture2D(512,1,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};
            for(int i=0;i<512;i++)fade.SetPixel(i,0,C(0x081e24,Pow(1-i/511f,1.44f)*.91f));
            fade.Apply();
            string titleText=Text("title");
            titleGlyphs=new string[titleText.Length];
            for(int i=0;i<titleText.Length;i++)titleGlyphs[i]=titleText[i].ToString();
        }
        public void Dispose()
        {
            if(!fade)return;
            if(Application.isPlaying)UnityEngine.Object.Destroy(fade);
            else UnityEngine.Object.DestroyImmediate(fade);
        }
        public void Reset()=>hits.Clear();
        public string Text(string key)=>strings.TryGetValue(key,out string str)?str:key;
        public string Format(string key,params object[] args)=>string.Format(Text(key),args);
        public string Hit(Vector2 p)
        {
            var gui=new Vector2(p.x,Screen.height-p.y)/scale;
            foreach(var button in hits)if(button.Value.Contains(gui))return button.Key;
            return "";
        }
        public Vector2 Center(string id)
        {
            var point=hits[id].center*scale;
            return new Vector2(point.x,Screen.height-point.y);
        }

        void RectFill(Rect r,Color color,float corners=0)
        {
            GUI.DrawTexture(r,Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color.linear,0,corners);
        }
        void Panel(Rect r,Color color,float corners=12)
        {
            RectFill(new Rect(r.x+1,r.y+4,r.width,r.height),C(0x081927,.25f),corners);
            RectFill(r,color,corners);
        }

        void Label(string key,float x,float y,int size,Color color,float width=700,bool display=false,TextAnchor align=TextAnchor.MiddleCenter)
        {
            int index=size+((int)align)*500+(display?5000:0);
            if(!styles.TryGetValue(index,out var style))
            {
                style=new GUIStyle(GUIStyle.none)
                {
                    font=display?title:text,fontSize=size,alignment=align,richText=false,wordWrap=false,clipping=TextClipping.Clip
                };
                styles.Add(index,style);
            }
            style.normal.textColor=color;
            Rect rect=R(x,y,width,size*1.73f);
            if(align==TextAnchor.MiddleLeft)rect.x=x;
            GUI.Label(rect,Text(key),style);
        }

        void Icon(string key,float x,float y,float span)
        {
            if(!icons.TryGetValue(key,out var tex))
            {
                tex=Resources.Load<Texture2D>("Icons/"+key);
                icons[key]=tex;
            }
            if(tex)GUI.DrawTexture(R(x,y,span,span),tex,ScaleMode.ScaleToFit,true);
        }

        void Stroke(Vector2 a,Vector2 b,Color color,float width=2.15f)
        {
            var m=GUI.matrix;
            GUI.matrix=m*Matrix4x4.TRS(a,Quaternion.Euler(0,0,Atan2(b.y-a.y,b.x-a.x)*Rad2Deg),Vector3.one);
            RectFill(new Rect(-width*.24f,-width*.5f,Vector2.Distance(a,b)+width*.48f,width),color,width*.48f);
            GUI.matrix=m;
        }

        void Glyph(string id,float x,float y,Color c,float zoom=1)
        {
            void Line(float ax,float ay,float bx,float by,float thickness=2.2f)
                =>Stroke(new Vector2(x+ax*zoom,y+ay*zoom),new Vector2(x+bx*zoom,y+by*zoom),c,thickness*zoom);
            void Edge(float xx,float yy,float width,float height)
            {
                Line(xx,yy,xx+width,yy);Line(xx+width,yy,xx+width,yy+height);
                Line(xx,yy+height,xx+width,yy+height);Line(xx,yy+height,xx,yy);
            }
            switch(id)
            {
                case "mail":
                    Edge(-12,-8,24,16);Line(-12,-8,0,2);Line(12,-8,0,2);
                    Line(-11,7,-4,0,1);Line(11,7,4,0,1);break;
                case "time":
                    RectFill(R(x,y,13*zoom,13*zoom),c,9);
                    for(int i=0;i<8;i++){float u=Cos(i*PI/4),v=Sin(i*PI/4);Line(u*9,v*9,u*12,v*12,2);}
                    break;
                case "pause":Line(-4,-8,-4,8,3.5f);Line(4,-8,4,8,3.5f);break;
                case "photo":
                    Edge(-12,-6,24,15);Edge(-4,-9,8,3);
                    for(int i=0;i<12;i++)Line(4*Cos(i*PI/6),1.5f+4*Sin(i*PI/6),4*Cos((i+1)*PI/6),1.5f+4*Sin((i+1)*PI/6),1.6f);
                    break;
                case "save":
                    Edge(-9,-10,18,20);Edge(-5,1,10,9);Edge(-4,-10,8,5);break;
                case "undo":case "redo":
                    float j=id=="redo"?-1:1;
                    Line(-11*j,-3,3*j,-3);Line(3*j,-3,9*j,0);Line(9*j,0,9*j,5);Line(9*j,5,4*j,9);Line(4*j,9,-1*j,9);
                    Line(-11*j,-3,-5*j,-9);Line(-11*j,-3,-5*j,3);break;
                case "pan":
                    Line(-12,0,12,0);Line(0,-12,0,12);
                    for(int i=-1;i<=1;i+=2)
                    {
                        Line(i*12,0,i*8,-4);Line(i*12,0,i*8,4);
                        Line(0,i*12,-4,i*8);Line(0,i*12,4,i*8);
                    }
                    break;
                case "road":
                    Line(-10,11,-1,4,2.6f);Line(-1,4,-6,-4);Line(-6,-4,-2,-11);
                    Line(3,11,9,4,2.6f);Line(9,4,2,-4);Line(2,-4,5,-11);
                    Line(-1,8,2,6,1.5f);Line(4,3,2,0,1.5f);Line(-2,-4,-1,-7,1.5f);break;
                case "river":
                    for(int a=-1;a<=1;a++)
                    for(int i=0;i<12;i++)Line(i*2-12,a*7+Sin(i*PI/6)*2.7f,i*2-10,a*7+Sin((i+1)*PI/6)*2.7f);
                    break;
                case "raise":
                    Line(-14,9,-4,-6);Line(-4,-6,5,9);Line(-14,9,14,9);
                    Line(0,0,6,-11);Line(6,-11,14,9);Line(-7,0,-1,0,1.4f);break;
                case "erase":
                    Line(-10,-7,10,-7);Edge(-4,-10,8,3);
                    Line(-7,-4,-6,10);Line(-6,10,6,10);Line(6,10,7,-4);
                    Line(-2,-2,-2,7,1.6f);Line(2,-2,2,7,1.6f);break;
                case "move":
                    Line(-8,4,6,-10);Line(6,-10,11,-5);Line(11,-5,-3,9);
                    Line(-8,4,-10,11);Line(-3,9,-10,11);Line(-7,3,-2,8);Line(3,-7,8,-2);break;
                default:Label("?",x,y,24,c,32);break;
            }
        }

        void Seal(float x,float y,float k)
        {
            for(int s=-1;s<=1;s+=2)
                for(int i=0;i<3;i++)
                {
                    Vector2 a=new Vector2(x+s*16*k,y+(i*6-6)*k);
                    Vector2 b=new Vector2(x+s*(41-6*i)*k,y+(i*7-15)*k);
                    Stroke(a,b,gold,(4.7f-i*.4f)*k);
                }
            RectFill(R(x,y,36*k,25*k),paper,3*k);
            Glyph("mail",x,y,tea,1.22f*k);
            RectFill(R(x,y+2*k,8*k,8*k),red,6*k);
        }

        bool Tappable(string id,Rect r)
        {
            hits[id]=r;
            return r.Contains(cursor);
        }
        void Button(string id,string caption,float x,float y,float width,float height=48,bool active=false,bool quiet=false,int px=19)
        {
            Rect r=R(x,y,width,height);
            bool over=Tappable(id,r);
            var bg=quiet?(over?blue:glass):(active?(over?red:dark):(over?gold:cream));
            var fg=quiet || active?paper:dark;
            Panel(r,bg,Min(14,height*.31f));
            Label(caption,x,y,px,fg,width-8);
        }

        public void Draw(bool ready,string toast,float flash)
        {
            scale=Min(Screen.width/1440f,Screen.height/881f);
            if(scale<=.001f)return;
            w=Screen.width/scale;h=Screen.height/scale;cx=w*.5f;cy=h*.5f;
            cursor=new Vector2(Pointer.x,Screen.height-Pointer.y)/scale;
            GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));
            GUI.depth=-20;
            hits.Clear();
            if(!ready)
            {
                RectFill(new Rect(0,0,w,h),dark);
                Seal(cx,cy-34,1.58f);
                Label("intro",cx,cy+38,25,paper,340,true);
                return;
            }
            if(game.Hidden || game.SceneOnly)return;
            switch(game.page)
            {
                case Page.Title:Title();break;
                case Page.Play:Play();break;
                case Page.Gallery:Cabinet();break;
                default:Menu();break;
            }
            if(game.PenDown)
            {
                RectFill(R(cursor.x,cursor.y,21,21),dark,11);
                RectFill(R(cursor.x,cursor.y,17,17),gold,9);
                RectFill(R(cursor.x,cursor.y,10,10),paper,5);
            }
            if(toast.Length>0)
            {
                float width=Clamp(38+toast.Length*20,190,w-40);
                Panel(R(cx,116,width,44),glass,22);
                Label(toast,cx,116,19,paper,width-16);
            }
            if(flash>0)RectFill(new Rect(0,0,w,h),C(0x151c20,flash*2.4f));
        }

        void Title()
        {
            GUI.DrawTexture(new Rect(0,0,w*.625f,h),fade);
            float x=w*.211f;
            float y=cy-113;
            Seal(x,y-159,1.45f);
            Label("W  I  N  D  P  O  S  T",x,y-103,19,gold);
            for(int i=0;i<titleGlyphs.Length;i++)
            {
                float dx=x+(i-1.5f)*84;
                Label(titleGlyphs[i],dx+2,y-25,83,C(0x261a14,.65f),99,true);
                Label(titleGlyphs[i],dx,y-29,83,paper,99,true);
            }
            Label("strap",x,y+53,21,paper);
            var keys=game.Recent>0?TitleWithContinue:TitleFresh;
            for(int i=0;i<keys.Length;i++)
            {
                string key=keys[i];
                float yy=y+126+i*54;
                var r=R(x,yy,i==0?298:218,i==0?56:46);
                bool over=Tappable(key,r);
                Panel(r,i==0?(over?gold:paper):(over?blue:glass),17);
                if(i==0)
                {
                    Label(key,x-8,yy,25,dark,r.width-40);
                    Label(">",x+123,yy-2,26,red,28);
                }
                else Label(key,x,yy,20,paper,195);
            }
            if(Application.platform!=RuntimePlatform.WebGLPlayer)
            {
                var exit=R(x,h-54,122,36);
                Label("quit",x,h-54,16,Tappable("quit",exit)?gold:paper,121);
            }
            Label("W I N D P O S T     /     2 . 0",w-163,h-27,13,paper,310);
        }

        void Play()
        {
            if(game.view.Photo){Hint("photo_hint",h-48);return;}
            var town=game.State;
            var timeRect=R(146,52,241,53);
            Panel(timeRect,Tappable("time",timeRect)?blue:glass,22);
            Glyph("time",56,52,gold);
            string time=$"{(int)town.hour:00}:{FloorToInt((town.hour%1)*60):00}";
            Label(Format("day",town.day)+"  "+Text("season"+town.season)+"   "+time,163,52,21,paper,186);
            if(game.hero.Walking)
            {
                Hint(Application.platform==RuntimePlatform.WebGLPlayer?"web_hint":"walk_hint",h-39);
                Panel(R(w-209,52,367,50),glass,18);
                Label("M  "+Text("mail")+"    P  "+Text("photo")+"    Esc  "+Text("pause"),w-209,52,17,paper,351);
                Button("switch","Tab    "+Text("return"),w-135,h-58,212,52,true);
                if(game.Prompt.Length>0)
                {
                    Panel(R(cx,h-119,229,51),paper,22);
                    Label("E    ·    "+Text(game.Prompt),cx,h-119,20,dark,212);
                }
                return;
            }
            int count=0;
            foreach(string key in TopButtons)
            {
                float x=w-54-count*60;
                Rect r=R(x,52,49,50);
                bool over=Tappable(key,r);
                Panel(r,over?blue:glass,18);
                Glyph(key,x,52,paper);
                if(key=="mail" && game.post.Unread>0)RectFill(R(x+16,35,12,12),gold,7);
                if(over){Panel(R(x,104,92,32),glass);Label(key,x,103,16,paper,86);}
                count++;
            }
            var brush=game.brush;
            if(brush.drawing)
            {
                if(brush.readout.Length>0)
                {
                    float xx=Clamp(cursor.x+89,90,w-90), yy=Clamp(cursor.y-43,34,h-34);
                    Panel(R(xx,yy,163,39),glass,17);
                    Label(brush.readout,xx,yy,17,paper,148);
                }
                Hint(hints[(int)brush.tool],h-42);
                return;
            }
            float start=cx-4*83;
            Panel(R(cx,h-75,761,100),paper,24);
            for(int i=0;i<9;i++)
            {
                float x=start+i*83;
                bool selected=i==(int)brush.tool;
                Rect r=R(x,h-75,76,83);
                bool over=Tappable("tool/"+i,r);
                if(selected || over) RectFill(r,selected?blue:cream,17);
                if(toolIcons[i]!="") Icon(toolIcons[i],x,h-90,51);
                else Glyph(toolNames[i],x,h-87,selected?gold:dark,1.25f);
                Label(toolNames[i],x,h-51,18,selected?paper:dark,74);
            }
            for(int i=0;i<2;i++)
            {
                float x=start-158+60*i;
                var key=i==0?"undo":"redo";
                var r=R(x,h-75,50,50);
                Panel(r,Tappable(key,r)?blue:glass,17);
                Glyph(key,x,h-75,(i==0?game.world.edits.CanUndo:game.world.edits.CanRedo)?paper:muted);
            }
            Button("switch","switch",cx+480,h-75,165,60,true,false,22);
            int rows=0;
            Kind[] kinds=brush.tool==Tool.House?buildings:brush.tool==Tool.Yard?yard:brush.tool==Tool.Garden?plants:null;
            if(kinds!=null)
            {
                rows=1;
                float stride=kinds.Length<=5?132:kinds.Length>8?91:104;
                for(int i=0;i<kinds.Length;i++)
                {
                    float x=cx+(i-(kinds.Length-1)*.5f)*stride;
                    var k=kinds[i];
                    var r=R(x,h-180,stride-7,86);
                    bool over=Tappable("item/"+(int)k,r);
                    Panel(r,brush.item==k?gold:over?paper:glass,18);
                    Icon(k.ToString(),x,h-194,54);
                    Label(k.ToString(),x,h-155,17,brush.item==k || over?dark:paper,r.width-3);
                }
            }
            else if(brush.IsPaint)
            {
                rows=2;
                for(int i=0;i<2;i++)
                {
                    Ink ink=brush.tool==Tool.Water?(i==0?Ink.Stream:Ink.Pond):(i==0?Ink.Raise:Ink.Lower);
                    string id=brush.tool==Tool.Road?"road/"+i:"ink/"+(int)ink;
                    string caption=brush.tool==Tool.Road?"path"+i:brush.tool==Tool.Water?(i==0?"river":"pond"):(i==0?"raise":"lower");
                    bool sel=brush.tool==Tool.Road?brush.style==i:brush.ink==ink;
                    Button(id,caption,cx-171+i*122,h-169,114,46,!sel);
                }
                Button("narrower","-",cx+64,h-169,39,41,false,true);
                Panel(R(cx+138,h-169,97,41),glass);
                Label($"{brush.width:F1} m",cx+138,h-169,18,paper,91);
                Button("wider","+",cx+213,h-169,39,41,false,true);
            }
            Hint(hints[(int)brush.tool],h-(rows==0?164:rows==1?253:222));
            if(brush.visible && !brush.drawing && brush.readout!="")
            {
                float x=Clamp(cursor.x+78,90,w-92),y=Clamp(cursor.y-36,32,h-29);
                Panel(R(x,y,154,32),glass);
                Label(brush.readout,x,y,16,paper,149);
            }
        }

        void Hint(string key,float y)
        {
            string hint=Text(key);
            float width=Clamp(hint.Length*14+56,265,w-300);
            RectFill(R(cx,y,width,35),C(0x11282f,.82f),17);
            Label(hint,cx,y,16,paper,width-12);
        }

        void Cabinet()
        {
            var g=game.gallery;
            float left=188;
            Panel(R(left,cy,285,397),paper,22);
            Label("C O L L E C T I O N",left,cy-154,14,red,258);
            Label($"{g.Index+1:00}   /   {g.Count:00}",left,cy-115,17,muted,256);
            Label(g.Label,left,cy-52,36,dark,259,true);
            Label(Format("model_stats",g.Triangles),left,cy-3,16,tea,254);
            Button("clay",g.Clay?"model_color":"model_clay",left,cy+55,203,45,true);
            Button("before","model_prev",left-54,cy+122,98,46);
            Button("after","model_next",left+54,cy+122,98,46);
            for(int i=0;i<CabinetChapters.Length;i++)
            {
                int start=CabinetChapters[i];
                float x=cx+(i-2.5f)*77;
                var tab=R(x,h-116,66,61);
                bool active=i==2?g.Index>=10 && g.Index<13:
                    (i==1?g.Index>=9 && g.Index<18 && (g.Index<10 || g.Index>=13):
                    (g.Index>=start && (i+1==CabinetChapters.Length || g.Index<CabinetChapters[i+1])));
                Panel(tab,Tappable("model/"+start,tab)?paper:active?gold:glass,13);
                Icon(g.NameAt(start),x,h-116,55);
            }
            Button("back","back",w-99,58,127,47,false,true);
            Hint("model_tip",h-43);
        }

        void Menu()
        {
            RectFill(new Rect(0,0,w,h),C(0x0a222a,.54f));
            int width=game.page==Page.Help?886:662;
            Panel(R(cx,cy,width,600),paper,27);
            RectFill(R(cx,cy-160,width-79,1.4f),C(0xd3b993));
            for(int i=0;i<11;i++)
                RectFill(R(cx-width*.5f+62+i*13,cy-264,7,3),i%2==0?red:blue,1);
            Label("W I N D P O S T",cx+width*.5f-123,cy-264,13,red,188);
            Label(game.page.ToString().ToLowerInvariant(),cx,cy-207,38,dark,width-78,true);
            Button("back","back",cx,cy+241,152,46,true);
            switch(game.page)
            {
                case Page.Pause:
                    for(int i=0;i<PauseActions.Length;i++)
                        Button(PauseActions[i],PauseActions[i],cx,cy-116+i*55,324,45,i==0);
                    break;
                case Page.New:case Page.Load:
                    for(int i=0;i<4;i++)
                    {
                        float y=cy-104+i*81;
                        var slot=game.Slots[i];
                        var r=R(cx,y,562,69);
                        bool over=Tappable("slot/"+(i+1),r);
                        bool confirm=game.Confirm==i+1;
                        RectFill(r,confirm?red:over?gold:cream,15);
                        if(slot==null)Glyph("mail",cx-239,y,tea,1.25f);
                        else Icon(slot.starter?"PostOffice":"Cherry",cx-239,y,56);
                        Label(Format("slot",i+1),cx-187,y,20,confirm?paper:dark,174,false,TextAnchor.MiddleLeft);
                        string code=slot==null?Text("empty"):Text("bay"+slot.layout)+"   ·   "+Format("day",slot.day)+"  "+Text("season"+slot.season);
                        Label(code,cx+115,y,18,confirm?paper:blue,288);
                    }
                    break;
                case Page.Choose:
                    for(int i=0;i<3;i++)
                    {
                        float x=cx+(i-1)*184;
                        var r=R(x,cy-54,173,157);
                        bool over=Tappable("layout/"+i,r);
                        RectFill(r,game.Layout==i?gold:over?C(0xf6ca88):cream,16);
                        Icon(i==0?"Beacon":i==1?"Cherry":"Fir",x,cy-72,106);
                        Label("bay"+i,x,cy-4,20,dark,165);
                    }
                    Button("preset","<    "+Text(game.VillageStart?"demo":"blank")+"    >",cx,cy+76,326,47);
                    Button("create","create",cx,cy+162,280,60,true,false,24);
                    break;
                case Page.Time:
                    for(int i=0;i<4;i++)
                    {
                        float x=cx+(i-1.5f)*128;
                        Button("hour/"+i,skyTitles[i],x,cy-87,116,58);
                        Button("season/"+i,"season"+i,x,cy,116,56,i==game.State.season,false,24);
                    }
                    Button("weather",Text("sky")+"   ·   "+Text("sky"+game.State.weather),cx-130,cy+110,220,52);
                    Button("clock/1",Text("clock")+"   ·   "+Text(speeds[game.prefs.pace]),cx+121,cy+110,249,52);
                    break;
                case Page.Settings:
                    var prefs=game.prefs;
                    for(int i=0;i<options.Length;i++)
                    {
                        string value=i==0?RoundToInt(100*prefs.music)+"%":i==1?RoundToInt(100*prefs.sounds)+"%":
                            i==2?qualities[prefs.quality]:i==3?(prefs.fog?"enabled":"disabled"):
                            i==4?(prefs.focus?"enabled":"disabled"):speeds[prefs.pace];
                        float y=cy-114+i*54;
                        Label(options[i],cx-166,y,20,dark,189);
                        Label(value,cx+89,y,20,tea,169);
                        Button(options[i]+"/-1","-",cx-37,y,43,39);
                        Button(options[i]+"/1","+",cx+214,y,43,39);
                    }
                    break;
                case Page.Help:
                    for(int i=1;i<=6;i++)
                    {
                        Label("page"+i,cx-367,cy-171+i*54,20,red,85);
                        Label("guide"+i,cx-311,cy-171+i*54,17,dark,717,false,TextAnchor.MiddleLeft);
                    }
                    break;
                case Page.Mail:
                    if(game.State.mail.Count==0)
                    {
                        Seal(cx,cy-57,1.81f);
                        Label("mail_empty",cx,cy+29,29,dark,519,true);
                        Label(game.post.Blocked?"mail_blocked":"mail_tip",cx,cy+86,18,tea,590);
                        break;
                    }
                    Letter letter=game.State.mail[game.Entry];
                    var plaque=R(cx+210,cy-72,119,128);
                    RectFill(plaque,cream,7);
                    for(int j=0;j<9;j++)
                    {
                        RectFill(R(plaque.x,plaque.y+9+j*14,8,8),paper,4);
                        RectFill(R(plaque.xMax,plaque.y+9+j*14,8,8),paper,4);
                    }
                    Icon(letter.kind.ToString(),plaque.center.x,plaque.center.y,98);
                    Label(Format("letter_head",Text(letter.kind.ToString()),Text("season"+letter.season)),cx-276,cy-97,27,red,391,true,TextAnchor.MiddleLeft);
                    Label(Format("letter_meta",letter.day,RoundToInt(letter.distance),letter.trees),cx-276,cy-53,16,tea,408,false,TextAnchor.MiddleLeft);
                    Label(letter.crossed?"note0":"note1",cx-276,cy+12,22,dark,553,true,TextAnchor.MiddleLeft);
                    Label("note"+(letter.season+2),cx-276,cy+55,22,dark,553,true,TextAnchor.MiddleLeft);
                    Label(Text("sign")+$"    {game.Entry+1:00} / {game.State.mail.Count:00}",cx+162,cy+109,17,tea,210);
                    Button("previous","previous",cx-183,cy+170,125);
                    Button("read",letter.read?"collected":"read",cx,cy+170,179,48,true);
                    Button("next","next",cx+183,cy+170,125);
                    break;
            }
        }
    }
}
