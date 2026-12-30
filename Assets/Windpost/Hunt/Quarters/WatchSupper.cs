using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        const float ServiceCycle=35.68f,HandsOff=16.364f;
        readonly Transform[] candles=new Transform[3];
        Transform soupL,soupR;
        int announcedWave;
        internal Transform ServedSoup=>soupL;
        internal Transform CarriedSoup=>leftDish;

        void Tableware()
        {
            var table=Fit("Quarters/WatchSupper",inside,V(8.09f,.9464f,-2.38f));
            for(int j=0;j<candles.Length;j++)candles[j]=Art.Find(table,"Flame"+j);
            soupL=Fit("Hearth/SeaSupper",table,V(-.353f,.008f,2.209f));
            soupR=Fit("Hearth/SeaSupper",table,V(.353f,.008f,2.209f),90);
            Show(soupL,false);Show(soupR,false);
        }

        static bool Dining(Hunter h)=>h.rest==Resting.Seated && Abs(h.pos.y-420)<.13f &&
            h.pos.z<.11f && h.pos.z> -4.85f && Abs(h.pos.x-8.09f)<1.56f;

        internal string TablePrompt(Hunter h)
        {
            var k=g.State.keep.supper;
            if(Dining(h) && k.board!=0)return g.T("room.served",k.board==3?2:1);
            return g.T("room.eat",h.supplies);
        }

        static float MessAge(in KitchenRun order,float time)=>order.called?time-order.call-ServedAt-7.31f:time;

        // A tray only carries the portions that were missing when the runner left.
        // Keep both masks in the host snapshot, even for guests outside the hall.
        void ServeBoard(ref KitchenRun order,float time)
        {
            float age=MessAge(order,time);
            if(age<0 || !order.called && g.State.stage<=5)return;
            int wave=1+FloorToInt(age/ServiceCycle);
            if(wave>order.wave)
            {
                if(wave>order.wave+1)order.board=3;
                else order.board|=order.tray;
                order.wave=wave;
                order.tray=3^order.board;
            }
            if(order.tray==0 || Repeat(age,ServiceCycle)<HandsOff)return;
            order.board|=order.tray;
            order.tray=0;
            for(int i=0;i<2;i++)
                if(Dining(g.State.players[i]))g.Notify(i,"room.runner");
        }

        void PassToMess(float t,bool serving,float course,KitchenRun order)
        {
            for(int i=0;i<3;i++)
            {
                float beat=t*13.61f+i*1.2f;
                candles[i].localScale=V(1,1+.074f*Sin(beat)+.046f*Cos(beat*1.86f),1);
                candles[i].localRotation=Quaternion.Euler(5*Sin(beat*.61f),0,4.6f*Cos(beat));
            }
            float slide=serving?InverseLerp(15.173f,HandsOff,course):0;
            void Pass(int bit,Transform from,Transform to)
            {
                bool taking=serving && (order.tray&bit)!=0;
                Show(from,taking);
                Show(to,(order.board&bit)!=0);
                if(!taking)return;
                // The hand-off is in world space so the tray can lean under the load.
                var hook=from.parent;
                var ease=SmoothStep(0,1,slide);
                from.SetPositionAndRotation(Vector3.Lerp(hook.position,to.position,ease)+Vector3.up*(Sin(PI*slide)*.18f),
                    Quaternion.Slerp(hook.rotation,to.rotation,ease));
            }
            Pass(1,leftDish,soupL);
            Pass(2,rightDish,soupR);
            if(!serving || course<HandsOff || announcedWave==order.wave)return;
            announcedWave=order.wave;
            if(course<HandsOff+.14f && order.board!=0)
                LocalSound("drop",soupL.position,1.41f,.5f);
        }
    }
}
