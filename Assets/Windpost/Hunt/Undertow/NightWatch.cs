using System;
using UnityEngine;

namespace Windpost
{
    [Serializable]
    public sealed class HarborStamp
    {
        public int tools,credit,beats,weapon,series;
        public float left;

        internal bool Valid=>(uint)tools<(1u<<HuntMoves.Length.Length) && (uint)credit<=7 &&
            (uint)beats<3 && (uint)weapon<HuntMoves.Length.Length && left>=0 && left<5;
        internal bool Signed(int w)=>(tools&(1<<w))!=0;
    }

    // Guests see the same watch, but have to ring in to participate.
    // Resting animals have no combat HP, target lock or projectile interception.
    [Serializable]
    public sealed class NightWatch
    {
        internal const int First=7, Last=9;
        internal static bool Visitor(int k)=>k>=First && k<=Last;
        internal static Vector2 Lamp=>new Vector2(-5.62f,-18.78f);

        public bool open;
        public int keepers,lead,verse,tours,crew;
        public float pause,leave;
        public HarborStamp[] stamps={new HarborStamp(),new HarborStamp()};

        internal int Singer=>First+(lead+verse)%3;
        internal bool Awake=>keepers!=0;
        internal bool Playing=>Awake && pause<=0;
        internal bool Joined(int i)=>(keepers&(1<<i))!=0;
        internal bool Visible(int k)=>open && pause<=0 && (!Awake || Singer==k);
        internal bool Valid=>stamps?.Length==2 && stamps[0]!=null && stamps[1]!=null && stamps[0].Valid &&
            stamps[1].Valid && (uint)lead<3 && (uint)verse<3 && (uint)keepers<=3 &&
            (crew&~keepers)==0 && (!Awake || open && Joined(0)) &&
            (Awake || verse==0 && leave==0) && (uint)tours<=1000000 && leave>=0 && leave<=5 &&
            pause>=0 && pause<=(Awake?1.5f:18);
    }
}
