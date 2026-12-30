using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Transform clapper,hourHand,minuteHand,tideHand,bronze;
        Vector3 underChart;
        int lastStrike=-1;
        const float Interval=1.09f;
        internal float Compass=>needle.localEulerAngles.y;
        internal float PinRise=>bronze.localPosition.y-underChart.y;
        internal Vector3 ClockAngles=>V(hourHand.localEulerAngles.z,minuteHand.localEulerAngles.z,tideHand.localEulerAngles.z);
        internal float Peal=>DeltaAngle(0,bell.localEulerAngles.x);

        void PrepareChimes()
        {
            var head=outerBell=Fit("Belfry/CrownBell",outside,V(0,14.26f,6));
            bell=Art.Find(head,"Yoke");clapper=Art.Find(bell,"Clapper");
            var clock=Fit("Belfry/TideClock",outside,V(0,8.36f,8.34f));
            hourHand=Art.Find(clock,"Hour");minuteHand=Art.Find(clock,"Minute");tideHand=Art.Find(clock,"Tide");
            var flag=new Carving();
            for(int n=0;n<15;n++)
            {
                float a=n/15f,b=(n+1)/15f;
                Vector3 A(float u,float y)=>V(2.93f*u,y*(1-u*.43f)-u*.25f,.136f*Sin(7.84f*u));
                for(int j=0;j<4;j++)
                {
                    float top=-j*.294f,baseY=top-.294f;
                    var dye=j==0 || j==3?BrassEdge:j==1?Red:Flag;
                    flag.Quad(A(a,baseY),A(b,baseY),A(b,top),A(a,top),dye);
                }
            }
            wind=Bake(flag,outside,"Salt flag",false);
            wind.localPosition=V(0,19.57f,6);
        }

        void PointNeedle(float t)
        {
            var s=g.State;
            var p=s.markOwner>=0?s.marker.Flat():g.Tides.Sealed?g.Tides.PoolMarker:new Vector2(8,25);
            float yaw=Atan2(p.x,p.y+6)*Rad2Deg;
            needle.localRotation=Quaternion.Euler(0,yaw+1.18f*Sin(t*1.04f),0);
            bronze.localPosition=underChart+Vector3.up*(s.stage>=10?.195f:0);
        }

        void ShowChimes(float t,Hunter me,bool within)
        {
            if(!g.Running)return;
            float hour=PortLedger.Clock(t);
            float phase=Repeat(hour,1);
            int round=FloorToInt(hour);
            hourHand.localRotation=Quaternion.Euler(0,0,30*Repeat(hour,12));
            minuteHand.localRotation=Quaternion.Euler(0,0,360*phase);
            tideHand.localRotation=Quaternion.Euler(0,0,110*Clamp(g.Tides.Ocean/TideGrid.High,-1,1));
            float elapsed=phase/.016f;
            int beats=round%24==0?7:round%6==0?3:1;
            int beat=Min(beats-1,FloorToInt(elapsed/Interval));
            int count=round*8+beat;
            float age=elapsed-beat*Interval;
            float feel=Exp(-age*.96f);
            float fall=feel*Sin(age*PI/Interval);
            var k=g.State.keep.watch;
            float draw=12.479f*SmoothStep(0,1,InverseLerp(WindUp,StrikeAt,DriveAge));
            float hit=k.Charge(t);
            if(hit>0)draw=hit*12.479f*Cos((t-k.stroke)*3.97f);
            float clash=hit*-17*Cos((t-k.stroke)*7.14f);
            bell.localRotation=Quaternion.Euler(Clamp(draw+10.43f*fall+1.33f*Sin(t*1.88f),-13,13),0,0);
            clapper.localRotation=Quaternion.Euler(Clamp(clash-16.38f*feel*Cos(age*PI/Interval),-17,17),0,0);
            upperBell.localRotation=bell.localRotation;
            upperClapper.localRotation=clapper.localRotation;
            if(count!=lastStrike)
            {
                if(age<.22f && lastStrike>=0)
                {
                    float gain=within?.266f:Clamp01(1-(me.pos.Flat()-new Vector2(0,1)).magnitude/64)*.655f;
                    if(gain>.048f)g.Sound("bell",beat==6?.659f:.757f,gain);
                }
                lastStrike=count;
            }
            Vector2 draft=g.Weather.Wind;
            wind.localRotation=Quaternion.Euler(0,Atan2(-draft.y,draft.x)*Rad2Deg,6*Cos(t*2.13f));
            wind.localScale=V(1,1,Lerp(.61f,2.28f,draft.magnitude*.53f)+.29f*Sin(t*7.23f));
        }
    }
}
