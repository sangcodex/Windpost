using System;
using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    [Serializable]
    public struct KitchenRun
    {
        public float call,accepted;
        public int cargo,waiting,rounds,claimed;
        public int wave,board,tray;
        public bool called;

        public bool Valid(float lift)=>call>=0 && call<1e9f && accepted>=0 && accepted<1e9f &&
            wave>=0 && wave<30000000 && (uint)tray<=3 && (uint)board<=3 &&
            (wave>0 || (tray|board)==0) && (tray&board)==0 &&
            (cargo==0 || cargo==1 || cargo==3) && (waiting==0 || waiting==1 || waiting==3) &&
            (uint)rounds<=HuntState.MaxStock && claimed>=0 && claimed<=rounds &&
            (waiting==0?claimed==rounds:claimed+1==rounds) &&
            (cargo==0 || waiting==0 && lift<.5f && rounds<HuntState.MaxStock);

        public void Call(float time)
        {
            called=true;
            call=time;
            cargo=1;
        }
    }

    sealed partial class HuntKeep
    {
        const float ServedAt=6.63f;
        Transform platform,drive,secondary,counterweight,falls,returnFall,catchBrake;
        Transform covered,serving,coverOnCart;
        Vector3 unloaded,lead;
        float lastLift=-1;
        internal float Travel=>unloaded.y-platform.localPosition.y;
        internal float CounterTravel=>counterweight.localPosition.y-lead.y;
        internal Vector2 FallLength=>new Vector2(falls.localScale.y,returnFall.localScale.y);
        internal float Drum
        {
            get
            {
                var face=drive.localRotation*Vector3.up;
                return Atan2(face.z,face.y)*Rad2Deg;
            }
        }
        internal float Brake=>catchBrake.localEulerAngles.x;
        internal bool Loaded=>serving.gameObject.activeInHierarchy;
        internal bool Delivered=>coverOnCart.gameObject.activeSelf;

        string LiftPrompt(Hunter h)
        {
            var k=g.State.keep;
            if(k.lift<1)return "keep.moving";
            if(k.supper.waiting>0)return "keep.downstairs";
            return h.fish>0?"keep.send":"keep.tryCatch";
        }

        void SendParcel(int i)
        {
            var s=g.State;
            var h=s.players[i];
            var k=s.keep;
            if(s.stage<5){g.Notify(i,"keep.find");return;}
            if(s.stage==5)
            {
                if(!k.supper.called)k.supper.Call(s.time);
                g.Story(6);
            }
            else
            {
                if(k.lift<1){g.Notify(i,"keep.busy");return;}
                if(k.supper.waiting>0){g.Notify(i,"keep.takeFirst");return;}
                if(h.fish<1){g.Notify(i,"keep.waitFish");return;}
                if(k.supper.rounds>=HuntState.MaxStock){g.Notify(i,"gear.full");return;}
                h.EatFish();
                k.supper.cargo=3;
                k.lift=0;
                g.Notify(i,"keep.sent");
            }
            h.yaw=Atan2(-9.53f-h.pos.x,7.64f-h.pos.z)*Rad2Deg;
            k.under.knock=s.time;
            h.Act(Chore.Lever);
            g.Sound("build",.78f);
        }

        void TakeParcel(int i)
        {
            ref var run=ref g.State.keep.supper;
            var h=g.State.players[i];
            if(run.waiting==0)
            {
                g.Notify(i,run.claimed==0?"keep.oldCart":"keep.cartGone");
                return;
            }
            if(h.supplies>HuntState.MaxStock-run.waiting){g.Notify(i,"gear.full");return;}
            h.supplies+=run.waiting;
            g.Notify(i,run.waiting==1?"keep.foundSupper":"keep.foundLunch");
            h.Act(Chore.Gather);
            run.waiting=0;
            run.claimed++;
            g.Sound("drop",.82f);
        }

        void AdvanceLift(KeepState k,float dt)
        {
            if(k.lift>=1)return;
            ref var run=ref k.supper;
            if(run.cargo==1 && g.State.time<run.call+ServedAt)return;
            float before=k.lift;
            k.lift=MoveTowards(k.lift,1,dt/LiftSeconds);
            if(before<.5f && k.lift>=.5f && run.cargo>0)
            {
                run.waiting=run.cargo;
                run.cargo=0;
                run.accepted=g.State.time;
                run.rounds++;
            }
        }

        void Lift()
        {
            var frame=Fit("Belfry/RepairShaft",inside,V(-9.53f,0,7.64f),180);
            platform=Art.Find(frame,"Platform");
            drive=Art.Find(frame,"Drum");
            secondary=Art.Find(frame,"Pinion");
            counterweight=Art.Find(frame,"Weight");
            falls=Art.Find(frame,"Ropes");
            returnFall=Art.Find(frame,"ReturnRope");
            catchBrake=Art.Find(frame,"Brake");
            unloaded=platform.localPosition;lead=counterweight.localPosition;
            Solid(frame,V(0,-.216f,0),2.45f,7.52f,2.013f);
            var rail=new Carving();
            // A narrow opening above the waist rail admits only the tray.
            for(int k=0;k<2;k++)
            {
                var p=V(-9.53f,-4*k,6.601f);
                rail.Block(p+V(0,.057f,0),2.46f,.114f,.102f,Iron);
                rail.Block(p+V(0,.712f,0),2.46f,.086f,.1f,Pine);
                rail.Block(p+V(0,.744f,-.045f),2.46f,.03f,.031f,BrassEdge);
                for(int j=-4;j<=4;j++)
                {
                    var at=p+V(j*.257f,.085f,0);
                    rail.Tube(at,at+V(0,.623f,0),.021f,Iron,7);
                    rail.Ring(at+V(0,.43f,0),.066f,.013f,j==0?Gilt:BrassEdge,true,9);
                }
                Lamp(inside,p+V(.85f,1.91f,.229f),Warm,k==0?3.94f:3.43f,4.71f);
            }
            Bake(rail,inside,"Brass landing rails");
            var trolley=Fit("OldBerth/MealCart",inside,V(-9.25f,-4,5.31f),180);
            Solid(trolley,V(0,.434f,.24f),1.29f,.868f,1.12f);
            coverOnCart=Art.Find(trolley,"Seventh");

            var crate=new Carving();
            crate.Block(V(0,.212f,0),.886f,.395f,.761f,Oak);
            for(int i=-3;i<=3;i++)
                crate.Block(V(i*.119f,.214f,.39f),.108f,.386f,.035f,i%2==0?Pine:Oak);
            for(int k=-1;k<=1;k+=2)
            {
                crate.Block(V(k*.341f,.219f,0),.071f,.452f,.827f,Iron);
                foreach(float h in new[]{.049f,.372f})crate.Tube(V(k*.341f,h,.416f),V(k*.341f,h,.43f),.021f,BrassEdge,7);
            }
            crate.Block(V(0,.483f,0),.987f,.064f,.858f,Pine);
            crate.Block(V(0,.525f,0),.825f,.022f,.714f,Flag);
            crate.Ring(V(0,.54f,0),.214f,.015f,BrassEdge);
            Bake(crate,platform,"Kitchen hamper");
            covered=Fit("Hearth/SeaSupper",platform,V(0,.538f,0));
            serving=Art.Find(covered,"Serving");
        }

        static void Show(Transform item,bool visible)
        {
            if(item.gameObject.activeSelf!=visible)item.gameObject.SetActive(visible);
        }

        void ShowLift(float t,KeepState k)
        {
            float lift=k.lift;
            float s=Clamp01(Min(lift,1-lift)/.42f);
            float travel=SmoothStep(0,4,s);
            platform.localPosition=unloaded-Vector3.up*travel;
            counterweight.localPosition=lead+Vector3.up*travel;
            falls.localScale=V(1,1+travel/2.316f,1);
            returnFall.localScale=V(1,1-travel/5.4f,1);
            float turn=travel/.221f*Rad2Deg;
            drive.localRotation=Quaternion.Euler(turn,0,0);
            secondary.localRotation=Quaternion.Euler(-2*turn,0,0);
            catchBrake.localRotation=Quaternion.Euler(18*SmoothStep(0,1,Min(s,1-s)*11),0,0);
            Show(covered,k.supper.cargo==3 || k.supper.cargo==1 && t>=k.supper.call+ServedAt || lift>=.5f);
            Show(serving,k.supper.cargo>0);
            Show(coverOnCart,k.supper.waiting!=0);
            if(lastLift>=0 && lastLift<1 && lastLift!=lift &&
                (lastLift<=0 && lift>0 || lastLift<.42f && lift>=.42f || lastLift<.58f && lift>=.58f || lift==1))
                LocalSound("wood",platform.position,.646f,.53f);
            lastLift=lift;
        }
    }
}
