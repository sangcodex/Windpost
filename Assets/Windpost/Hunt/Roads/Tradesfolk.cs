using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        readonly Transform[] hands=new Transform[Berths];
        internal Transform Utensil(int index)=>hands[index];
        internal Pose Tradesman(int index)=>partners[index];
        static Vector3 AtBench(int j)=>j switch
        {
            0=>V(-.037f,0,-.433f),1=>V(-.751f,0,-.377f),2=>V(.206f,0,-.364f),
            3=>V(-.275f,0,-.250f),4=>V(.029f,0,-.406f),_=>V(-.541f,0,-.265f)
        };

        static float SwingArm(int index,float t)
        {
            // The press rolls on an eccentric, so the return stroke has a
            // different alignment from the crank of the spinning wheel.
            float q;
            switch(index)
            {
                case 0:return -75-14*Valve(t);
                case 1:return -84-5*Sin(t*3.35f);
                case 2:q=Cos(t*5.379f);return -96.3f-8.05f*q-.4f*q*q;
                case 3:return -85-4*Cos(t*1.78f);
                case 4:return -68.35f-7.3f*Abs(Toll(t)/13.77f);
                default:return -71+6.2f*Balance(t)/9.36f;
            }
        }

        void Work(int j,Pose worker,float t,float dt)
        {
            AdjustStance(j,worker,t,dt);
            float age=t-Book.signedAt[j];
            float thank=(Book.sealedAt&(1<<j))==0?0:Field.Smooth(0,.32f,age)*Field.Smooth(2.48f,1.76f,age);
            float nod=thank*Sin(PI*InverseLerp(.21f,.81f,age));
            float pitch=11+.79f*Sin(3.18f*t+j);
            float yaw=-9+1.64f*Cos(2.41f*t-j);
            float attention=0;
            foreach(var h in S.players)
            {
                if(!h.active)continue;
                var p=worker.root.InverseTransformPoint(h.pos);
                if(p.z<.783f || p.z>4.32f || Abs(p.y)>.71f || Abs(p.x)>2)continue;
                float weight=Field.Smooth(4.06f,2.38f,p.z)*Field.Smooth(2,.9f,Abs(p.x));
                if(weight<=attention)continue;
                attention=weight;
                yaw=Lerp(-9,Clamp(Atan2(p.x,p.z)*Rad2Deg,-25,25),weight);
            }
            float see=Max(thank,attention*(.51f+.27f*Sin(t*2.28f+j)));
            worker.Turn("Head",Lerp(pitch,-3,see)+11*nod,yaw,-4+3*see);
        }
    }
}
