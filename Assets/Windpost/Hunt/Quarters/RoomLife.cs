using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        void PairSeat(int i,Vector3 center,float yaw,float side,float lean)
        {
            var h=g.State.players[i];
            var peer=g.State.players[1-i];
            var axis=Vector2.right.Turn(yaw).Up(0);
            var middle=center+Vector2.up.Turn(yaw).Up(0)*lean;
            float place=Vector3.Dot(h.pos-middle,axis)<0?-side:side;
            if(peer.active && (peer.pos-middle-axis*place).sqrMagnitude<.41f)place=-place;
            g.Rest(i,Resting.Seated,middle+axis*place,yaw);
        }

        bool UseSeatOrRoom(int i,in Spot here)
        {
            var s=g.State;
            var h=s.players[i];
            var k=s.keep;
            switch(here.action)
            {
                case Station.Bed:
                    var frame=k.chamber.Get(0);
                    const float heel=.751f;
                    g.Rest(i,Resting.Asleep,frame.At(0,heel).Up(424.814f),frame.yaw,"keep.sleep");
                    break;
                case Station.Chair:
                    g.Rest(i,Resting.Seated,here.p+Vector3.left*(here.index*.029f),-90*here.index);
                    break;
                case Station.StudySeat:
                    PairSeat(i,here.p-Vector3.up*.047f,90,.388f,.008f);
                    break;
                case Station.Settle:
                    PairSeat(i,here.p+Vector3.up*.033f,k.chamber.Get(5).yaw,.38f,.072f);
                    break;
                case Station.Writing:
                    k.lampOff=!k.lampOff;
                    h.Act(Chore.Reach);
                    g.Sound("click",.78f);
                    g.Notify(i,k.lampOff?"room.dusk":"room.desk");
                    break;
                case Station.Tea:
                    if(h.hands>0)return true;
                    h.Act(Chore.Bowl);
                    h.hp=Min(100,h.hp+6);
                    g.Sound("drop",.88f);
                    g.Notify(i,"room.tea");
                    break;
                case Station.Books:
                    h.Act(Chore.Letter);
                    g.Sound("paper",1.1f);
                    g.Notify(i,here.index==3?"room.ledger":"room.chart");
                    break;
                case Station.Globe:
                    h.Act(Chore.Reach);
                    g.Sound("chime");
                    g.Notify(i,g.Tides.Ocean>0?"room.flood":"room.ebb");
                    break;
                case Station.Mirror:
                    h.Act(Chore.Lever);
                    k.nightBox=!k.nightBox;
                    g.Sound("wood",k.nightBox?1.2f:.91f);
                    g.Notify(i,k.under.delivered?"room.both":k.nightBox?"room.birds":"room.wick");
                    break;
                case Station.MengDesk:
                    k.readLog=!k.readLog;
                    h.Act(Chore.Lever);
                    g.Sound("wood",.93f);
                    g.Notify(i,k.readLog?"room.meng":"room.ruler");
                    break;
                default:return false;
            }
            return true;
        }

        internal void ShareMeal(int i)
        {
            var h=g.State.players[i];
            var peer=g.State.players[1-i];
            bool together=peer.active && peer.rest==Resting.Seated && (h.pos-peer.pos).sqrMagnitude<=12.24f;
            bool warm=Dining(h) && g.State.keep.supper.board!=0;
            if(h.supplies==0 && !warm){g.Notify(i,"room.empty");return;}
            if(h.hp>=100 && (!together || peer.hp>=100)){g.Notify(i,"room.full");return;}
            if(warm)
            {
                ref int board=ref g.State.keep.supper.board;
                int chosen=board==3 && h.pos.x>8.09f?2:board&-board;
                board&=~chosen;
            }
            else h.supplies--;
            h.hp=Min(100,h.hp+42);
            h.Act(Chore.Bowl);
            g.Sound("drop",1.04f);
            if(!together){g.Notify(i,warm?"room.stove":"room.supper");return;}
            peer.hp=Min(100,peer.hp+26);
            if(peer.hands<=0)peer.Act(Chore.Bowl);
            g.Notify(i,"room.share");
            g.Notify(1-i,"room.bowl");
        }
    }
}
