using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        sealed partial class Beast
        {
            readonly Transform body;
            readonly Vector3 origin;
            float lastGait,stride,dustTime;

            void Creep(float gait)
            {
                for(int j=0;j<legs.Length;j++)
                {
                    if(!legs[j])continue;
                    float phase=gait+(j/2+j%2)*PI+j*.32f;
                    legs[j].localRotation=Quaternion.Euler(0,14*Sin(phase),
                        (j%2==0?-1:1)*(11*Max(0,Cos(phase))-3));
                }
            }

            void LocalPose(QuayEnemy e,TideGlint fx,float dt,float t,float wind,float slam,float weakness)
            {
                float gait=e.gait;
                stride=MoveTowards(stride,lastGait!=gait?1:0,dt*9);
                lastGait=gait;
                switch(Foes[id].kind)
                {
                    case Fauna.Boar:
                        float charge=e.rush>0?1:0;
                        float walk=Sin(gait)*stride;
                        float stamp=wind*Max(0,Sin(23*t));
                        body.localPosition=origin+Vector3.up*(.034f*Abs(walk)-.065f*wind-.033f*weakness);
                        rig.Turn("Body",wind*5+2*walk,1.8f*Cos(gait),2*walk+weakness*11);
                        rig.Turn("Head",wind*22+12*charge-13*slam+4*Sin(t*2)+14*weakness,3*Cos(t));
                        rig.Turn("Jaw",11*wind+6*charge);
                        rig.Turn("EarR",27*charge+5*Sin(t*3));
                        rig.Turn("EarL",21*charge+4*Cos(t*3));
                        rig.Turn("ForeL",23*walk);
                        rig.Turn("ForeR",-23*walk+22*stamp);
                        rig.Turn("HindL",-21*walk);
                        rig.Turn("HindR",21*walk);
                        rig.Turn("WristL",Min(0,walk)*18);
                        rig.Turn("WristR",Min(0,-walk)*18-41*stamp);
                        rig.Turn("Tail",0,18*Sin(t*4));
                        if((e.rush>0 || stamp>.6f) && (dustTime-=dt)<=0)
                        {
                            dustTime=.088f;
                            fx.Burst(e.pos-root.forward*(charge*.68f),new Color(.77f,.57f,.36f),4,.61f,Impact.Sand);
                        }
                        break;
                    case Fauna.Weaver:
                        Creep(gait);
                        body.localPosition=origin+Vector3.up*(.05f*wind+.007f*Sin(t*3));
                        rig.Turn("Body",-7*wind+9*slam,4*Sin(gait),6*weakness);
                        rig.Turn("Head",-17*wind+14*slam,4*Sin(t*2));
                        rig.Turn("Jaw",24*wind+4*Sin(t*5));
                        break;
                    case Fauna.Jelly:
                        float rebound=Abs(Sin(gait))*stride;
                        float squeeze=.18f*wind+.086f*Sin(t*4+id)-.15f*rebound+.146f*slam;
                        body.localScale=new Vector3(1+squeeze*.64f,1-squeeze,1+squeeze*.64f);
                        body.localPosition=origin+Vector3.up*(.07f*rebound);
                        rig.Turn("Sprout",7*Sin(t*4)+wind*24,0,21*Cos(t*3));
                        rig.Turn("Body",6*wind-7*slam,0,3*Sin(t*4+id));
                        break;
                }
            }
        }
    }
}
