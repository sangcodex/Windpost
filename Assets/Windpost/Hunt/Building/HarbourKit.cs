using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    // Stable numbers for both player archives and network orders. Keep the original first twelve.
    public enum Works
    {
        Dam, Gate, Pier, Walk, Weir, Stone, Rail, Lantern,
        Shelter, Wall, Arch, Bench, OakFloor, StoneFloor, OakPillar, OakStair,
        OakPanel, OakWindow, OakDoor, StonePanel, StoneWindow, StoneDoor, OakRail, Gable,
        SquareTower, RoundTower, Battlement, Drawbridge, ChainGate, CausewayBeam, TidePump, Beacon,
        PierHead, LampChair, StraitTable, TidemarkBed, SailChest, BeaconLamp, PantryHutch, WatchClock,
        FishBooth, KilnBench, RegistryShelf, PilotStove, PortWardrobe, ChartEasel, HarborBell, WatchArmor
    }

    readonly struct HarbourPart
    {
        public readonly int cost;
        public readonly Vector2 half;
        public readonly float height;
        public readonly string key;

        public HarbourPart(int wood,float width,float y,float depth,string model=null)
        {
            cost=wood;
            half=new Vector2(width,depth)*.5f;
            height=y;
            key=model;
        }
    }

    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public sealed partial class Wharf
    {
        // Datum is the actual ground-floor elevation in centimetres; zero requests a site survey.
        public int datum,tier,wear;
        public bool reverse;
        internal const int Pages=6,KitSize=Pages*8,Stories=4;
        internal const float Rise=3,Unit=4;
        internal const int Service=6;
        internal static bool Known(Works type)=>(uint)type<KitSize;
        internal bool Panel=>type>=OakPanel && type<=StoneDoor;
        internal bool Rim=>Panel || type==OakRail;
        internal bool Door=>type==OakDoor || type==StoneDoor;
        internal bool Sluice=>type==Gate || type==ChainGate;
        internal bool Marina=>type==Pier || type==PierHead;
        internal bool SameBerth(Wharf other)=>at==other.at && yaw==other.yaw;
        internal bool Hinged=>Door || Sluice || type==Drawbridge;
        internal bool Platform=>type==OakFloor || type==StoneFloor;
        internal bool Tower=>type==SquareTower || type==RoundTower || type==Battlement;
        internal bool Modular=>type>=OakFloor && type!=ChainGate;
        internal bool Appliance=>type>=LampChair || type==TidePump;
        internal bool Stilted=>Platform || Tower || type==CausewayBeam || type==Drawbridge || type==Beacon || type==PierHead;
        internal bool Decking=>Platform || type==PierHead || type==CausewayBeam;
        internal bool NeedsDeck=>Rim || type==OakPillar || type==OakStair;
        internal bool CanRise=>NeedsDeck || Appliance || Platform || type==Gable;
        internal bool Serviceable=>wear>0;
        internal static float EfficiencyAt(int wear)=>1-.061f*wear;
        internal float Efficiency=>EfficiencyAt(wear);
        internal void Strain(){wear=Min(Service,wear+1);}
        internal Vector2 Inlet=>at-Forward*1.72f;
        internal Vector2 Outlet=>at+Forward*3.35f;
        public float spin;
        internal bool Lively=>type==WatchClock || type==BeaconLamp || type==PilotStove || type==Beacon ||
            type==TidePump || type==PierHead || type==SailChest || type==PortWardrobe || type==HarborBell;
        internal float Elevation=>datum*.01f+tier*Rise;
        internal HarbourPart Part=>Parts[(int)type];
        public Vector2 Half=>Part.half;
        public int Cost=>Part.cost;

        static readonly HarbourPart[] Parts=
        {
            new(4,4,.83f,.66f), new(7,4,2.68f,.66f), new(8,1.9f,.16f,4), new(3,4,.2f,1.7f),
            new(2,4,.08f,.66f), new(3,2,.27f,2), new(2,4,.87f,.26f), new(1,.42f,2.4f,.42f),
            new(12,4,3.27f,4), new(6,4,3,.86f), new(5,4,3.17f,.92f), new(2,2,.93f,.68f),
            new(3,4,.16f,4,"Shipwright/OakFloor"),
            new(4,4,.16f,4,"Shipwright/StoneFloor"),
            new(1,.25f,3,.25f,"Shipwright/OakPillar"),
            new(4,1.92f,4.06f,4,"Shipwright/OakStair"),
            new(2,4,3,.20f,"Shipwright/OakPanel"),
            new(2,4,3,.20f,"Shipwright/OakWindow"),
            new(3,4,3,.20f,"Shipwright/OakDoor"),
            new(3,4,3,.20f,"Shipwright/StonePanel"),
            new(3,4,3,.20f,"Shipwright/StoneWindow"),
            new(4,4,3,.20f,"Shipwright/StoneDoor"),
            new(1,4,1,.16f,"Shipwright/OakRail"),
            new(4,4,1.73f,4,"Shipwright/Gable"),
            new(14,4,3.93f,4,"Shipwright/SquareTower"),
            new(16,4,3.93f,4,"Shipwright/RoundTower"),
            new(9,4,3.93f,4,"Shipwright/Battlement"),
            new(9,4,5.06f,4,"Breakwater/Drawbridge"),
            new(10,4,4.51f,.82f,"Breakwater/ChainGate"),
            new(4,4,1.12f,4,"Breakwater/CausewayBeam"),
            new(6,2,2,2,"Breakwater/TidePump"),
            new(16,4,6,4,"Breakwater/Beacon"),
            new(9,4,1.12f,4,"Breakwater/PierHead"),
            new(1,.58f,1.16f,.55f,"Hearth/LampChair"),
            new(2,2.45f,.86f,1.12f,"Hearth/StraitTable"),
            new(4,1.29f,1.33f,2.14f,"Hearth/TidemarkBed"),
            new(3,1.02f,.65f,.69f,"Hearth/SailChest"),
            new(1,.37f,.72f,.36f,"Hearth/BeaconLamp"),
            new(2,1.58f,1.91f,.69f,"Hearth/PantryHutch"),
            new(3,.96f,2.38f,.64f,"Hearth/WatchClock"),
            new(6,2.83f,2.65f,2.05f,"Seafolk/FishBooth"),
            new(5,1.66f,1.44f,.89f,"Hearth/KilnBench"),
            new(2,1.78f,2.16f,.65f,"Hearth/RegistryShelf"),
            new(4,1.52f,1.46f,.86f,"Hearth/PilotStove"),
            new(3,1.38f,2.03f,.83f,"Hearth/PortWardrobe"),
            new(2,1.89f,1.85f,.77f,"Hearth/ChartEasel"),
            new(5,2.08f,2.09f,1.34f,"Hearth/HarborBell"),
            new(2,.97f,1.96f,.64f,"Hearth/WatchArmor")
        };

        internal bool Safe => Known(type) && at.sqrMagnitude<14000 && (uint)dye<4 && lift>=-2 && lift<=3 &&
            (uint)yaw<360 && aperture>=0 && aperture<=1 && growth>=0 && growth<=1 && (!stocked || Marina) &&
            netDelay>=0 && netDelay<=14 && (netDelay==0 || Marina) &&
            (uint)tier<Stories && (tier==0 || CanRise) && (uint)wear<=Service && spin>=0 && spin<=360 &&
            (notch==0 || Sluice && open && (uint)notch<=2) &&
            (Modular?datum>=30 && datum<=850:datum==0) && (!onDeck || Modular && (CanRise || Appliance));
        internal bool SameModel(Wharf w)=>w!=null && type==w.type && at==w.at && yaw==w.yaw && lift==w.lift &&
            dye==w.dye && tier==w.tier && datum==w.datum;

        internal Wharf Copy(Wharf blank=null)
        {
            var w=blank??new Wharf();
            w.at=at;w.yaw=yaw;w.type=type;w.dye=dye;w.lift=lift;
            w.datum=datum;w.tier=tier;w.onDeck=onDeck;
            w.id=0;
            w.open=w.stocked=w.reverse=false;
            w.spin=w.aperture=w.growth=w.lastUse=w.netDelay=0;
            w.wear=w.notch=0;
            return w;
        }

        internal void Transfer(Wharf w)
        {
            stocked=w.stocked;
            growth=w.growth;
            netDelay=w.netDelay;
            wear=w.wear;
            if(at!=w.at || yaw!=w.yaw || lift!=w.lift || datum!=w.datum || tier!=w.tier)return;
            reverse=w.reverse;
            open=w.open;
            notch=w.notch;
            aperture=w.aperture;
            lastUse=w.lastUse;
            spin=w.spin;
        }

        internal bool SupportsHeight(Wharf other)=>Abs(Elevation-other.Elevation)<.0051f;
        internal Vector2 Corner(int x,int z)=>at+Axis*(Half.x*x)+Forward*(Half.y*z);
    }
}
