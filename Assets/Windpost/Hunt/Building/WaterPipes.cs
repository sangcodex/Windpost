using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Carving;

namespace Windpost
{
    sealed partial class WharfArt
    {
        float lastSpin,pressure;
        static readonly Color Jet=new Color(.43f,.84f,.94f);

        void Plumbing(Carving pipe,Field field)
        {
            if(outline)return;
            var cast=Color(0x217373,Paint);
            var low=Min(-.43f,field.Ground(source.Inlet)-height+.12f);
            var outlet=V(0,.15f,3.35f);
            // The mains run below the piles. Only the bent outlet rises above the surface.
            VRun(V(.751f,.184f,-.33f),V(.751f,-.31f,-.33f),V(0,-.31f,-1.72f),V(0,low,-1.72f));
            VRun(V(-.804f,.184f,.664f),V(-.804f,-.33f,.664f),V(0,-.36f,2.99f),V(0,.052f,2.99f));
            pipe.Tube(V(0,.052f,2.99f),V(0,.18f,3.115f),.128f,cast,10);
            pipe.Tube(V(0,.18f,3.115f),outlet,.128f,cast,10);
            pipe.Tube(outlet,outlet-Vector3.forward*.076f,.15f,bronze,10);
            pipe.Tube(outlet,outlet+Vector3.forward*.003f,.106f,iron,10);

            void VRun(Vector3 a,Vector3 b,Vector3 c,Vector3 d)
            {
                pipe.Tube(a,b,.112f,cast,10);
                pipe.Tube(b,c,.112f,cast,10);
                pipe.Tube(c,d,.112f,cast,10);
                pipe.Tube(b,b+Vector3.up*.11f,.137f,bronze,10);
                pipe.Tube(d,d+(c-d).normalized*.083f,.138f,bronze,10);
            }
        }

        public void Spill(Wharf w,TideGlint glint,float water,float t,float dt)
        {
            float turn=Abs(DeltaAngle(lastSpin,w.spin));
            lastSpin=w.spin;
            pressure=turn>.003f && w.open?1:MoveTowards(pressure,0,dt*3.72f);
            if(pressure<.01f)return;
            var from=w.Outlet.Up(height+.155f);
            var forward=w.Forward.Up(0);
            var side=w.Axis.Up(0);
            float fall=Max(0,from.y-water-.035f);
            float length=Min(.49f,.41f*Sqrt(fall))*pressure;
            Color foam=UnityEngine.Color.white;
            for(int k=-1;k<=1;k++)
            {
                Vector3 p=from+side*(k*.05f);
                for(int j=1;j<=8;j++)
                {
                    float u=j*.125f;
                    float wobble=Sin(t*24-13*u+k*4);
                    Vector3 q=from+side*(k*.05f+wobble*u*.026f)+forward*(length*u)
                        -Vector3.up*(fall*u*u+.018f*wobble);
                    glint.Line(p,q,.066f*pressure,k==0?foam:Jet,.62f+u*.16f);
                    p=q;
                }
            }
            var at=from+forward*length-Vector3.up*fall;
            float cycle=Repeat(t*2.48f,1);
            glint.Ring(at,0,360,.13f+.41f*cycle,.059f,foam,pressure*(1-cycle),20);
            glint.Ring(at,0,360,.148f,.043f,Jet,pressure,16);
        }
    }

    public sealed partial class HuntTides
    {
        void JetEffects(float dt)
        {
            var eye=game.Eye.transform.position;
            foreach(var w in State.works)
                if(w.type==Works.TidePump && (w.at.Up(w.Elevation)-eye).sqrMagnitude<864 &&
                    pieces.TryGetValue(w.id,out var item))
                    item.Spill(w,lines,Level(w.Outlet),game.State.time,dt);
        }
    }
}
