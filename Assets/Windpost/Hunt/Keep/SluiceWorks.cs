using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Transform upperGrille,waterNeedle,liftNeedle,relief,linking,clutch,ratchet,pulley;
        Vector3 lowerBase,upperBase;
        float lastRise=-1,lastTooth,lastWhirl=-1,rotor;
        int gearIndex=-1;
        Light chip;

        void SluiceWorks(Carving c)
        {
            var frame=Fit("Belfry/CellGate",inside,V(0,-4,-2.87f),180);
            sluice=Art.Find(frame,"Gate");
            upperGrille=Art.Find(frame,"Upper");
            lowerBase=sluice.localPosition;upperBase=upperGrille.localPosition;
            bars=Solid(inside,V(0,-2.75f,-2.87f),2.34f,2.5f,.406f);
            c.Block(V(0,-2.154f,-7.989f),7.713f,3.171f,.42f,Oak);
            Solid(inside,V(0,-2.226f,-7.785f),7.732f,3.532f,1.386f);
            for(int j=-8;j<=8;j++)
                c.Block(V(j*.446f,-2.267f,-7.697f),.429f,3.316f,.163f,Tar);
            for(int s=-1;s<=1;s+=2)
            {
                Solid(frame,V(s*1.465f,1.5f,0),.67f,3,.705f);
                float x=s*2.864f;
                var basePoint=V(x,-2.167f,-7.354f);
                var dial=Fit("Joinery/TideDial",inside,basePoint);
                var indicator=Art.Find(dial,"Needle");
                indicator.localRotation=Quaternion.Euler(0,0,-115);
                var tint=s<0?Glass:BrassEdge;
                var handle=V(x,-2.965f,-7.161f);
                c.Tube(handle-V(0,0,.476f),handle,.088f,Iron,12);
                c.Tube(handle-V(0,0,.097f),handle+V(0,0,.047f),.156f,tint,12);
                var gate=new Carving();
                gate.Ring(default,.466f,.037f,tint,true,16);
                for(int i=0;i<8;i++)
                {
                    var ray=V(Cos(PI*i*.25f),Sin(PI*i*.25f),0);
                    gate.Tube(ray*.142f,ray*.446f,.024f,s<0?Flag:BrassEdge,6);
                    var tip=ray*.463f;
                    gate.Tube(tip-V(0,0,.046f),tip+V(0,0,.052f),.055f,tint,7);
                }
                gate.Tube(V(0,.463f,.051f),V(0,.463f,.253f),.041f,Oak,8);
                gate.Tube(V(0,.463f,.231f),V(0,.463f,.261f),.052f,tint,8);
                var device=Bake(gate,inside,s<0?"Inlet valve":"Telegraph");
                device.localPosition=handle;
                if(s<0){waterNeedle=indicator;relief=device;}
                else {liftNeedle=indicator;linking=device;}
                c.Tube(handle-V(.563f*s,0,.124f),V(s*2.301f,-.269f,-7.285f),.086f,Iron,10);
                for(int i=0;i<6;i++)
                {
                    var p=V(s*2.301f,-2.891f+i*.494f,-7.285f);
                    c.Tube(p,p+Vector3.up*.082f,.121f,tint,10);
                }
                c.Block(V(s*1.469f,-3.946f,-6.43f),3.293f,.086f,.485f,s<0?Flag:Pine);
                c.Block(V(s*1.469f,-3.899f,-6.212f),3.297f,.014f,.044f,Ivory);
                Lamp(inside,basePoint+V(0,.511f,1.147f),s<0?Cool:Warm,2.381f,3.014f);
            }
            wheel=Gear(V(0,-2.52f,-7.318f),1.043f,24);
            pinion=Gear(V(1.481f,-2.52f,-7.318f),.5215f,12);
            var train=Fit("Joinery/LockTrain",inside,V(-1.443f,-2.128f,-7.301f),0,.981f);
            clutch=Art.Find(train,"Gear");ratchet=Art.Find(train,"Pinion");pulley=Art.Find(train,"Pulley");
            chip=Lamp(inside,V(.82f,-2.636f,-6.952f),Warm,0,1.771f);
        }

        void RaiseGrille(float f)
        {
            if(lastRise==f)return;
            lastRise=f;
            UpperDrive(f);
            float rise=Opening*f,until=1.2f*f;
            sluice.localPosition=lowerBase+Vector3.up*rise;
            upperGrille.localPosition=upperBase+Vector3.up*until;
            float bottom=Min(.013f+rise,1.218f+until),top=Max(1.27f+rise,2.503f+until);
            bars.center=V(0,-4+(bottom+top)*.5f,-2.87f);
            bars.size=V(2.34f,top-bottom,.406f);
        }

        void Machinery(float t,KeepState k)
        {
            var u=k.under;
            bool first=lastWhirl<0 || t-lastWhirl>1 || t<lastWhirl;
            float dt=first?1:t-lastWhirl;
            lastWhirl=t;
            float spin=k.drain*702+k.crank*72+117*u.opening;
            rotor=first?spin:MoveTowards(rotor,spin+360*Round((rotor-spin)/360),dt*348);
            if(Abs(rotor)>720)rotor=Repeat(rotor,360);
            wheel.localRotation=Quaternion.Euler(0,0,rotor);
            pinion.localRotation=Quaternion.Euler(0,0,15-rotor*2);
            clutch.localRotation=Quaternion.Euler(0,0,rotor*2);
            ratchet.localRotation=pulley.localRotation=Quaternion.Euler(0,0,-4*rotor);
            float level=InverseLerp(Underflow.Dry,Underflow.Full,Waterline);
            waterNeedle.localRotation=Quaternion.Euler(0,0,Lerp(-115,115,level));
            var w=g.Tides.Linked;
            float sea=w?.aperture??0;
            liftNeedle.localRotation=Quaternion.Euler(0,0,Lerp(-115,115,sea));
            float swing=1-SmoothStep(0,1,InverseLerp(0,.524f,t-u.turned));
            relief.localRotation=Quaternion.Euler(0,0,u.inlet?331*(1-swing):u.turned>0?331*swing:0);
            float switchTo=1-SmoothStep(0,1,InverseLerp(0,.36f,t-u.selected));
            if(w!=null && gearIndex!=w.id)gearIndex=w.id;
            linking.localRotation=Quaternion.Euler(0,0,sea*112+(gearIndex+1)*45-(u.selected>0?switchTo*45:0));
            var me=g.State.players[g.Local];
            var at=wheel.position+V(.92f,0,.253f);
            float notch=Floor(rotor/30);
            if(!first && notch!=lastTooth && (me.pos-at).sqrMagnitude<39)
            {
                LocalSound("build",at,.591f+Repeat(notch,.157f),.134f);
                g.Combat.Glint.Burst(at,HuntMoves.Tints[5],RoundToInt(2*g.Feedback),.483f,Impact.Steel);
                chip.intensity=g.Feedback*.772f;
            }
            else chip.intensity=MoveTowards(chip.intensity,0,dt*8.318f);
            lastTooth=notch;
        }
    }
}
