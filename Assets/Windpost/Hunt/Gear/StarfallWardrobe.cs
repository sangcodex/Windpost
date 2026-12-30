using System;

namespace Windpost
{
    // The index is already part of local saves, loadouts and both network directions.
    // Append entries. Do not recycle an index when a variant is retired.
    public readonly struct HunterLook
    {
        public readonly string CharacterId,SkinId,Prefab,Portrait,Traveller,Card;
        public readonly int DefaultSkin,Role,Weapon,Stage;

        internal HunterLook(string character,string skin,string prefab,int original,int role,int weapon,int stage=0)
        {
            CharacterId=character;
            SkinId=skin;
            Prefab=prefab;
            string model=System.IO.Path.GetFileName(prefab);
            bool native=original<StarfallWardrobe.LegacyCount;
            Portrait=native?null:"Starfall/Portraits/"+model;
            Traveller=(native?"Hunters/":"Hunters/Crew/")+model;
            Card="Hunt/CrewCards/"+model;
            DefaultSkin=original;
            Role=role;
            Weapon=weapon;
            Stage=stage;
        }
    }

    [Serializable,Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public sealed class StarfallWardrobe
    {
        public const int LegacyCount=5,Evelyn=5,Kael=6,Lyssia=7,MoonRose=8,Meteor=9,Drift=10,Strand=11;
        const int Adventure=(1<<Evelyn)|(1<<Kael);
        static readonly HunterLook[] Looks={
            new("aegis","aegis.silver","Models/Hunters/Aegis",0,0,0),
            new("kestrel","kestrel.feather","Models/Hunters/Kestrel",1,1,1),
            new("solstice","solstice.sky","Models/Hunters/Solstice",2,2,2),
            new("reef","reef.coral","Models/Hunters/Reef",3,3,3),
            new("rivet","rivet.brass","Models/Hunters/Rivet",4,4,4),
            new("evelyn","evelyn.tide","Starfall/Evelyn",Evelyn,3,HuntMoves.Twins,1),
            new("kael","kael.oath","Starfall/Kael",Kael,0,HuntMoves.Heavy,1),
            new("lyssia","lyssia.astral","Starfall/Lyssia",Lyssia,2,HuntMoves.Staff,10),
            new("evelyn","evelyn.moon-rose","Starfall/Rose",Evelyn,3,HuntMoves.Twins,2),
            new("kael","kael.meteor","Starfall/Meteor",Kael,0,HuntMoves.Heavy,6),
            new("evelyn","evelyn.drift","Starfall/Drift",Evelyn,3,HuntMoves.Twins),
            new("kael","kael.strand","Starfall/Strand",Kael,0,HuntMoves.Heavy)
        };

        public static int Count=>Looks.Length;
        public static bool Known(int index)=>(uint)index<Count;
        public static HunterLook Look(int index)=>Looks[index];
        public static int Starter(int owner)=>owner==Evelyn?Drift:owner==Kael?Strand:owner;

        // Ownership belongs to this voyage. A guest cannot import a different world's rewards.
        public int characters,skins;
        public bool inheritedAdventure;

        public StarfallWardrobe()=>Discover(0);

        public void Discover(int stage)
        {
            for(int i=0;i<Count;i++)
            {
                if(stage<Looks[i].Stage)continue;
                characters|=1<<Looks[i].DefaultSkin;
                skins|=1<<i;
            }
        }

        public bool Owns(int index)=>Known(index) && (characters&(1<<Looks[index].DefaultSkin))!=0 &&
                                     (skins&(1<<index))!=0;

        internal bool Valid(int stage,bool previous=false)
        {
            if((uint)stage>10)return false;
            int limit=previous?Drift:Count;
            int inherited=previous || inheritedAdventure?Adventure:0;
            int latest=0,firstMissing=int.MaxValue,owners=0,held=0;
            for(int i=0;i<limit;i++)
            {
                int bit=1<<i;
                int unlock=(inherited&bit)!=0?0:Looks[i].Stage;
                if((skins&bit)==0)
                {
                    if(unlock==0)return false;
                    // Edition four allowed gaps. Its migration fills them before saving.
                    if(!previous)firstMissing=Math.Min(firstMissing,unlock);
                    continue;
                }
                latest=Math.Max(latest,unlock);
                held|=bit;
                owners|=1<<Looks[i].DefaultSkin;
            }
            // Trials may jump ahead of their awards, but Discover grants an entire milestone.
            return latest<=stage && latest<firstMissing && characters==owners && skins==held;
        }

        internal int Initial(int index)
        {
            if(Owns(index))return index;
            var look=Look(index);
            int first=Starter(look.DefaultSkin);
            return Owns(first)?first:look.Role;
        }
    }
}
