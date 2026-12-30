using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    [Serializable]
    public struct ShopRounds
    {
        public Vector3 south,north;
        public int held;
        internal const float Cycle=6.04f;
        internal float Time(int j)=>j<3?south[j]:north[j-3];
        internal void Set(int j,float time)
        {
            if(j<3)south[j]=time;else north[j-3]=time;
        }
        internal void Begin(int j)
        {
            if(Time(j)==0)Set(j,.001f);
        }
        internal bool Valid(int stamps)
        {
            if((held&stamps)!=held)return false;
            for(int i=0;i<6;i++)
            {
                float value=Time(i);
                if(!(value>=0 && value<Cycle) || value>0 && (stamps&(1<<i))==0)return false;
            }
            return true;
        }
    }

    internal sealed partial class Roadstead
    {
        readonly Vector3[] call=new Vector3[Berths];
        static float Outbound(float t)=>Min(t,ShopRounds.Cycle-t);
        static float BackAway(float t)=>Field.Smooth(.29f,1.03f,Outbound(t));
        static float Aside(float t)=>Field.Smooth(1.04f,2.093f,Outbound(t));

        Vector3 StepFromBench(int j,float age)
        {
            Vector3 p=AtBench(j);
            p.z=Lerp(p.z,-.55f,BackAway(age));
            return Vector3.Lerp(p,call[j],Aside(age));
        }

        void PlaceClerk(int j,float age)
        {
            var t=partners[j].root;
            var p=StepFromBench(j,age);
            if(t.localPosition!=p)t.localPosition=p;
            bool holding=BackAway(age)<.003f;
            if(hands[j].gameObject.activeSelf!=holding)hands[j].gameObject.SetActive(holding);
        }

        // A late arrival can stand behind the counter. Pause before a step,
        // and include the pause in the world snapshot sent to both visitors.
        void ShopVisits(float dt)
        {
            ref var rounds=ref Book.rounds;
            rounds.held=0;
            for(int j=0;j<Berths;j++)
            {
                float time=rounds.Time(j);
                if(time>0)
                {
                    float next=time+dt;
                    if(next>=ShopRounds.Cycle)next=0;
                    var from=StepFromBench(j,time);
                    var to=StepFromBench(j,next);
                    if(from!=to)
                    {
                        var at=booths[j].root.TransformPoint(to);
                        var before=booths[j].root.TransformPoint(from);
                        foreach(var h in S.players)
                        {
                            if(!h.active)continue;
                            float distance=(h.pos-at).sqrMagnitude;
                            if(distance>=.309f || distance>=(h.pos-before).sqrMagnitude)continue;
                            next=time;
                            rounds.held|=1<<j;
                            break;
                        }
                    }
                    rounds.Set(j,next);
                    time=next;
                }
                PlaceClerk(j,time);
            }
        }

        void AdjustStance(int j,Pose worker,float t,float dt)
        {
            float age=Book.rounds.Time(j);
            float back=BackAway(age);
            float move=Aside(age);
            float rest=Field.Smooth(.42f,.976f,back);
            float speed=(Book.rounds.held&(1<<j))!=0?0:Max(1.19f*back*(1-back),3.89f*move*(1-move));
            worker.Person(t,dt,speed);
            float wave=Field.Smooth(2.094f,2.49f,Outbound(age));
            if(move>.97f)
            {
                var arm=worker.Joint("ArmR");
                var elbow=worker.Joint("ElbowR");
                float settle=Field.Smooth(1.956f,2.186f,Outbound(age));
                arm.localRotation=Quaternion.Slerp(arm.localRotation,Quaternion.Euler(-25,0,-8),settle);
                elbow.localRotation=Quaternion.Slerp(elbow.localRotation,Quaternion.Euler(-22,0,0),settle);
            }
            if(wave>0)
            {
                var fore=worker.Joint("ElbowL");
                var shoulder=worker.Joint("ArmL");
                shoulder.localRotation=Quaternion.Slerp(shoulder.localRotation,Quaternion.Euler(-24,0,88),wave);
                fore.localRotation=Quaternion.Slerp(fore.localRotation,Quaternion.Euler(-20,15,45+14*Sin(t*8)),wave);
            }
            if(rest>=1)return;
            var body=worker.Joint("Body");
            body.localPosition=Vector3.Lerp(V(0,.58f,0),body.localPosition,rest);
            void Set(string name,float x,float y=0,float z=0)
            {
                var part=worker.Joint(name);
                part.localRotation=Quaternion.Slerp(Quaternion.Euler(x,y,z),part.localRotation,rest);
            }
            Set("Body",0);
            Set("Spine",0);
            Set("ArmL",j==5?-8:-56,0,j==5?17:3);
            Set("ElbowL",j==5?-2:-29);
            Set("HandL",0,6);
            Set("ArmR",SwingArm(j,t));
            Set("ElbowR",-14);
            Set("HandR",32);
        }
    }
}
