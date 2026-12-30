using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    [Serializable]
    public struct RoomMove
    {
        public int command,slot,revision;
        public Setting where;
        public bool Safe=>(uint)command<=2 && (uint)slot<RoomPlan.Count && revision>=0 && where.Safe;
    }

    // Decimal centimetres give both players the same centre after saving.
    [Serializable]
    public struct Setting
    {
        public int x,z,yaw;
        public Setting(int x,int z,int yaw=0){this.x=x;this.z=z;this.yaw=yaw;}
        public Vector2 Center=>new Vector2(x*.01f,z*.01f);
        internal bool Safe=>x>=-2000 && x<=2000 && z>=-2000 && z<=2000 && (uint)yaw<360 && yaw%15==0;
        internal bool Same(in Setting other)=>x==other.x && z==other.z && yaw==other.yaw;
        internal Vector2 Local(Vector2 p)=>(p-Center).Turn(-yaw);
        internal Vector2 At(float across,float forward)=>Center+new Vector2(across,forward).Turn(yaw);
    }

    [Serializable,Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public struct RoomPlan
    {
        public const int Count=10;
        public int revision;
        public Setting[] items;
        internal Setting Get(int slot)=>items?.Length==Count?items[slot]:Pieces[slot].start;
        internal void Put(int which,Setting p)
        {
            if(items?.Length!=Count)
            {
                items=new Setting[Count];
                for(int i=0;i<Count;i++)items[i]=Pieces[i].start;
            }
            items[which]=p;
            revision=revision==int.MaxValue?1:revision+1;
        }

        internal bool Valid()
        {
            if(revision==0)return items==null || items.Length==0;
            if(revision<0 || items?.Length!=Count)return false;
            for(int i=0;i<Count;i++)
            {
                if(!items[i].Safe)return false;
                var a=new Extent(i,items[i]);
                if(!a.Inside)return false;
                for(int j=0;j<i;j++)if(a.Over(new Extent(j,items[j])))return false;
            }
            return true;
        }

        internal readonly struct Furniture
        {
            public readonly string asset;
            public readonly Vector2 half;
            public readonly float height,scale;
            public readonly Setting start;
            public Furniture(string model,Setting home,float w,float d,float h,float scale=1)
            {
                asset=model;start=home;
                half=new Vector2(w,d)*.5f;
                height=h;
                this.scale=scale;
            }
        }

        // Sizes below are in level space after the scale in the last column.
        internal static readonly Furniture[] Pieces={
            new("Cherry",new Setting(611,-14),1.286f,2.188f,1.18f),
            new("Writing",new Setting(1025,-22),.938f,2.312f,1.34f,.9f),
            new("Tripod",new Setting(594,157),.666f,.666f,.964f,.9f),
            new("Cupboard",new Setting(642,-275),1.891f,.735f,2.231f,.864f),
            new("Library",new Setting(987,-275),1.891f,.735f,2.231f,.864f),
            new("Hearth/CabinSettle",new Setting(935,819,180),1.824f,.716f,1.026f),
            new("Hearth/PortWardrobe",new Setting(1040,223,270),1.389f,.847f,2.036f),
            new("Hearth/SailChest",new Setting(1031,387,270),1.029f,.699f,.652f),
            new("Hearth/TideGlobe",new Setting(609,379),1.122f,1.117f,1.618f,.94f),
            new("Chambers/FerryMirror",new Setting(1038,583,270),1.751f,.806f,1.962f)
        };

        internal readonly struct Extent
        {
            public readonly Vector2 center,right,front,half;
            public Extent(int i,in Setting p)
            {
                right=Vector2.right.Turn(p.yaw);
                front=Vector2.up.Turn(p.yaw);
                var margin=i switch
                {
                    0=>new Vector2(.456f,0),  // house shoes
                    5=>new Vector2(0,.452f),  // room for knees
                    6=>new Vector2(0,.538f),  // open wardrobe
                    _=>Vector2.zero
                };
                half=Pieces[i].half+margin*.5f;
                center=p.Center+(right*margin.x+front*margin.y)*.5f;
            }
            public bool Inside
            {
                get
                {
                    float dx=Abs(right.x)*half.x+Abs(front.x)*half.y;
                    float dz=Abs(right.y)*half.x+Abs(front.y)*half.y;
                    return center.x-dx>=5.36f && center.x+dx<=10.86f &&
                        center.y-dz>=-3.736f && center.y+dz<=8.63f;
                }
            }
            float Reach(Vector2 d)=>half.x*Abs(Vector2.Dot(right,d))+half.y*Abs(Vector2.Dot(front,d));
            bool Apart(Vector2 d,in Extent b)=>Abs(Vector2.Dot(center-b.center,d))>Reach(d)+b.Reach(d)+.017f;
            public bool Over(in Extent b)=>!Apart(right,b) && !Apart(front,b) && !Apart(b.right,b) && !Apart(b.front,b);
            public float Gap(Vector2 p)=>Footprint.BoxDistance(new Vector2(
                Vector2.Dot(p-center,right),Vector2.Dot(p-center,front)),half);
        }
    }
}
