using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        Vector2 RoomPixel(Vector2 p)
        {
            var point=Eye.WorldToScreenPoint(p.Up(424));
            return new Vector2(point.x,Screen.height-point.y)/scale;
        }

        void RoomBorder(int which,in Setting placement,Color color)
        {
            var box=new RoomPlan.Extent(which,placement);
            var saved=GUI.matrix;
            var center=RoomPixel(box.center);
            var right=RoomPixel(box.center+box.right)-center;
            var up=RoomPixel(box.center+box.front)-center;
            float w=right.magnitude*box.half.x+8;
            float d=up.magnitude*box.half.y+8;
            var turn=Quaternion.Euler(0,0,Atan2(right.y,right.x)*Rad2Deg);
            GUI.matrix=saved*Matrix4x4.TRS(center,turn,Vector3.one)*Matrix4x4.Translate(-center);
            Outline(center.x-w,center.y-d,2*w,2*d,2.1f,color);
            Bar(center.x-12,center.y-d-2,24,5,color,2);
            GUI.matrix=saved;
        }

        void RoomPaper()
        {
            if(Event.current.type!=EventType.Repaint || !Eye.orthographic)return;
            var corner=RoomPixel(new Vector2(5.136f,-4.018f));
            var end=RoomPixel(new Vector2(11.13f,8.92f));
            var haze=new Color(.034f,.124f,.135f,1);
            Bar(0,0,width,corner.y,haze);
            Bar(0,corner.y,corner.x,end.y-corner.y,haze);
            Bar(end.x,corner.y,width-end.x,end.y-corner.y,haze);
            Bar(0,end.y,width,height-end.y,haze);
            Outline(corner.x,corner.y,end.x-corner.x,end.y-corner.y,1.5f,Gold);
            var plan=State.keep.chamber;
            float left=corner.x,span=end.x-corner.x,top=corner.y*.5f-37;
            Text(T("room.title"),left,top,291,50,36,Gold,false,true);
            Text(T("room.system",plan.revision),left,top+46,383,28,17,Paper);
            var center=width*.5f;
            int show=carried>=0?carried:pointed;
            if(show>=0)
            {
                var p=carried>=0?trialDrop:plan.Get(show);
                var tint=carried<0?Gold:objection==null?Green:objection=="room.same"?Gold:new Color32(255,122,84,255);
                string title=T("room.piece",T("room.i"+show),p.yaw);
                Bar(center-203,top+2,406,44,Teal,8);
                Text(title,center-202,top+2,404,44,24,tint,true);
                RoomBorder(show,p,tint);
                Text(T(carried<0?"room.pick":objection??"room.place"),center-301,top+47,602,30,18,tint,true);
            }
            else if(toastTime>0)Text(toast,center-325,top+11,650,56,20,Green,true);
            else Text(T("room.idle"),center-286,top+12,572,53,20,Paper,true);
            Text(T("room.done"),end.x-158,top+19,158,38,20,Paper,true);
            if(carried<0)
            {
                for(int i=0;i<RoomPlan.Count;i++)
                {
                    var point=RoomPixel(plan.Get(i).Center);
                    Bar(point.x-14,point.y-14,28,28,pointed==i?Gold:Teal,14);
                    Text(((i+1)%10).ToString(),point.x-14,point.y-15,28,29,17,pointed==i?Teal:Paper,true);
                }
            }
            else if(keep.PieceAt(carried))
            {
                var point=RoomPixel(plan.Get(carried).Center);
                Bar(point.x-9,point.y-1,18,2,Paper);
                Bar(point.x-1,point.y-9,2,18,Paper);
            }
            float row=(end.y+height)*.5f;
            Text(T(carried<0?"room.keys":"room.turn"),left,row-39,span,39,20,Gold,true);
            string tip=carried>=0?T(Down(UnityEngine.InputSystem.Key.Space)?"room.fine":"room.grid"):T("room.keep");
            Text(tip,left,row+2,span,34,17,Paper,true);
            if(toastTime>0 && show>=0)
            {
                var size=Min(401,MeasureText(toast,18)+38);
                Bar(center-size*.5f,corner.y+14,size,39,Paper,8);
                Text(toast,center-size*.5f,corner.y+14,size,39,18,Teal,true);
            }
        }
    }
}
