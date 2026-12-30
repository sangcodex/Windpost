using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntPort
    {
        Transform cover,fishCover,striker,yoke,pin;
        Light workLight;
        float ringing=20;
        readonly Watchman[] watch=new Watchman[2];
        internal Pose Apprentice=>child;
        internal bool Covered=>cover.localScale.y>=.97f;
        internal bool Ringing=>ringing<1.52f;

        void PrepareQuay(Transform fabric,Transform fish)
        {
            cover=Canvas(fabric,.52f,1.135f);
            fishCover=Canvas(fish,.54f,1.01f);
            workLight=Lamp(fabric,new Vector3(-.26f,1.98f,.77f),new Color(1,.67f,.26f),1.47f,4.58f);
            var brass=Place("Hearth/HarborBell",new Vector3(3.11f,1.19f,16.89f),180);
            brass.localScale=Vector3.one*.862f;
            yoke=Art.Find(brass,"Yoke");striker=Art.Find(brass,"Clapper");
            Solid(brass,new Vector3(0,.95f,0),1.74f,1.9f,.86f);
            var tool=new Carving();
            tool.Tube(new Vector3(0,0,-.069f),new Vector3(0,0,.157f),.012f,Oak,8);
            tool.Tube(new Vector3(0,-.045f,.151f),new Vector3(0,.037f,.151f),.021f,BrassEdge,8);
            pin=Art.Surface(child.Joint("HandR"),tool.Mesh("Tag punch"),Art.Finish("Enamel"));
            pin.localPosition=new Vector3(.014f,-.074f,.021f);
            for(int i=0;i<2;i++)watch[i]=new Watchman(this,i);
        }

        Transform Canvas(Transform owner,float z,float height)
        {
            var cloth=new Carving();
            for(int j=0;j<9;j++)
            {
                float x=(j-4)*.21f;
                cloth.Block(new Vector3(x,-height*.5f,0),.211f,height,.032f,j%2==0?Sea:Flag);
                cloth.Block(new Vector3(x,-height,0),.213f,.037f,.04f,BrassEdge);
            }
            var t=Art.Surface(owner,cloth.Mesh("Roll-up shopfront"),Art.Finish("Enamel"));
            t.localPosition=new Vector3(0,1.013f+height,z);
            return t;
        }

        Hunter Visitor(Vector3 at,float d=4)
        {
            Hunter guest=null;
            float best=d*d;
            foreach(var h in S.players)
            {
                if(!h.active || h.hp<=0 || h.boat || (h.pos-at).sqrMagnitude>=best)continue;
                best=(h.pos-at).sqrMagnitude;guest=h;
            }
            return guest;
        }

        static void Attend(Pose body,Vector3 point,float amount=1)
        {
            var gaze=body.root.InverseTransformPoint(point);
            if(gaze.sqrMagnitude<.12f)return;
            float angle=Clamp(Atan2(gaze.x,gaze.z)*Rad2Deg,-45,45);
            float pitch=Clamp(Atan2(1.24f-gaze.y,gaze.Flat().magnitude)*Rad2Deg,-17,24);
            body.Turn("Head",pitch*amount,angle*amount,-angle*.08f*amount);
        }

        void FerryWoman(float dt,float t)
        {
            if(!g.Running)return;
            var visitor=Visitor(berth);
            float reaction=Log.answered<=0?0:Max(0,1-Abs((t-Log.answered)-1.34f)/1.28f);
            bool pointing=S.stage==1 && reaction>.01f;
            var gaze=pointing?post:visitor!=null?visitor.pos:berth+Vector3.forward;
            var d=gaze-berth;
            float angle=MoveTowardsAngle(ferrier.root.eulerAngles.y,Atan2(d.x,d.z)*Rad2Deg,dt*(pointing?214:115));
            ferrier.root.rotation=Quaternion.Euler(0,angle,0);
            ferrier.Person(t,dt,0,wave:S.stage==0 && Repeat(t+1.22f,7)<1.32f);
            if(pointing)
            {
                float u=SmoothStep(0,1,Min(1,reaction*4));
                ferrier.Turn("ArmL",-83*u,-14*u,9*u);
                ferrier.Turn("ElbowL",-9*u);
                ferrier.Turn("Spine",6*u,-12*u,0);
            }
            if(visitor!=null || pointing)Attend(ferrier,gaze+Vector3.up*(pointing?.8f:1.29f));
        }

        static Vector3 ApprenticeAt(float t,out float shift,out bool closing)
        {
            // A short diagonal crosses behind the hanging nameplates, clear of the dog.
            float window=Repeat(t,340);
            float hour=PortLedger.Clock(t)%24;
            float retreat=Min(window-294,340-window);
            float night=Clamp01((Abs(hour-12)-6.08f)*16);
            shift=Max(Clamp01(retreat*.39f),night);
            closing=night>=shift?hour>12:window<317;
            float blend=SmoothStep(0,1,shift);
            return Vector3.Lerp(new Vector3(-4.86f,1.2f,12.269f),new Vector3(-6.62f,1.2f,13.97f),blend);
        }

        void ApprenticeWork(float t,float dt)
        {
            var at=ApprenticeAt(t,out float shift,out bool closing);
            child.root.position=at;
            bool going=shift>0 && shift<1;
            float walk=going?1.42f*Sin(PI*shift):0;
            var guest=Visitor(at,2.35f);
            Vector3 d=guest!=null?guest.pos-at:Vector3.back;
            float aim=going?(closing? -46:134):guest!=null?Atan2(d.x,d.z)*Rad2Deg:shift>0?89:178;
            child.root.rotation=Quaternion.Euler(0,MoveTowardsAngle(child.root.eulerAngles.y,aim,dt*246),0);
            bool tap=!going && shift<=0 && guest==null && Repeat(t,6)<4.15f;
            if(pin.gameObject.activeSelf!=tap)pin.gameObject.SetActive(tap);
            child.Person(t,dt,walk);
            if(tap)
            {
                float beat=Pow(.5f+.5f*Sin(t*9.93f),4);
                child.Turn("Head",18,-9+9*beat,6);
                child.Turn("ArmR",-46,-7,-9);
                child.Turn("ElbowR",-23-42*beat,16);
                child.Turn("HandR",-21+31*beat,-8,0);
                child.Turn("ArmL",-37,-14,3);
                child.Turn("ElbowL",-34,-19);
            }
            else if(!going && guest!=null)Attend(child,guest.pos+Vector3.up*1.27f);
        }

        void Residents(float dt)
        {
            float t=S.time;
            if(ferrier.root.gameObject.activeSelf!=g.Running)ferrier.root.gameObject.SetActive(g.Running);
            float clock=PortLedger.Clock(t)%24;
            float dusk=SmoothStep(.024f,1,(Abs(clock-12)-6.28f)*6.4f);
            cover.localScale=fishCover.localScale=new Vector3(1,dusk,1);
            workLight.enabled=(dusk>.72f || g.World.town.weather==1) && (g.Eye.transform.position-berth).sqrMagnitude<330;
            FerryWoman(dt,t);
            ApprenticeWork(t,dt);
            foreach(var guard in watch)guard.Update(t,dt);
            for(int i=0;i<2;i++)
            {
                var h=S.players[i];
                if(emitted[i]!=h.runeId && h.effect==3 && h.voice==Voice.Bell && (h.runePoint-bell).sqrMagnitude<8)
                    ringing=0;
            }
            ringing=Min(8,ringing+dt);
            float swing=Exp(-ringing*1.65f);
            yoke.localRotation=Quaternion.Euler(31*Sin(ringing*9)*swing,0,0);
            striker.localRotation=Quaternion.Euler(-24*Sin(ringing*9+1.21f)*swing,0,0);
        }
    }
}
