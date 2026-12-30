using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        HarbourSheet chart;
        bool surveying,plotting;
        Vector2 anchor;
        int pen;
        float openedAt,chartHealth;
        internal bool CompassOpen=>surveying;
        internal bool Plotting=>plotting;
        const float ChartSize=672;
        internal bool SeaChart {get;private set;}
        float Metre=>ChartSize*chartZoom/ChartExtent;
        float ChartLeft=>drawingPlate?0:width*.5f-529;
        float ChartTop=>drawingPlate?0:height*.5f-319;
        Vector2 OnMap(Vector2 p)=>new Vector2(ChartLeft+ChartSize*.5f+(p.x-chartCentre.x)*Metre,
            ChartTop+ChartSize*.5f-(p.y-chartCentre.y)*Metre);
        internal Vector2 ChartPixel(Vector2 p)
        {
            var d=OnMap(p)*scale;
            return new Vector2(d.x,Screen.height-d.y);
        }
        Vector2 ChartPoint(Vector2 pixel)
        {
            var center=OnMap(Vector2.zero);
            var at=new Vector2(pixel.x-center.x,center.y-pixel.y)/Metre;
            return SeaChart?Survey.Where(at):Survey.Snap(at);
        }
        Vector2 ChartMouse()
        {
            var m=Mouse.current;
            if(m==null || scale<=0)return Vector2.zero;
            Vector2 raw=m.position.ReadValue();
            var cursor=new Vector2(raw.x,Screen.height-raw.y)/scale;
            return drawingPlate?cursor-new Vector2(width*.5f-529,height*.5f-319):cursor;
        }
        bool OnPaper(Vector2 p)=>new Rect(ChartLeft,ChartTop,ChartSize,ChartSize).Contains(p);
        bool ChartTools()
        {
            if(surveying && (Me.hp<chartHealth || Me.hp<=0 || Me.AtRest || !ready || paused))ChartFold();
            if(!paused && ready && inventory && packTab==5 && Press(Key.P))
            {
                StartChart(true);
                return true;
            }
            if(paused || inventory || Building || !ready)return false;
            if(Press(Key.P) && !Me.AtRest && Me.hp>0)
            {
                if(surveying){ChartFold();return true;}
                StartChart(false);return true;
            }
            if(!surveying)return false;
            if(Press(Key.L)){ChartToLog();return true;}
            ChartNavigation(Mouse.current?.scroll.ReadValue().y??0);
            for(int i=0;i<4;i++)if(Press((Key)((int)Key.Digit1+i)))SelectPen(i);
            if(Press(Key.Delete) || Press(Key.Backspace))ClearPin();
            return true;
        }
        void ChartFold()
        {
            surveying=plotting=chartHeld=false;
            eraser=default;
            guardClick=.149f;
            SetMouse();
            Sound("paper",1.17f);
        }
        void SelectPen(int which)
        {
            plotting=chartHeld=false;
            pen=which;
            if(pen==3 && SeaChart)FlipChart();
        }
        void FlipChart()
        {
            SeaChart=!SeaChart;
            plotting=chartHeld=false;
            linkedPage=-1;
            chartCentre=Vector2.zero;
            chartZoom=1;
            if(SeaChart && pen==3)pen=0;
            Sound("paper",SeaChart?.75f:1.066f);
        }
        bool ChartPermit()
        {
            if(State.stage<3){Toast(T("chart.letter"));return false;}
            if(pen==3 && !keep.AtChart(Me)){Toast(T("chart.desk"));return false;}
            return true;
        }
        ChartStroke eraser;
        void ClearPin()
        {
            if(!ChartPermit())return;
            var plan=State.keep.Plan(Local);
            plotting=chartHeld=false;
            if(!plan.Has(pen)){Toast(T("chart.none"));return;}
            eraser=new ChartStroke{set=true,id=pen,revision=plan.revision,erase=true};
        }
        HuntInput ChartCommand()
        {
            if(eraser.set)
            {
                var order=eraser;eraser=default;
                return new HuntInput{stroke=order};
            }
            var m=Mouse.current;
            if(m==null || State.time-openedAt<.09f)return default;
            if(m.rightButton.wasPressedThisFrame)
            {
                chartHeld=false;
                if(plotting)plotting=false;
                else ChartFold();
                return default;
            }
            var cursor=ChartMouse();
            if(!ChartTap(m,cursor) || !ChartPermit())return default;
            var p=ChartPoint(cursor);
            if(pen==3 && !plotting){anchor=p;plotting=true;Sound("click");return default;}
            if(plotting && !Survey.HasArea(anchor,p)){Toast(T("chart.small"));return default;}
            var stroke=new ChartStroke{set=true,id=pen,p=plotting?anchor:p,q=p,revision=State.keep.Plan(Local).revision};
            plotting=false;
            return new HuntInput{stroke=stroke};
        }

        static Color ChartInk(int seat)=>seat==0?new Color32(255,189,88,255):new Color32(89,227,223,255);
        static void Outline(float x,float y,float w,float h,float thickness,Color color)
        {
            Bar(x,y,w,thickness,color);
            Bar(x,y+h-thickness,w,thickness,color);
            Bar(x,y,thickness,h,color);
            Bar(x+w-thickness,y,thickness,h,color);
        }
        void Inscribe(Vector2 a,Vector2 b,Color edge,bool unfinished=false)
        {
            var p=OnMap(new Vector2(Min(a.x,b.x),Max(a.y,b.y)));
            float w=Abs(b.x-a.x)*Metre,h=Abs(b.y-a.y)*Metre;
            if(w<2 || h<2)return;
            Bar(p.x,p.y,w,h,new Color(edge.r,edge.g,edge.b,.141f));
            Outline(p.x-1,p.y-1,w+2,h+2,4,Teal);
            Outline(p.x,p.y,w,h,2,edge);
            if(w>88 && h>27)
            {
                string extent=(w/Metre)+" × "+(h/Metre)+" m";
                Bar(p.x+4,p.y+4,80,20,Teal,3);
                Text(extent,p.x+4,p.y+3,80,20,14,edge,true);
            }
            if(unfinished)
            {
                var q=OnMap(a);
                Bar(q.x-6,q.y-6,12,12,Paper,6);
            }
        }
        readonly Rect[] cartouches=new Rect[24];
        int cartoucheCount;
        static void Leader(Vector2 from,Vector2 to,Color dye,float weight)
        {
            var previous=GUI.matrix;
            var v=to-from;
            if(v.sqrMagnitude<.001f)return;
            GUI.matrix=previous*Matrix4x4.TRS(from,Quaternion.Euler(0,0,Atan2(v.y,v.x)*Rad2Deg),Vector3.one);
            Bar(0,-weight*.5f,v.magnitude,weight,dye);
            GUI.matrix=previous;
        }
        void InkPin(Vector2 p,string label,Color stamp,bool flag)
        {
            if(!InFrame(p) || cartoucheCount==cartouches.Length)return;
            var d=OnMap(p);
            var w=Clamp(MeasureText(label,15)+13,23,207);
            bool placed=false;
            float x=0,y=0;
            for(int n=0;n<28;n++)
            {
                int side=n%4;
                float stem=(flag?24:0)+(n/4)*28;
                x=Clamp(d.x-w*.5f+(side==2?stem:side==3?-stem:0),ChartLeft+3,ChartLeft+ChartSize-w-3);
                y=Clamp(d.y-12+(side==0?-stem:side==1?stem:0),ChartTop+2,ChartTop+ChartSize-27);
                var rect=new Rect(x-4,y-2,w+8,29);
                bool blocked=false;
                for(int k=0;k<cartoucheCount;k++)
                    if(cartouches[k].Overlaps(rect)){blocked=true;break;}
                if(blocked)continue;
                cartouches[cartoucheCount++]=rect;
                placed=true;
                break;
            }
            if(flag || placed && nudge())
            {
                if(placed)Leader(d,new Vector2(x+w*.5f,y+11),stamp,1.94f);
                Bar(d.x-5,d.y-5,11,11,Teal,6);
                Bar(d.x-3,d.y-3,7,7,stamp,4);
            }
            if(!placed)return;
            Bar(x-1,y+1,w+2,25,Teal,6);
            Bar(x,y,w,24,stamp,5);
            Text(label,x,y,w,24,15,Teal,true);
            bool nudge()=>Abs(y+12-d.y)>15 || Abs(x+w*.5f-d.x)>w*.5f+2;
        }
        void CompassRose(float x,float y)
        {
            var center=new Vector2(x,y);
            var ring=new Color(.088f,.218f,.251f,.73f);
            Bar(x-32,y-32,64,64,ring,32);
            for(int n=0;n<8;n++)
            {
                float a=(n-2)*PI/4;
                var d=new Vector2(Cos(a),Sin(a));
                Vector2 l=new Vector2(d.y,-d.x)*3;
                Vector2 tip=center+d*(n%2==0?37:20);
                var hue=n==0?Gold:n%2==0?Paper:Green;
                Leader(center+l,tip,hue,2);Leader(center-l,tip,hue,1.15f);
            }
            Bar(x-5,y-5,10,10,Gold,7);
            Text(T("chart.north"),x-18,y-64,36,24,18,Paper,true);
        }
        bool InFrame(Vector2 p)=>(SeaChart?Roadstead.InBounds(p):Roadstead.Mainland(p)) && OnPaper(OnMap(p));
        void ChartMap()
        {
            Bar(ChartLeft-5,ChartTop-5,ChartSize+10,ChartSize+10,Gold,4);
            GUI.BeginGroup(new Rect(ChartLeft,ChartTop,ChartSize,ChartSize));
            drawingPlate=true;
            try{ChartPlate();}
            finally{drawingPlate=false;GUI.EndGroup();}
        }

        void ChartPlate()
        {
            var left=ChartLeft;
            var top=ChartTop;
            var tide=State.tide;
            var zero=OnMap(Vector2.zero);
            Rect Plate(float span)=>new Rect(zero.x-span*.5f,zero.y-span*.5f,span,span);
            if(SeaChart)GUI.DrawTexture(Plate(ChartSize*chartZoom),chart.Channels());
            GUI.DrawTexture(Plate(TideGrid.N*Metre),chart.Refresh());
            var grid=new Color(.59f,.807f,.768f,.29f);
            int interval=SeaChart?24:8;
            for(int i=-interval*5;i<=interval*5;i+=interval)
            {
                Vector2 at=OnMap(new Vector2(i,i));
                Bar(left,at.y,ChartSize,1,grid);Bar(at.x,top,1,ChartSize,grid);
                Bar(at.x,top,1,7,Teal);Bar(left,at.y,7,1,Teal);
            }
            cartoucheCount=0;
            CompassRose(left+62,top+78);
            cartouches[cartoucheCount++]=new Rect(left+20,top+9,84,112);
            ChartBeacon();
            InkPin(new Vector2(0,-6),T("chart.keep"),Paper,false);
            InkPin(new Vector2(-1,15),T("chart.quay"),Paper,false);
            if(SeaChart)
            {
                InkRoute();
                InkPin(Roadstead.Centre.Flat()+Vector2.up*40,T("chart.island"),Paper,false);
                InkPin(Roadstead.WorldAt(7,0,-16.901f).Flat(),T("chart.light"),Gold,true);
                InkPin(Roadstead.WorldAt(0,0,11.4f).Flat(),T("chart.wharf"),Gold,true);
            }
            if(Tides.Docked)InkPin(tide.boat,T("chart.pilot"),Paper,true);
            if(tide.freight.Present)InkPin(tide.freight.at,T("chart.sailer"),Green,true);
            if(Tides.Sealed)InkPin(Tides.PoolMarker,Tides.WaterTitle(Tides.PoolMarker)??T("chart.pool"),Green,true);
            for(int n=0;n<2;n++)
            {
                var plan=State.keep.Plan(n);
                if(plan.Has(3))Inscribe(plan.corner,plan.opposite,ChartInk(n));
                for(int j=0;j<3;j++)
                    if(plan.Has(j))InkPin(plan.At(j),T("chart.pin."+j),ChartInk(n),true);
                var h=State.players[n];
                if(!h.active || !InFrame(ChartActor(n)))continue;
                var d=OnMap(ChartActor(n));
                if(State.players[1-n].active && (ChartActor(n)-ChartActor(1-n)).sqrMagnitude*Metre*Metre<225)
                    d.x+=n==0?-8:8;
                Bar(d.x-8,d.y-8,16,16,Teal,8);
                Bar(d.x-6,d.y-6,12,12,ChartInk(n),6);
                if(n==Local)Bar(d.x-2,d.y-2,4,4,Teal,2);
            }
            if(State.markOwner>=0 && State.marker.y<100 && InFrame(State.marker.Flat()))
            {
                var d=OnMap(State.marker.Flat());
                Outline(d.x-9,d.y-9,19,19,2,Paper);
            }
            var mouse=ChartMouse();
            if(OnPaper(mouse) && !(chartHeld && chartDragged))
            {
                var p=ChartPoint(mouse);var d=OnMap(p);
                if(plotting)Inscribe(anchor,p,ChartInk(Local),true);
                Bar(d.x-10,d.y-1,21,2,Paper);Bar(d.x-1,d.y-10,2,21,Paper);
                float depth=Max(0,Tides.Level(p)-World.field.Ground(p));
                string guide=T(depth>.02f?"chart.depth":"chart.coord",p.x,p.y,depth);
                float w=MeasureText(guide,16)+23;
                float x=Clamp(d.x+17,left+8,left+ChartSize-w-5);
                float y=Clamp(d.y+18,top+6,top+ChartSize-36);
                Bar(x,y,w,30,Dark,5);Text(guide,x,y,w,30,16,Paper,true);
            }
            int metres=SeaChart?chartZoom>2?12:32:chartZoom>2?4:10;
            float measure=Metre*metres;
            Bar(left+13,top+ChartSize-31,measure,22,Dark,4);
            Text(metres+" m",left+13,top+ChartSize-31,measure,20,15,Paper,true);
            Bar(left+13,top+ChartSize-11,measure,3,Paper);
        }
        string ChartClue()
        {
            if(!SeaChart)
            {
                if(linkedPage==1)return T("sea.rack");
                if(linkedPage==2)return T(Tides.Sealed?"sea.pool":"sea.east");
                return T("goal."+CurrentLead());
            }
            var b=State.registry;
            if(linkedPage!=4 && OldWay)return T("cays.guide."+State.reply.Stage);
            if(b.Cargo(Local)>0)return T("sea.load",Roads.Record(b.Cargo(Local)-1));
            if(linkedPage==4)return T("sea.reg");
            if(b.sealedAt==63)return T("chart.hidden");
            if(b.met || b.visited!=0 || Roadstead.Ahead(Me.pos.Flat()))return T("chart.book");
            return T(Me.boat?"chart.journey":"chart.east");
        }
        void ChartRoom()
        {
            float x=ChartLeft+704,y=ChartTop;
            var s=State;
            if(Event.current.type==EventType.Repaint)
            {
                Bar(0,0,width,height,new Color(.016f,.047f,.091f,.43f));
                Bar(ChartLeft-26,y-73,1108,ChartSize+97,Dark,13);
                Text(T(SeaChart?"chart.atlas":"chart.title"),ChartLeft-2,y-62,274,48,32,Paper,false,true);
                Bar(ChartLeft+1,y-9,ChartSize,1,Gold);
                ChartMap();
                Text(T("chart.water"),x,y,353,32,22,Gold);
                float rise=Tides.Ocean;
                float future=Tides.ForecastOcean(1);
                float still=TideGrid.Period*.5f-Repeat(s.tide.clock,TideGrid.Period*.5f);
                var forecast=Tides.IsStorm?T("chart.surge",rise,Tides.StormPeak):
                    T(future>rise?"chart.rising":"chart.falling",rise,CeilToInt(still));
                Text(forecast,x,y+37,349,35,18,Paper);
                Text(T(Tides.Sealed?"chart.held":"chart.empty",Tides.PoolArea,Tides.PoolLevel),x,y+72,349,31,17,Paper);
                Text(T("chart.market."+(int)s.tide.freight.phase,s.tide.freight.remaining),x,y+107,350,32,17,Green);
                Bar(x,y+157,350,1,Green);
                Text(T("chart.next"),x,y+169,172,32,20,Gold);
                Text(T("sig.stage",s.stage),x+188,y+169,158,32,17,Green,true);
                Text(ChartClue(),x,y+199,349,65,18,Paper);
                Text(T("chart.legend"),x,y+277,349,29,18,Gold);
                Text(T(keep.AtChart(Me)?"sea.desk":"sea.field"),x+124,y+277,219,29,15,Green,true);
                for(int n=0;n<2;n++)
                {
                    Bar(x+n*173,y+324,15,15,ChartInk(n),8);
                    Text(T(n==Local?"chart.self":"chart.other"),x+24+n*173,y+316,144,30,17,Paper);
                }
                Text(T(plotting?"chart.corner":pen==3?"chart.zone":"chart.point"),x,y+476,350,69,17,Paper);
            }
            if(Button(T(SeaChart?"chart.less":"chart.more"),x-15,y-57,195,39))FlipChart();
            if(Button(T("chart.close"),x+192,y-57,158,39))ChartFold();
            for(int i=0;i<4;i++)
                if(Button(T("chart.tool."+i),x+i%2*178,y+362+i/2*54,171,45,i==pen))SelectPen(i);
            if(Button(T("chart.erase"),x,y+549,350,43))ClearPin();
            ChartButtons(x,y);
        }
    }
}
