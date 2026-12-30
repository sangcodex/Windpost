using System;
using System.IO;
using UnityEngine;

namespace Windpost
{
    [Serializable]
    public sealed partial class Hunter
    {
        public bool active, boat, ground, echo, tide, recorded,stowed,swimming,scrambling;
        public int role, appearance, weapon, level=1, fish, ore=2, noticeId, runeId, supplies=3;
        public string notice;
        public Vector3 pos, runePoint;
        public Voice voice;
        public MoorLine rope;
        public float yaw=180, hp=100, speed, vertical, revive, slide, hands, wet, cooldown;
        public int effect,waveMask;
        public HuntGear gear=new HuntGear();
        public static Hunter Start(int role,int seat,int appearance=-1,int weapon=-1) => new Hunter {
            role=role,appearance=appearance<0?role:appearance,weapon=weapon<0?role:weapon,
            active=true,pos=new Vector3(seat*1.3f,1.26f,16)
        };
        internal bool Valid() =>
            (uint)role<5 && StarfallWardrobe.Known(appearance) && (uint)weapon<6 && level>=1 && level<=5 &&
            gear!=null && gear.Valid() && RestValid && (uint)voice<=(uint)Voice.Whistle && rope.Valid && pole.Valid &&
            basket.Valid(fish) &&
            (uint)ore<=HuntState.MaxStock && (uint)fish<=HuntState.MaxStock && (uint)supplies<=HuntState.MaxStock &&
            pos.sqrMagnitude<250000 && (pos.y>100?Roadstead.Mainland(pos.Flat()):Roadstead.InBounds(pos.Flat())) &&
            (pos.y>=-6 && pos.y<=64 || pos.y>=405 && pos.y<465) &&
            Mathf.Abs(yaw)<1e8f && hp>=0 && hp<=100 && speed>=0 && speed<100 && Mathf.Abs(vertical)<100 &&
            revive>=0 && revive<=11 && slide>=0 && slide<=2 && (uint)gesture<=(uint)Chore.Share &&
            hands>=0 && hands<30 && wet>=0 && wet<=6 &&
            cooldown>=0 && cooldown<=30 && runePoint.sqrMagnitude<250000 && (notice==null || notice.Length<=128);
    }

    [Serializable]
    public struct HuntInput
    {
        public Vector2 move;
        public float yaw,elevation;
        public int suspension;
        public bool guardTap,execute,freeAim,sighting,sheltered;
        public bool attack,held,release,block,skill,dodge,jump,switchWeapon,interact,sprint,stroll,sheathe;
        public bool echo,tide,cable,share,heal,mark,cast,net;
        public bool trade;
        public int bill,kind;
        public WorksInput works;
        public ChartStroke stroke;
        public RoomMove room;
        public GearOrder gear;
        public void ClearEdges()
        {
            this=new HuntInput {move=move,yaw=yaw,elevation=elevation,suspension=suspension,
                sheltered=sheltered,held=held,block=block,sprint=sprint,stroll=stroll,freeAim=freeAim,sighting=sighting};
        }
        public bool Edge => attack||release||skill||dodge||guardTap||execute||jump||switchWeapon||interact||
                            echo||tide||cable||share||heal||mark||cast||net||trade||sheathe||stroke.set||room.command!=0||works.command!=0||gear.action!=GearAction.None;
        public bool Valid => move.sqrMagnitude<=1.01f && Mathf.Abs(yaw)<=720 &&
                            Mathf.Abs(elevation)<=70 && (uint)suspension<=2 &&
                            bill>=0 && (uint)kind<=2 && gear.Valid && works.Safe && stroke.Safe && room.Safe;
    }

    [Serializable]
    public sealed class HuntState
    {
        public const int Format=6,MaxStock=10000000;
        public int version=Format,stage,wood=80,oreBank,catchBank,mealBank,loot,markOwner=-1,frame;
        public bool guestKnown,freeCraft;
        public float time,homeAt;
        public Vector3 marker;
        public Hunter[] players={Hunter.Start(0,0),new Hunter()};
        public StarfallWardrobe wardrobe=new StarfallWardrobe();
        public CatchLot catchLot;
        public FightState fight=new FightState();
        public Salvage salvage=new Salvage();
        public KeepState keep=new KeepState();
        public TideState tide=new TideState();
        public PortLedger port=new PortLedger();
        public PortRegister registry=new PortRegister();
        public SeaLetter reply;

        public bool Valid()
        {
            if(version!=Format || players?.Length!=2 || fight==null || !fight.Valid() ||
               salvage==null || !salvage.Valid() || keep==null || !keep.Valid() || tide==null || !tide.Valid() ||
               port==null || !port.Valid() || registry==null || !registry.Valid() || !reply.Valid(time) ||
               (uint)stage>10 || !(time>=0 && time<1e9f && homeAt>=0 && homeAt<=time) ||
               (uint)wood>MaxStock || (uint)oreBank>MaxStock || (uint)catchBank>MaxStock ||
               (uint)mealBank>MaxStock || (uint)loot>1 || !catchLot.Valid(catchBank) ||
               markOwner< -1 || markOwner>1 || !(marker.sqrMagnitude<250000))return false;
            if(wardrobe==null || !wardrobe.Valid(stage))return false;
            foreach(var p in players)if(p==null || !p.Valid() || !wardrobe.Owns(p.appearance))return false;
            for(int i=0;i<players.Length;i++)
                if(players[i].boat!=(tide.pilot==i || tide.passenger==i))return false;
            return players[0].active && (!players[1].active || guestKnown);
        }

        internal void UpgradeFirstEdition()
        {
            if(version!=1)throw new InvalidDataException("Incompatible voyage version");
            salvage=new Salvage();
            if(players!=null)foreach(var p in players)
            {
                if(p==null)continue;
                p.appearance=p.role;
                p.gear=new HuntGear();
            }
            if(fight?.duel!=null)foreach(var d in fight.duel)
            {
                if(d==null)continue;
                d.offMask=(d.mask>>4)&15;
                d.groundCue=d.wallCue=(d.mask&256)!=0;
                d.mask&=15;
                d.previous=new StrikeTrace[4];
                if(d.cut==Cut.Draw)d.preparation=Cut.Slash;
            }
            if(fight?.enemies?.Length==3)
            {
                var spawned=FightState.Spawn();
                Array.Copy(fight.enemies,spawned,3);
                fight.enemies=spawned;
            }
            version=2;
        }

        internal void UpgradeSecondEdition()
        {
            if(version!=2)throw new InvalidDataException("Incompatible voyage version");
            port=new PortLedger();
            freeCraft=false;
            if(tide!=null)
            {
                tide.folio=new PlanBook();
                tide.freight=new Freight();
                tide.passenger=-1;
                tide.hull=100;
                if(tide.pattern?.Count>0 && tide.drawing<1)tide.drawing=1;
                if(tide.winch>0 && tide.works?.Exists(w=>w!=null && w.id==tide.winch && w.Sluice)!=true)tide.winch=0;
            }
            version=3;
        }

        internal void UpgradeThirdEdition()
        {
            if(version!=3)throw new InvalidDataException("Incompatible voyage version");
            port??=new PortLedger();
            if(tide!=null)tide.freight??=new Freight();
            wardrobe=new StarfallWardrobe();
            wardrobe.Discover(stage);
            version=5;
            if(!UpgradeFifthEdition())throw new InvalidDataException("Invalid voyage manifest");
        }

        internal bool UpgradeFourthEdition()
        {
            if(version!=4 || wardrobe==null || !wardrobe.Valid(stage,true) ||
               players==null || Array.Exists(players,p=>p==null || !wardrobe.Owns(p.appearance)))return false;
            wardrobe.inheritedAdventure=true;
            wardrobe.Discover(stage);
            version=5;
            return UpgradeFifthEdition();
        }

        internal bool UpgradeFifthEdition()
        {
            if(version!=5 || fight==null || !fight.UpgradeQuay())return false;
            registry=new PortRegister();
            version=Format;
            return true;
        }
    }

    [Serializable]
    public sealed class HuntSettings
    {
        public int port,sendRate,maxMessage;
        public float idleLimit,retry,savePeriod,walk,swim,sensitivity;
        public static HuntSettings Load()
        {
            var c=JsonUtility.FromJson<HuntSettings>(Resources.Load<TextAsset>("Hunt/settings").text);
            if(c.port<1024 || c.port>65535 || c.sendRate<10 || c.sendRate>60 ||
               c.maxMessage<8192 || c.maxMessage>1048576 || c.retry<=0 || c.idleLimit<=c.retry ||
               c.savePeriod<=0 || c.walk<=0 || c.swim<=0 || c.sensitivity<=0)
                throw new InvalidDataException("Invalid hunt settings");
            return c;
        }
    }
}
