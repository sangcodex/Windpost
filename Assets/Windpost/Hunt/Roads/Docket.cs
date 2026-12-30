using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        internal const float CabinetX=-1.293f,CabinetZ=-3.659f;
        static readonly string[] Records={"roles.shell","roles.grain","roles.thyme","roles.thread","roles.bell","roles.net","roles.blank"};
        readonly Transform[] pulls=new Transform[7];
        readonly Vector3[] origins=new Vector3[7];
        readonly string[] inspect=new string[7];
        readonly string[] goods=new string[6];
        Transform cupboard;
        int sliding;
        float drawn;
        internal float OpenLength=>drawn;
        internal Transform Drawer(int j)=>pulls[j];
        internal static Vector3 DrawerPoint(int j)=>OfficeAt(CabinetX+(j==6?0:j%2==0?.808f:-.808f),CabinetZ+1.453f);

        void InstallArchive()
        {
            cupboard=Place("Registry/HarbourRegister",Office,V(CabinetX,0,CabinetZ));
            Solid(cupboard,V(0,1.092f,0),3.463f,2.186f,.852f);
            for(int j=0;j<pulls.Length;j++)
            {
                var rod=pulls[j]=Art.Find(cupboard,j==6?"Secret":"Drawer"+(j+1));
                origins[j]=rod.localPosition;
                Solid(rod,V(0,0,.078f),j==6?1.04f:1.496f,j==6?.202f:.468f,.097f);
                inspect[j]=g.T("roles.slide",g.T(Records[j]));
                if(j<Berths)goods[j]=g.T("roles.bound",g.T(Records[j]));
            }
        }

        void DrawCabinet()
        {
            float age=Now-Book.turned;
            int number=Book.drawer;
            if(number==0)return;
            float d=.319f*Field.Smooth(0,.42f,age)*Field.Smooth(3.267f,2.967f,age);
            if(number!=sliding && sliding>0)pulls[sliding-1].localPosition=origins[sliding-1];
            if(drawn!=d || sliding!=number)
                pulls[number-1].localPosition=origins[number-1]+Vector3.forward*d;
            sliding=number;
            drawn=d;
        }

        // Tilt chooses the row and the side of the counter chooses the column.
        // This remains usable when the camera steps forward against the wall.
        int Row(Vector2 p,float pitch)
        {
            float dx=p.x-CabinetX;
            if(Abs(dx)>1.936f || p.y<CabinetZ+.478f || p.y>CabinetZ+2.11f)return -1;
            if(Book.sealedAt==63 && Abs(dx)<.54f && pitch<1.5f)return 6;
            return (pitch<6?0:pitch<26?2:4)+(dx<0?1:0);
        }

        bool ClearFace(int j)
        {
            var front=origins[j];
            foreach(var h in S.players)
            {
                if(!h.active || !InOffice(h.pos))continue;
                var p=cupboard.InverseTransformPoint(h.pos);
                if(p.z<1.051f && Abs(p.x-front.x)<(j==6?.778f:.998f))return false;
            }
            return true;
        }

        void Slide(int i,int j)
        {
            var b=Book;
            if(b.drawer!=0 && Now-b.turned<3.293f){g.Notify(i,"roles.stop");return;}
            if(!ClearFace(j)){g.Notify(i,"roles.clear");return;}
            b.drawer=j+1;
            b.turned=Now;
            b.lastReader=i;
            if(j==6)
            {
                b.unsealed=true;
                b.found=true;
                g.Notify(i,"roles.seventh");
            }
            else
            {
                b.drawers|=1<<j;
                g.Notify(i,"roles.file."+j);
            }
            Attend(i,cupboard.TransformPoint(origins[j]),Chore.Letter);
            g.Sound("paper",1.137f);
        }

        static bool AtCounter(Vector2 p)=>p.y>LedgerPos.z+.372f && (p-LedgerPos.Flat()).sqrMagnitude<3.433f;

        void Attend(int seat,Vector3 point,Chore chore)
        {
            var h=S.players[seat];
            h.stowed=true;
            h.Act(chore);
            Vector2 v=(point-h.pos).Flat();
            if(v.sqrMagnitude>.01f)h.yaw=Atan2(v.x,v.y)*Rad2Deg;
        }

        bool Greeting=>Book.looked>Book.printer;
        bool CanHail(Hunter h)=>Standing && (h.pos-Writer.position).sqrMagnitude<1.761f;

        void Meet(int seat,bool onFoot=false)
        {
            var b=Book;
            string text=!b.met?"roles.welcome":b.found?"roles.whistle":b.sealedAt==63?"roles.higher":
                b.visited==0?"roles.assign":b.drawers==63?"roles.remain":"roles.look";
            b.met=true;
            b.looked=Now;
            if(onFoot)Attend(seat,Writer.position,Chore.Signal);
            else
            {
                b.printer=Now;
                b.stamps=Min(b.stamps+1,HuntState.MaxStock);
                Attend(seat,counter.position,Chore.Reach);
                if(Standing)text=b.found?"roles.back":b.sealedAt==63?"roles.wax":"roles.desk";
            }
            g.Notify(seat,text);
            g.Sound(onFoot?"chime":"paper",.85f);
        }

        string AtHand(Hunter h)
        {
            if(InOffice(h.pos))
            {
                var p=Local(h.pos);
                int j=Row(p,g.CameraPitch);
                if(j>=0)return inspect[j];
                if(AtCounter(p))return g.T(Standing?"roles.sign":"roles.counter");
                if(CanHail(h))return g.T("roles.counter");
                if(Abs(p.x)<1.94f && p.y>3.49f && Book.opening<.77f)return g.T("roles.step");
                return null;
            }
            if(SaltTread(h.pos.Flat(),out var tread) && !h.tide)
            {
                float water=g.Tides.Level(h.pos.Flat())-tread;
                if(water>.05f && water<1.25f && h.pos.y<1)return g.T("roles.filled");
                if(Book.Cargo(g.Local)==3)return g.T("roles.fill");
            }
            if(h.pos.y<.89f || h.swimming || h.scrambling)return null;
            return WorkTip(h);
        }

        internal bool Use(int seat,HuntInput input)
        {
            if(ReadAtoll(seat))return true;
            var h=S.players[seat];
            if(h.boat || h.AtRest || h.hp<=0 || h.scrambling || h.swimming || h.pos.y<.889f ||
                !Ahead(h.pos.Flat()) || S.fight.duel[seat].cut!=Cut.Idle)return false;
            if(!InOffice(h.pos))return VisitTrade(seat);
            var p=Local(h.pos);
            int j=Row(p,14-input.elevation);
            if(j>=0){Slide(seat,j);return true;}
            bool manual=AtCounter(p);
            if(!manual && !CanHail(h))return false;
            Meet(seat,!manual);
            return true;
        }

        internal float ReadDrawer(float bearing,out Vector3 focus)
        {
            focus=default;
            int j=Book.drawer-1;
            if(j<0 || Book.lastReader!=g.Local || !InOffice(Me.pos) || Me.speed>.236f ||
                S.fight.duel[g.Local].cut!=Cut.Idle || (Me.pos-DrawerPoint(j)).sqrMagnitude>.94f)return 0;
            float attention=Field.Smooth(62,17,Abs(DeltaAngle(bearing,90)));
            float age=Now-Book.turned;
            focus=pulls[j].position-pulls[j].forward*.102f+Vector3.up*(j==6?.06f:.1f);
            return attention*Field.Smooth(.18f,.64f,age)*Field.Smooth(3.05f,2.14f,age);
        }
    }
}
