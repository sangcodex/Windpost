using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        int leaf;
        float receivedAt=-100;
        internal bool Reading=>receivedAt+.01f<=State.time && State.time<receivedAt+6.25f;
        internal int Leaf=>leaf;

        void ShowTicket()
        {
            if(HideNotifications || !Reading || Inside || Building || Me.boat || Me.hp<=0 || UnderThreat())return;
            float age=State.time-receivedAt;
            float weight=SmoothStep(0,1,Min(age*4,(6.25f-age)*2));
            var previous=GUI.color;
            GUI.color=new Color(1,1,1,weight);
            Ticket(28,Lerp(ToastY+30,ToastY,weight),false);
            GUI.color=previous;
        }

        void Ticket(float x,float y,bool archive)
        {
            float stamp=x+262;
            Bar(x+3,y+4,338,186,Dark,6);
            Bar(x,y,338,186,Paper,6);
            Bar(x+12,y+14,4,158,Brick,1);
            for(int i=0;i<12;i++)Bar(x+237,y+7+i*14,1,7,new Color(.49f,.42f,.29f,.54f));
            for(int i=0;i<8;i++)Bar(x+329,y+12+i*22,13,9,Dark,4);
            Text(T("log.bill"),x+28,y+10,206,34,25,Teal,false,true);
            Bar(x+29,y+51,186,1,Teal);
            Text(T("log.list"),x+29,y+51,208,94,17,Teal);
            Text(T(archive?"log.copied":"log.hint"),x+29,y+144,204,29,15,Brick);
            Text(T("log.port"),stamp-13,y+16,68,32,18,Teal,true);
            Bar(stamp-6,y+58,54,54,Brick,27);
            Bar(stamp-3,y+61,48,48,Paper,24);
            Text("07",stamp-2,y+61,46,46,29,Brick,true,true);
            Text("00:00",stamp-12,y+131,65,34,17,Brick,true);
        }

        void OpenNotes()
        {
            if(inventory && packTab==5){inventory=false;guardClick=.19f;SetMouse();return;}
            OpenPack(false);
            leaf=Roadstead.Ahead(Me.pos.Flat())?4:Atolls.Near(Me.pos.Flat(),19)>=0?5:0;
            packTab=5;
            receivedAt=-100;
            Sound("paper");
        }

        void Notes(float x,float y)
        {
            if(Button(T(UsingPad?"echoes.pad":"echoes.open"),x+229,y-137,113,41))
            {
                ReadHistory();
                return;
            }
            for(int j=0;j<6;j++)
                if(Button(T("log.tab."+j),x+j*120,y,115,40,j==leaf))leaf=j;
            if(Button(T("sig.chart")+"  P",x+723,y,123,40))
            {
                StartChart(true);
                return;
            }
            y+=leaf>=4?52:59;
            if(leaf==0)
            {
                if(State.stage>=3)Ticket(x+3,y+12,true);
                else
                {
                    Bar(x+3,y+12,338,182,Teal,5);
                    Text("01   02   03   04   05   06",x+8,y+37,321,49,24,Gold,true,true);
                    Text(T("log.blank"),x+23,y+103,299,69,17,Paper,true);
                }
                string last=State.stage>0?T("story."+State.stage):T("log.departure");
                Text(T("log.day",PortLedger.Date(State.time)+1),x+371,y,282,35,18,Gold);
                Text(T("sig.stage",State.stage),x+656,y,169,35,17,Green,true);
                Text(last,x+371,y+43,462,79,20,Paper);
                Bar(x+371,y+139,458,1,Green);
                Text(T("log.where"),x+371,y+154,444,28,15,Green);
                Text(T("goal."+CurrentLead()),x+371,y+184,466,59,18,Paper);
                Text(T("log.stub",State.port.copies,State.tide.freight.receipts),x+4,y+205,356,38,17,Gold);
            }
            else if(leaf==1)
            {
                Text(T(State.homeAt>0?"log.plate":"log.rack"),x,y,417,114,18,Paper);
                Text(T(State.port.friend?"log.bead":"log.pup"),x,y+125,417,121,18,Green);
                Bar(x+423,y,1,247,Gold);
                for(int j=1;j<=3;j++)
                {
                    bool seen=State.port.copies>=j;
                    Text(seen?T("log.copy."+j):T("log.hidden",j),x+457,y+(j-1)*82,379,74,17,seen?Paper:Gold);
                }
            }
            else if(leaf==2)
            {
                Text(T("log.weir"),x+6,y,392,257,18,Paper);
                Bar(x+409,y,1,251,Gold);
                Text(T("log.trade"),x+441,y,400,257,18,Paper);
            }
            else if(leaf==3)Text(T("inventory"),x,y-3,843,264,17,Paper);
            else if(leaf==4)BillOfLading(x,y);
            else ReplyPage(x,y);
        }
    }
}
