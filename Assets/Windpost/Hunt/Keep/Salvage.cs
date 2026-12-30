using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Transform keyRack,keyWheel,chestLid,tools;
        Transform travelling,plateLamp;
        Light wayLight;
        float lastCut=-1;
        internal bool AtBoard=>plateLamp.gameObject.activeSelf;
        internal bool OnBelt=>travelling.gameObject.activeSelf;
        internal float OpenChest=>-DeltaAngle(0,chestLid.localEulerAngles.x);

        void CutKeys(Carving c)
        {
            keyRack=Fit("Nightward/WinchBench",inside,V(6.026f,-4,8.091f),180);
            keyWheel=Art.Find(keyRack,"Wheel");
            Solid(keyRack,V(0,.562f,0),1.918f,1.122f,.92f);
            var target=keyRack.position.Flat().Up(416)-Vector3.forward*.244f;
            stations.Add(new Spot(Station.KeyBench,target,"cutKey",1.661f));
            var trunk=Fit("Hearth/SailChest",inside,V(-9.634f,Street,11.128f),90);
            chestLid=Art.Find(trunk,"Lid");
            Solid(trunk,V(0,.343f,0),1.019f,.686f,.687f);
            stations.Add(new Spot(Station.Salvage,trunk.position+Vector3.right*.21f,"salvage",1.693f));
            var kit=new Carving();
            for(int j=0;j<4;j++)
            {
                float z=.125f-.083f*j;
                kit.Beam(V(-.366f,.338f,z),V(.016f,.338f,z),.062f,.069f,Iron);
                kit.Beam(V(.048f,.338f,z),V(.37f,.338f,z),.064f,.069f,BrassEdge);
            }
            tools=Bake(kit,trunk,"Wedges and splices");
            var cloth=new Carving();
            cloth.Block(V(0,.246f,0),.829f,.082f,.432f,Red);
            for(int i=-1;i<=1;i++)
                cloth.Block(V(.257f*i,.29f,0),.022f,.008f,.424f,Gilt);
            Bake(cloth,trunk,"Chain keeper's sash");
            c.Block(V(-9.634f,Street+.014f,11.128f),1.013f,.028f,1.395f,Tar);
            c.Beam(V(4.158f,-1.19f,8.21f),V(7.769f,-1.19f,8.21f),.159f,.183f,Oak);
            for(int j=0;j<6;j++)
            {
                var p=V(4.816f+j*.489f,-1.262f,8.142f);
                var bottom=p-V(0,.337f+.113f*(j%4),.01f);
                c.Tube(p,bottom,.018f,Pine,6);
                c.Ring(bottom,.089f,.018f,BrassEdge,true,10);
                c.Tube(bottom,bottom-V(.022f,.151f,0),.019f,Iron,6);
            }
            travelling=Art.Model("Nightward/DeskLantern",g.Root);
            travelling.localScale=Vector3.one*.788f;
            Show(Art.Find(travelling,"Scrap"),false);
            Show(travelling,false);
            var pylon=new Carving();
            var p0=V(-4.95f,2.339f,11.68f);
            pylon.Block(p0,.42f,.077f,.357f,Oak);
            pylon.Block(p0+Vector3.up*.039f,.323f,.024f,.291f,BrassEdge);
            Bake(pylon,g.Root,"The night shift ledge");
            plateLamp=Fit("Nightward/DeskLantern",g.Root,p0+Vector3.up*.051f,180);
            Show(Art.Find(plateLamp,"Scrap"),false);
            wayLight=Lamp(plateLamp,V(0,.236f,.121f),Warm,2.3f,3.86f);
            Show(plateLamp,false);
        }

        void MakeKey(int seat)
        {
            var s=g.State;
            ref var u=ref s.keep.under;
            if(u.door<.99f){g.Notify(seat,"lock.hint");return;}
            if(u.keyCut>0){g.Notify(seat,u.salvaged>0?"lock.worn":"lock.arc");return;}
            s.players[seat].Act(Chore.Lever);
            s.players[seat].yaw=0;
            u.keyCut=s.time;
            g.Sound("forge",.789f);
            g.Notify(seat,"lock.key");
        }

        void RecoverChest(int seat)
        {
            var s=g.State;
            ref var u=ref s.keep.under;
            if(u.keyCut==0 || s.time-u.keyCut<1.25f){g.Notify(seat,"lock.stuck");return;}
            if(u.salvaged>0){g.Notify(seat,"lock.note");return;}
            if(s.oreBank>HuntState.MaxStock-2 || s.wood>HuntState.MaxStock-5)
            {g.Notify(seat,"gear.full");return;}
            s.players[seat].Act(Chore.Gather);
            s.players[seat].yaw=-90;
            s.oreBank+=2;s.wood+=5;
            u.salvaged=s.time;
            g.Sound("wood",.618f);
            g.Notify(seat,"lock.wedges");
        }

        void RestoredTools(float t,Underflow u)
        {
            float cut=u.keyCut==0?0:SmoothStep(0,1,(t-u.keyCut)/1.249f);
            keyWheel.localRotation=Quaternion.Euler(0,0,cut*468);
            if(cut>.33f && cut<.735f && lastCut!=u.keyCut)
            {
                lastCut=u.keyCut;
                LocalSound("forge",keyWheel.position,1.239f,.596f);
            }
            float age=u.salvaged==0?0:t-u.salvaged;
            float lid=SmoothStep(0,1,age/.661f);
            chestLid.localRotation=Quaternion.Euler(-64*lid,0,0);
            Show(tools,age<1.379f);
            if(age<1.379f)
            {
                float lift=SmoothStep(0,1,(age-.46f)/.886f);
                tools.localPosition=Vector3.up*(lift*.619f);
                tools.localScale=Vector3.one*(1-SmoothStep(0,1,(lift-.631f)/.369f));
            }
        }

        void CarryLight(float t)
        {
            var s=g.State;
            var u=s.keep.under;
            Show(plateLamp,u.delivered);
            if(u.delivered)
            {
                wayLight.intensity=2.417f+.12f*Sin(11*t)+.23f*Cos(7*t);
                Show(travelling,false);
                return;
            }
            int i=s.players[u.carrier].active?u.carrier:0;
            var h=s.players[i];
            bool carried=(u.finds&8)!=0 && h.active && !h.boat && !h.swimming && !h.AtRest &&
                h.hp>0 && h.slide<=0 && g.Running;
            Show(travelling,carried);
            if(!carried)return;
            var body=g.Bodies[i].root;
            if(travelling.parent!=body)
            {
                travelling.SetParent(body,false);
                g.KeepVisible(travelling);
            }
            float swing=Clamp(h.speed,0,6)*1.63f*Sin(t*8);
            travelling.localPosition=V(.277f,.641f,-.166f);
            travelling.localRotation=Quaternion.Euler(swing,75,5);
        }
    }
}
