using UnityEngine;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        internal static Rect PlanPanel(float w,float h)=>new Rect(w-404,h*.5f-253,376,444);

        internal static Rect PageButton(int index,bool write,float width,float height)
        {
            var panel=PlanPanel(width,height);
            float y=panel.y+83+53*index+(index>=3?46:0);
            return new Rect(panel.x+(write?269:193),y,write?91:index>=3?167:70,39);
        }

        bool TurnLeaf(float wide,float tall,Vector2 point,bool click)
        {
            if(!PlanPanel(wide,tall).Contains(point))return false;
            for(int i=0;i<6;i++)
            {
                bool write=i<3 && PageButton(i,true,wide,tall).Contains(point);
                if(!write && !PageButton(i,false,wide,tall).Contains(point))continue;
                over=32+i+(write?6:0);
                if(click){Tides.AskPage(i,write);Sound("click");}
                break;
            }
            return true;
        }

        void ShowLeaves()
        {
            var panel=PlanPanel(width,height);
            float x=panel.x,y=panel.y;
            Bar(x,y,panel.width,panel.height,new Color32(11,39,42,249),11);
            Text(T("album.title"),x+18,y+6,330,39,23,Paper,false,true);
            Text(T("album.explain"),x+18,y+43,345,28,15,Muted);
            Text(T("album.example"),x+18,y+242,335,35,18,Gold);
            for(int i=0;i<6;i++)
            {
                var read=PageButton(i,false,width,height);
                if(i<3)
                {
                    var page=State.tide.folio.pages[i];
                    Text(T("album.number",i+1),x+18,read.y-3,86,26,17,Gold);
                    Text(T(page.version==0?"album.blank":"album.count",page.items.Length),x+18,read.y+18,164,25,15,Muted);
                    Chip(PageButton(i,true,width,height),Tides.ConfirmPage(i)?"album.sure":"album.write",38+i,true);
                }
                else Text(T("album.model"+(i-3)),x+18,read.y,164,39,17,Paper);
                Chip(read,i<3?"album.read":"album.try",32+i,false);
            }
            void Chip(Rect rect,string key,int index,bool bright)
            {
                Bar(rect.x,rect.y,rect.width,rect.height,over==index?Gold:bright?Teal:Paper,6);
                Text(T(key),rect.x,rect.y,rect.width,rect.height,16,bright && over!=index?Paper:Teal,true);
            }
        }
    }
}
