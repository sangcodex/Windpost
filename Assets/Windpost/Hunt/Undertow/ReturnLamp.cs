using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Carving;

namespace Windpost
{
    // The watch keeper repurposed the comb from a tide gauge as seven chimes.
    internal static class ReturnLamp
    {
        static Vector3 V(float x,float y,float z=0)=>new Vector3(x,y,z);

        internal static Transform Raise(Transform parent,out Transform lantern)
        {
            var stone=Color(0x566473,Stone);
            var oak=Color(0x784334,Timber);
            var bronze=Color(0xc88746,Brass);
            var rim=Color(0xf0bc59,Brass);
            var green=Color(0x197a77,Brass);
            var bright=Color(0xffc054,Glow);
            var band=Color(0x3b3142,16);
            var beam=new Carving();
            beam.Tube(V(0,-.29f),V(0,.116f),.345f,stone,9);
            beam.Tube(V(0,.104f),V(0,.171f),.282f,band,10);
            beam.Tube(V(0,.157f),V(0,.214f),.272f,bronze,10);
            beam.Tube(V(0,.18f),V(0,.667f),.097f,oak);
            for(int i=0;i<4;i++)
                beam.Tube(V(0,.276f+i*.031f),V(0,.301f+i*.031f),.113f,i==2?green:rim,10);
            for(int sign=-1;sign<=1;sign+=2)
            {
                beam.Beam(V(0,.42f),V(.253f*sign,.727f),.097f,.098f,oak);
                beam.Beam(V(.254f*sign,.692f),V(.254f*sign,1.12f),.057f,.12f,green);
                beam.Tube(V(.254f*sign,.753f),V(.254f*sign,.799f),.074f,bronze);
                beam.Tube(V(.218f*sign,1.017f),V(.305f*sign,1.017f),.051f,rim);
                beam.Tube(V(.255f*sign,1.146f),V(.255f*sign,1.207f),.03f,rim);
            }
            beam.Beam(V(-.322f,1.124f),V(.322f,1.124f),.183f,.062f,bronze);
            beam.Beam(V(-.235f,1.172f),V(.235f,1.172f),.147f,.074f,green);
            for(int i=-3;i<=3;i++)
            {
                float x=.069f*i,y=.429f+.044f*Abs(i);
                beam.Tube(V(x,.692f,.087f),V(x,y,.087f),.008f,band,5);
                beam.Tube(V(x,y+.036f,.088f),V(x,y-.048f,.087f),.023f,bronze,6);
                beam.Tube(V(x,y-.041f,.087f),V(x,y-.063f,.087f),.025f,bright,6);
            }
            beam.Beam(V(-.246f,.709f,.075f),V(.246f,.709f,.075f),.113f,.053f,green);
            var root=QuayForge.Bake(beam,"Seven chimes",parent);

            var bell=new Carving();
            bell.Tube(V(0,.05f),V(0,-.09f),.034f,bronze);
            bell.Tube(V(0,-.05f),V(0,-.194f),.11f,green,10);
            bell.Tube(V(0,-.107f),V(0,-.131f),.119f,rim,10);
            bell.Tube(V(0,-.172f),V(0,-.207f),.138f,bronze,10);
            bell.Tube(V(0,-.187f),V(0,-.245f),.052f,bright);
            for(int j=0;j<7;j++)
            {
                float a=2*PI*j/7;
                bell.Tube(V(.107f*Sin(a),-.067f,.107f*Cos(a)),
                    V(.107f*Sin(a),-.163f,.107f*Cos(a)),.013f,bright,6);
            }
            lantern=QuayForge.Bake(bell,"Rocking bronze",root);
            lantern.localPosition=V(0,1.035f);
            root.localRotation=Quaternion.Euler(0,21,0);
            return root;
        }
    }
}
