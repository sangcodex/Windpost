using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    [Serializable]
    public sealed class PortLedger
    {
        public int berth,printed,signed,copies;
        public float inkAt,answered,sealAt,startled,wingsAt;
        public int keeper;
        public bool freed,friend,bait;
        public static float Clock(float time)=>15.45f+time*.016f;
        public static int Date(float time)=>FloorToInt(Clock(time)/24);
        public bool Pending=>printed>signed;
        public bool Valid()=>(uint)berth<=4 && (uint)printed<=1000000 && (uint)signed<=(uint)printed &&
            (uint)copies<=(uint)signed && inkAt>=0 && inkAt<1e9f && answered>=0 && answered<1e9f &&
            sealAt>=0 && sealAt<1e9f && startled>=0 && startled<1e9f && wingsAt>=0 && wingsAt<1e9f && (uint)keeper<2;
    }

    sealed partial class HuntPort
    {
        Transform desk,slip,drum,drawer;
        Vector3 printOrigin,drawerOrigin;
        int lastPaper=-1;
        bool fixedRoller;
        PortLedger Log=>S.port;
        internal float Extension=>slip.gameObject.activeSelf?slip.localPosition.z-printOrigin.z:0;
        internal Vector3 Press=>desk.position;

        void MakeDesk()
        {
            desk=Place("Hearth/ReceiptDesk",post,-11);
            drum=Art.Find(desk,"Roller");
            slip=Art.Find(desk,"Slip");
            drawer=Art.Find(desk,"Drawer");
            printOrigin=slip.localPosition;
            drawerOrigin=drawer.localPosition;
            KeepKit.Solid(desk,new Vector3(0,.66f,-.18f),1.492f,1.32f,.397f);
            KeepKit.Solid(desk,new Vector3(0,.444f,.005f),1.561f,.908f,.81f);
        }

        public void Step()
        {
            if(!g.Host)return;
            CheckSeal();
            DisturbGull();
            bool first=S.stage==2 && !Log.freed;
            int midnight=PortLedger.Date(S.time);
            if(first || midnight>Log.printed)
            {
                Log.freed|=first;
                Log.inkAt=S.time;
                if(midnight>Log.printed)
                {
                    Log.printed=midnight;
                    for(int i=0;i<2;i++)
                        if(S.players[i].active && S.stage>=3)g.Notify(i,"port.midnight");
                }
            }
        }

        void SignReceipt(int i,bool original)
        {
            var h=S.players[i];
            h.Act(Chore.Letter);
            Face(h,desk.position);
            if(original)g.Story(3);
            else if(Log.Pending)
            {
                Log.signed=Log.printed;
                Log.copies++;
                S.oreBank=Min(HuntState.MaxStock,S.oreBank+1);
                g.Notify(i,"port.copy."+Min(Log.copies,3));
            }
            else g.Notify(i,"port.read");
            g.Sound("paper");
        }

        static void Face(Hunter h,Vector3 destination)
        {
            Vector3 a=destination-h.pos;
            if(a.sqrMagnitude>.04f)h.yaw=Atan2(a.x,a.z)*Rad2Deg;
        }

        void Stamp()
        {
            float age=S.time-Log.inkAt;
            if(lastPaper!=Log.printed || fixedRoller!=Log.freed)
            {
                if(lastPaper>=0 && age<.2f && (S.players[g.Local].pos-post).sqrMagnitude<144)
                {
                    g.Sound("build",1.54f,.28f);
                    g.Sound("paper",.87f,.47f);
                }
                fixedRoller=Log.freed;
                lastPaper=Log.printed;
            }
            bool fresh=S.stage==2 || Log.Pending;
            if(slip.gameObject.activeSelf!=fresh)slip.gameObject.SetActive(fresh);
            float u=Clamp01(age/.91f);
            float ink=SmoothStep(0,1,u);
            float jiggle=Sin(28*u)*Sin(PI*u);
            float feed=ink+.017f*jiggle;
            slip.localPosition=printOrigin+Vector3.forward*(.305f*feed-.067f)+Vector3.up*(.006f*jiggle);
            slip.localRotation=Quaternion.Euler(15*feed,0,0);
            slip.localScale=new Vector3(1,1,.45f+.82f*feed);
            drum.localRotation=Quaternion.Euler(ink*540+jiggle*6,0,0);
            drawer.localPosition=drawerOrigin+Vector3.forward*(.116f*Sin(PI*ink)+(fresh?.049f:0));
        }
    }
}
