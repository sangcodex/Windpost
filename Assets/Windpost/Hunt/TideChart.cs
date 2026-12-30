using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        internal static Vector2 ChartDoor=>Doorstep.Flat();
    }

    sealed partial class HuntPort
    {
        internal Vector2 Doorplates=>names.Rack.Flat();
        internal Vector2 YoungClerk=>child.root.position.Flat();
    }

    public sealed partial class HuntGame
    {
        float chartZoom=1;
        int linkedPage=-1;
        bool chartHeld,chartDragged,drawingPlate;
        Vector2 chartCentre,chartGrab,chartOrigin;

        float ChartExtent=>SeaChart?Roadstead.Limit*2:TideGrid.N;
        Vector2 ChartActor(int n)
        {
            var player=State.players[n];
            return player.pos.y>100?HuntKeep.ChartDoor:player.boat?State.tide.boat:player.pos.Flat();
        }

        void CentreChart(Vector2 centre)
        {
            float limit=.5f*ChartExtent*(1-1/chartZoom);
            chartCentre=new Vector2(Clamp(centre.x,-limit,limit),Clamp(centre.y,-limit,limit));
        }

        void ChangeScale(float multiplier,Vector2 cursor)
        {
            var keepPoint=(cursor-OnMap(Vector2.zero))/Metre;
            keepPoint.y=-keepPoint.y;
            float before=chartZoom;
            chartZoom=Clamp(chartZoom*multiplier,1,4);
            CentreChart(Vector2.LerpUnclamped(keepPoint,chartCentre,before/chartZoom));
            chartHeld=false;
        }

        void ChartAt(Vector2 target)
        {
            if(!Roadstead.Mainland(target) && !SeaChart)FlipChart();
            chartZoom=Max(chartZoom,SeaChart?3:2);
            CentreChart(target);
            chartHeld=false;
        }

        void StartChart(bool fromBook)
        {
            if(Me.AtRest || Me.hp<=0)return;
            if(Me.pole.Active){Toast(T("chart.fishing"));return;}
            chart??=new HarbourSheet(this);
            inventory=false;
            surveying=true;
            linkedPage=fromBook?leaf:-1;
            SeaChart=linkedPage is 4 or 5 || !fromBook && !Roadstead.Mainland(Me.pos.Flat());
            openedAt=State.time;
            chartHealth=Me.hp;
            pen=0;
            plotting=chartHeld=false;
            toastTime=0;
            chartZoom=1;
            chartCentre=Vector2.zero;
            if(fromBook)ChartAt(ChartTarget());
            SetMouse();
            Sound("paper",.84f);
        }

        void ChartToLog()
        {
            int selected=linkedPage>=0?linkedPage:SeaChart?OldWay?5:4:0;
            ChartFold();
            OpenNotes();
            leaf=selected;
        }

        Vector2 ChartTarget()
        {
            if(SeaChart)
            {
                if(linkedPage!=4 && OldWay && State.reply.Stage<Atolls.Count)
                    return Atolls.Berth(State.reply.Stage);
                int load=State.registry.Cargo(Local);
                return load>0?Roadstead.CounterAt(load-1).Flat():Roadstead.Visitor.Flat();
            }
            if(linkedPage==1)return port.Doorplates;
            if(linkedPage==2)return Tides.Sealed?Tides.PoolMarker:EastBay;
            return StoryPin();
        }

        Vector2 StoryPin()
        {
            return CurrentLead() switch
            {
                0 or 10=>port.FerryMarker,
                1=>State.fight.enemies[0].pos.Flat(),
                2=>port.ReceiptMarker,
                7 or 11 or 12=>Tides.Sealed?Tides.PoolMarker:EastBay,
                18=>port.YoungClerk,
                _=>HuntKeep.ChartDoor
            };
        }

        // The inlet lies between the two natural spits defined in Quay.Coast.
        static readonly Vector2 EastBay=new Vector2(8,22);

        bool ChartTap(Mouse mouse,Vector2 cursor)
        {
            if(mouse.leftButton.wasPressedThisFrame)
            {
                chartHeld=OnPaper(cursor);
                chartDragged=false;
                chartGrab=cursor;
                chartOrigin=chartCentre;
            }
            if(!chartHeld)return false;
            Vector2 d=cursor-chartGrab;
            if(d.sqrMagnitude>=25)chartDragged=true;
            if(chartDragged)CentreChart(chartOrigin+new Vector2(-d.x,d.y)/Metre);
            if(mouse.leftButton.isPressed)return false;
            chartHeld=false;
            return mouse.leftButton.wasReleasedThisFrame && !chartDragged && OnPaper(cursor);
        }

        void ChartNavigation(float scroll)
        {
            Vector2 middle=new Vector2(ChartLeft+ChartSize/2,ChartTop+ChartSize/2);
            Vector2 pointer=ChartMouse();
            if(Press(Key.Tab))FlipChart();
            else if(Down(Key.LeftCtrl) || Down(Key.RightCtrl))
            {
                if(Abs(scroll)>.01f && OnPaper(pointer))ChangeScale(scroll>0?1.25f:.8f,pointer);
            }
            else if(SeaChart?scroll>.5f:scroll<-.5f)FlipChart();
            if(Press(Key.Equals) || Press(Key.NumpadPlus))ChangeScale(1.25f,middle);
            if(Press(Key.Minus) || Press(Key.NumpadMinus))ChangeScale(.8f,middle);
            if(Press(Key.Home))ChartAt(ChartActor(Local));
            if(Press(Key.End))ChartAt(ChartTarget());
            Vector2 nudge=new Vector2((Down(Key.RightArrow)?1:0)-(Down(Key.LeftArrow)?1:0),
                (Down(Key.UpArrow)?1:0)-(Down(Key.DownArrow)?1:0));
            if(nudge.sqrMagnitude>0)CentreChart(chartCentre+nudge.normalized*(310*Time.unscaledDeltaTime/Metre));
        }

        void ChartButtons(float x,float y)
        {
            var centre=new Vector2(ChartLeft+ChartSize/2,ChartTop+ChartSize/2);
            if(Button("-",ChartLeft+290,y-58,45,40))ChangeScale(.8f,centre);
            if(Button("+",ChartLeft+340,y-58,45,40))ChangeScale(1.25f,centre);
            if(Button(T("sig.centre"),ChartLeft+393,y-58,87,40))ChartAt(ChartActor(Local));
            if(Button(T("sea.track"),ChartLeft+488,y-58,95,40))ChartAt(ChartTarget());
            if(Button(T("sig.log")+"  L",ChartLeft+590,y-58,87,40))ChartToLog();
            if(Event.current.type!=EventType.Repaint)return;
            Text(T("sig.waypoint"),x,y+601,353,26,16,Green);
            Text(T("sea.keys",chartZoom),x,y+632,353,31,16,Paper);
        }

        void ChartBeacon()
        {
            Vector2 p=ChartTarget();
            if(!InFrame(p))return;
            Vector2 d=OnMap(p);
            float pulse=ReducedMotion?0:Sin(Time.unscaledTime*3);
            float size=38+pulse*3;
            Bar(d.x-16,d.y-16,32,32,Teal,16);
            Sigil(d.x,d.y,size,Gold);
            InkPin(p,T("sea.mark"),Gold,true);
        }
    }
}
