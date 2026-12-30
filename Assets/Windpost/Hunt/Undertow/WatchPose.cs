using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    // Metre-space WPM3 pivots. Sweep, warning, weak points and animation sample
    // the same stack of local transforms, including the shoulder and elbow.
    internal struct WatchPose
    {
        internal Vector3 hip,core,guard,head,left,right,elbow,blade,crest;
        internal Quaternion body,armL,armR,foreL,foreR;
        internal float brace,wind,swing,stun,breath,bell;
        internal static float Span(int k)=>Foes[k].kind==Fauna.Warden?.296f:Foes[k].kind==Fauna.Claw?.187f:.24f;
        internal static float Rest(int k)=>Foes[k].kind==Fauna.Claw?1.34f:1.64f;
        internal static float Phase(int k,QuayEnemy e)=>Clamp01(1-e.rush/Span(k));

        static Quaternion Joint(Vector3 idle,Vector3 ready,Vector3 strike,Vector3 stunned,
                                float tension,float swing,float stun)
        {
            return Quaternion.Euler(Vector3.Lerp(Vector3.Lerp(idle,Vector3.Lerp(ready,strike,swing),tension),stunned,stun));
        }

        internal static WatchPose Read(int k,QuayEnemy e,float attack=-1)
        {
            WatchPose p=default;
            float u=attack>=0?Clamp01(attack):e.rush>0?Phase(k,e):e.wind>0?0:1;
            float weight=attack>=0 || e.rush>0?1:e.hp<=0?0:e.wind>0?InverseLerp(Foes[k].prepare,.16f,e.wind):
                InverseLerp(Rest(k)-.47f,Rest(k)-.067f,e.recovery);
            p.brace=SmoothStep(0,1,weight);
            p.wind=p.brace*(1-u);
            p.swing=SmoothStep(0,1,u);
            p.stun=attack>=0?0:Clamp01(e.stun*4);
            p.breath=Sin(e.track);
            float pain=attack>=0?0:Clamp01(e.pain*4)*(1-p.brace);
            var recoil=e.impact.Turn(-e.yaw);
            var lean=Quaternion.Euler(-recoil.y*pain*12,0,recoil.x*pain*13);
            switch(Foes[k].kind)
            {
                case Fauna.Warden:p.Lock(e,lean);break;
                case Fauna.Claw:p.Pincers(lean);break;
                case Fauna.Veil:p.Tendrils(lean);break;
            }
            return p;
        }

        void Lock(QuayEnemy e,Quaternion lean)
        {
            float up=e.armor>0?1:0;
            hip=new Vector3(0,.723f+.009f*breath*(1-brace),0);
            body=lean*Joint(new Vector3(4*up+breath,10*up,0),new Vector3(-7,14,2),
                new Vector3(24.5f,-24,1),new Vector3(-17,4,-7),brace,swing,stun);
            armL=Joint(new Vector3(-12*up,7*up,-5),new Vector3(11,-19,-8),new Vector3(12,-47,0),
                new Vector3(-23,-23,-24),brace,swing,stun);
            foreL=Joint(default,new Vector3(4,2,-1),new Vector3(10,-22,0),
                new Vector3(13,-8,10),brace,swing,stun);
            armR=Joint(new Vector3(-11+breath*2,2,2),new Vector3(-111,-9,11),new Vector3(-8,-3,1),
                new Vector3(13,25,19),brace,swing,stun);
            foreR=Joint(default,new Vector3(-14,-7,7),new Vector3(-6,2,0),default,brace,swing,stun);

            // End a chopping stroke on the bank instead of burying the hook uphill.
            float rise=Clamp(e.web.y-e.pos.y,0,.47f);
            if(brace>0 && rise>.01f)armR*=Quaternion.Euler(-rise*51*brace*swing,0,0);
            core=hip+body*new Vector3(-.098f,.365f,.248f);
            head=hip+body*new Vector3(0,.65f,.008f);
            left=hip+body*(new Vector3(-.378f,.514f,0)+armL*new Vector3(-.086f,-.301f,.067f));
            guard=left+body*armL*foreL*new Vector3(.243f,.101f,.411f);
            elbow=hip+body*(new Vector3(.378f,.514f,0)+armR*new Vector3(.086f,-.301f,.067f));
            blade=elbow+body*armR*foreR*new Vector3(.063f,-.177f,.226f);
            right=blade+body*armR*foreR*new Vector3(-.016f,-.44f,.476f);
        }

        void Pincers(Quaternion lean)
        {
            hip=new Vector3(0,.208f+.009f*breath*(1-brace),0);
            body=lean*Joint(new Vector3(-1+breath*2,0,0),new Vector3(-8,0,0),new Vector3(7,0,0),
                new Vector3(-14,-4,12),brace,swing,stun);
            armL=Joint(new Vector3(-6+breath*5,0,0),new Vector3(-31,-21,-4),new Vector3(0,15,0),
                new Vector3(-14,-26,22),brace,swing,stun);
            armR=Joint(new Vector3(-6-breath*5,0,0),new Vector3(-29,21,3),new Vector3(0,-15,0),
                new Vector3(-2,21,-8),brace,swing,stun);
            core=hip+body*new Vector3(0,.135f,.053f);
            guard=hip+body*new Vector3(0,.239f,.118f);
            left=hip+body*(new Vector3(-.156f,-.001f,.104f)+armL*new Vector3(-.079f,.018f,.388f));
            right=hip+body*(new Vector3(.156f,-.001f,.104f)+armR*new Vector3(.079f,.018f,.388f));
        }

        void Tendrils(Quaternion lean)
        {
            bell=Lerp(.51f+.41f*breath,swing,brace);
            hip=new Vector3(0,.965f+.094f*breath*(1-brace)+.16f*wind-.21f*swing*brace-.27f*stun,0);
            body=lean*Quaternion.Euler(4*breath*(1-brace),0,stun*22);
            armR=Quaternion.Euler(Lerp(-36,12,bell),0,0);
            core=hip+body*new Vector3(0,-.056f,.141f);
            crest=hip+body*new Vector3(0,.089f,0);
            right=hip+body*(new Vector3(0,-.129f,.038f)+armR*new Vector3(-.052f,-.353f,.213f));
        }

        internal static Vector3 Place(QuayEnemy e,Vector3 point)=>e.pos+Quaternion.Euler(0,e.yaw,0)*point;
        internal static Vector3 Core(int k,QuayEnemy e)=>Place(e,Read(k,e).core);
        internal static Vector3 Shell(int k,QuayEnemy e)=>Place(e,Read(k,e).guard);
        internal static bool Weak(int k,QuayEnemy e,Vector3 hit)
        {
            if(e.armor>0)return false;
            float size=Foes[k].kind==Fauna.Warden?.235f:.19f;
            return (Core(k,e)-hit).sqrMagnitude<size*size;
        }
    }
}
