using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    sealed partial class WharfArt
    {
        Transform gearL,gearR,lineL,lineR,pawl,auxiliary;
        float lastAngle=-10;
        bool reversed;

        Transform Pin(string name)=>Art.Find(model,name);

        void FitHarbour(Field field)
        {
            switch(source.type)
            {
                case Drawbridge:
                    blade=Pin("Lift");
                    Box(V(0,-.098f,2),V(3.166f,.196f,4),blade);
                    for(int side=-1;side<=1;side+=2)
                    {
                        Box(V(side*1.48f,.33f,2),V(.13f,.66f,3.5f),blade);
                        Box(V(side*1.817f,.48f,-1.57f),V(.365f,1.03f,.86f));
                    }
                    break;
                case ChainGate:
                    blade=Pin("Gate");
                    wheel=Pin("Winch");
                    gearL=Pin("GearL");gearR=Pin("GearR");
                    lineL=Pin("LineL");lineR=Pin("LineR");
                    Box(V(0,-.91f,0),V(3.4f,4.18f,.35f),blade);
                    Box(V(0,4.56f,0),V(4,.84f,.74f));
                    for(int side=-1;side<=1;side+=2)
                    {
                        var pile=Pin(side<0?"PileL":"PileR");
                        float depth=Max(.14f,height-field.Ground(source.at+source.Axis*(side*1.84f))+.17f);
                        pile.localScale=V(1,depth/3,1);
                        Box(V(side*1.84f,(4.21f-depth)*.5f,0),V(.32f,4.21f+depth,.8f));
                    }
                    break;
                case CausewayBeam:
                    Box(V(0,-.09f,0),V(4,.18f,4));
                    for(int side=-1;side<=1;side+=2)Box(V(side*1.914f,.49f,0),V(.19f,1,4));
                    break;
                case TidePump:
                    wheel=Pin("Wheel");
                    Box(V(0,.97f,0),V(1.92f,1.94f,1.86f));
                    break;
                case Beacon:
                    Box(V(0,.055f,0),V(4,.11f,4));
                    if(!outline)
                    {
                        var drum=root.gameObject.AddComponent<CapsuleCollider>();
                        drum.center=V(0,2.7f,0);
                        drum.radius=1.23f;
                        drum.height=6.68f;
                    }
                    wheel=Pin("Lantern");
                    break;
                case PierHead:
                    Box(V(0,-.1f,0),V(4,.2f,4));
                    Box(V(1.425f,.43f,1.4f),V(.82f,.86f,.82f));
                    Box(V(-1.69f,.54f,1.28f),V(.38f,1.08f,.36f));
                    wheel=Pin("Winch");
                    break;
            }
        }

        void FitHearth(Works type)
        {
            float h=source.Part.height;
            var size=source.Half;
            if(type==FishBooth)
            {
                Box(V(0,.45f,.69f),V(2.61f,.9f,.58f));
                Box(V(0,2.19f,0),V(2.74f,.35f,1.93f));
                for(int j=-1;j<=1;j+=2)Box(V(1.166f*j,.96f,0),V(.135f,1.94f,1.67f));
                return;
            }
            if(type==TidemarkBed)
            {
                Box(V(0,.32f,0),V(1.27f,.64f,2.13f));
                Box(V(0,.96f,-.98f),V(1.27f,.65f,.125f));
            }
            else if(type==LampChair)
            {
                Box(V(0,.227f,0),V(.55f,.45f,.54f));
                Box(V(0,.792f,-.213f),V(.54f,.66f,.092f));
            }
            else Box(V(0,h*.5f,0),V(size.x*1.97f,h,size.y*1.97f));
            switch(type)
            {
                case WatchClock:wheel=Pin("Pendulum");pawl=Pin("Hour");auxiliary=Pin("Minute");break;
                case SailChest:wheel=Pin("Lid");break;
                case PortWardrobe:wheel=Pin("DoorL");pawl=Pin("DoorR");break;
                case PilotStove:wheel=Pin("Flames");pawl=Pin("Ladle");break;
                case BeaconLamp:wheel=Pin("Flame");break;
                case HarborBell:wheel=Pin("Yoke");pawl=Pin("Clapper");break;
                case RegistryShelf:wheel=Pin("Ledger");break;
            }
        }

        void Hinge(float value,bool reverse)
        {
            if(value==lastAngle && reverse==reversed)return;
            lastAngle=value;reversed=reverse;
            if(source.Door)blade.localRotation=Quaternion.Euler(0,value*(reverse?95:-95),0);
            else if(source.type==Drawbridge)blade.localRotation=Quaternion.Euler(-78*value,0,0);
            else if(source.type==ChainGate)
            {
                blade.localPosition=Vector3.up*(5.4f*value);
                lineL.localScale=lineR.localScale=V(1,1-5.4f*value/6.9f,1);
                wheel.localRotation=Quaternion.Euler(918*value,0,0);
                gearL.localRotation=Quaternion.Euler(0,0,790*value);
                gearR.localRotation=Quaternion.Euler(0,0,-790*value);
            }
        }

        public void Live(Wharf w,float time,float hour)
        {
            if(!wheel || source.Sluice)return;
            float amount=w.aperture;
            switch(source.type)
            {
                case Beacon:wheel.localRotation=Quaternion.Euler(0,time*29,0);break;
                case TidePump:wheel.localRotation=Quaternion.Euler(0,0,w.spin);break;
                case PierHead:wheel.localRotation=Quaternion.Euler(0,amount*195,0);break;
                case SailChest:wheel.localRotation=Quaternion.Euler(-64*amount,0,0);break;
                case PortWardrobe:
                    wheel.localRotation=Quaternion.Euler(0,79*amount,0);
                    pawl.localRotation=Quaternion.Euler(0,-79*amount,0);break;
                case PilotStove:
                case BeaconLamp:
                    if(wheel.gameObject.activeSelf==w.open)wheel.gameObject.SetActive(!w.open);
                    wheel.localScale=V(1,1+.134f*Sin(time*14)+.072f*Cos(time*21),1);
                    if(pawl)pawl.localRotation=Quaternion.Euler(0,18*Sin(time*2.73f),0);
                    break;
                case WatchClock:
                    wheel.localRotation=Quaternion.Euler(0,0,6*Sin(time*PI*2));
                    pawl.localRotation=Quaternion.Euler(0,0,-30*hour-52.14f);
                    auxiliary.localRotation=Quaternion.Euler(0,0,-360*hour+59.24f);
                    break;
                case HarborBell:
                    wheel.localRotation=Quaternion.Euler(24*Sin(time*9)*amount,0,0);
                    pawl.localRotation=Quaternion.Euler(-17*Sin(time*9+1.2f)*amount,0,0);break;
            }
        }
    }
}
