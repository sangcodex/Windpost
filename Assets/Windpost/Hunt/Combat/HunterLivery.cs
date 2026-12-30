using UnityEngine;

namespace Windpost
{
    static class HunterLivery
    {
        static readonly string[] Styles={"Hunters/Aegis","Hunters/Kestrel","Hunters/Solstice",
                                         "Hunters/Reef","Hunters/Rivet"};

        public static Pose Create(Transform owner,int seat)=>
            new Pose(Art.Model(Styles[0],owner),Styles[0],seat*1.26f,false);

        internal static string Key(int appearance)=>StarfallWardrobe.Look(appearance).Traveller;

        // Lake uses a single skeleton for the entire party, including visiting players.
        internal static void Travel(Pose pose,int appearance)
        {
            pose.Dress(Key(appearance));
            pose.expedition?.Select(StarfallWardrobe.Look(appearance).Role);
        }

        // The independent art studio retains the original tall rigs.
        public static void Wear(Pose pose,int appearance)
        {
            if(appearance<Styles.Length)pose.Dress(Styles[appearance]);
            pose.expedition?.Select(appearance);
        }
    }

    // Curl the fingers progressively from the little finger, leaving the index free at the nock.
    sealed class HuntGlove
    {
        readonly Transform[] knuckles=new Transform[4],tips=new Transform[4];
        readonly Transform thumb;
        readonly float mirror;
        float last=-1;
        bool lastPinch;

        public HuntGlove(Pose pose,string side)
        {
            mirror=side=="R"?-1:1;
            for(int i=0;i<4;i++)
            {
                knuckles[i]=pose.Joint("Digit"+side+i);
                tips[i]=pose.Joint("Tip"+side+i);
            }
            thumb=pose.Joint("Thumb"+side);
        }

        public void Close(float amount,bool pinch=false)
        {
            if(last==amount && pinch==lastPinch)return;
            last=amount;lastPinch=pinch;
            float open=1-amount;
            for(int i=0;i<4;i++)
            {
                float flex=pinch && i>1?.53f:open;
                knuckles[i].localRotation=Quaternion.Euler((1.5f-i)*flex*6,0,mirror*flex*(26-2*i));
                tips[i].localRotation=Quaternion.Euler(0,0,mirror*flex*(78-5*i));
            }
            thumb.localRotation=Quaternion.Euler(17*open,0,-mirror*(pinch?8:21*open));
        }
    }
}
