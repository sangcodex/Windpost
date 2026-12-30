using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class TideGlint
    {
        struct Print
        {
            public Vector3 spot,right,forward;
            public bool water;
            public float time,strength;
        }

        readonly Print[] prints=new Print[32];
        int nextPrint;

        public void Footfall(Vector3 spot,Vector3 forward,Vector3 normal,float force,bool water)
        {
            ref var p=ref prints[nextPrint];
            nextPrint=(nextPrint+1)%prints.Length;
            p=new Print{spot=spot,forward=forward,right=Vector3.Cross(normal,forward),
                time=water?.55f:3.15f,strength=force,water=water};
            if(water)Burst(spot,Tone(Engraving.Tide),6,.52f,Impact.Water);
        }

        void Footprints(float dt)
        {
            for(int i=0;i<prints.Length;i++)
            {
                ref var p=ref prints[i];
                if(p.time<=0)continue;
                p.time=Max(0,p.time-dt);
                if((p.spot-eye.position).sqrMagnitude>441)continue;
                if(p.water)
                {
                    float t=p.time/.55f;
                    Ring(p.spot,0,360,.076f+.29f*(1-t),.029f,Color.white,.61f*t,14);
                    continue;
                }
                float ink=p.strength*.52f*Pow(p.time/3.15f,.58f);
                var dye=new Color(.033f,.025f,.012f);
                var at=p.spot-p.forward*.027f;
                var heel=at-p.forward*.079f;
                var toe=p.spot+p.forward*.109f;
                var x=p.right*.069f;
                var gap=p.forward*.014f;
                Strip(heel-x*.82f,heel+x*.82f,at+x-gap,at-x-gap,dye,ink*.66f,ink);
                Strip(at-x*.72f,at+x*.72f,toe+x,toe-x,dye,ink,ink*.93f);
                Strip(toe-x,toe+x,toe+p.forward*.048f+x*.55f,toe+p.forward*.048f-x*.55f,dye,ink*.93f,ink*.45f);
                Strip(toe-x*.8f,toe+x*.8f,toe+x*.81f+gap*.52f,toe-x*.81f+gap*.52f,Fog,.16f*ink,.11f*ink);
            }
        }
    }
}
