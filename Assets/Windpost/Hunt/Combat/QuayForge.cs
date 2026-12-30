using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.Carving;

namespace Windpost
{
    // Every grip is at the origin. Pole lengths, projectile launch and sweep share the +Y axis.
    internal static class QuayForge
    {
        static readonly Color32 Oak=Color(0x70422a,Timber), BrassRim=Color(0xf0b756,Brass),
            Leather=Color(0x593221,16), Jade=Color(0x106069,Paint), Bright=Color(0xe2f9f7,9),
            Steel=Color(0x728ca3,9), GlowEdge=Color(0xfee9b6,Glow), Patina=Color(0x2a918d,Brass);
        static Vector3 V(float x,float y,float z=0)=>new Vector3(x,y,z);
        static Vector3 Y(float y)=>V(0,y);
        internal static Transform Bake(Carving c,string title,Transform owner)=>
            Art.Surface(owner,c.Mesh(title),Art.Finish("Enamel"));

        static void Ring(Carving c,Vector3 origin,float radius,float tube,Color32 tone,int sides=16)
        {
            Vector3 prev=origin+V(radius,0);
            for(int j=1;j<=sides;j++)
            {
                float a=2*PI*j/sides;
                Vector3 p=origin+V(radius*Cos(a),radius*Sin(a));
                c.Tube(prev,p,tube,tone,6);
                prev=p;
            }
        }

        static readonly string[] Arms={"Tidearms/Gauge","Tidearms/Egret","Tidearms/Ephemeris",
                                       "Tidearms/Undertow","Tidearms/Keel","Tidearms/Breaker"};
        public static Transform Weapon(int w,Transform owner)=>Art.Model(Arms[w],owner);
        public static Transform Shield(Transform owner)=>Art.Model("Tidearms/SevenLamps",owner);
        public static Transform Arrow(Transform owner)=>Art.Model("Tidearms/Gannet",owner);

        public static Transform Dummy(Transform owner)
        {
            var c=new Carving();
            for(int s=-1;s<=1;s+=2)
            {
                c.Beam(V(-.32f,.05f,.327f*s),V(.32f,.05f,-.327f*s),.106f,.08f,Oak);
                c.Tube(V(0,.819f,.225f*s),V(0,.819f,.24f*s),.221f,Color(0xe0c088,Fabric),12);
                Ring(c,V(0,.819f,.247f*s),.135f,.021f,Color(0x9d412f,Paint));
                c.Tube(V(0,.819f,.242f*s),V(0,.819f,.252f*s),.054f,Jade);
            }
            c.Tube(Y(0),Y(1.418f),.089f,Oak);
            c.Tube(V(-.59f,.942f),V(.59f,.942f),.065f,Oak);
            for(int n=0;n<17;n++)c.Tube(Y(.457f+n*.042f),Y(.495f+n*.042f),.236f,Color(n%2==0?0xb67e42:0xdfb864,16),12);
            c.Tube(Y(1.16f),Y(1.39f),.171f,Color(0xb87c3b,Timber),10);
            c.Tube(Y(1.329f),Y(1.372f),.18f,Color(0xa1462f,Fabric),10);
            return Bake(c,"Salvaged hawser",owner);
        }
    }
}
