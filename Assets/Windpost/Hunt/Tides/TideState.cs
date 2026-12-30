using System;
using System.Collections.Generic;
using UnityEngine;

namespace Windpost
{
    [Serializable]
    public struct WorksInput
    {
        public int command, kind, yaw, lift, dye, target, datum, tier, basis;
        public bool onDeck;
        public Vector2 at, corner;
        public string title;

        // On the plan shelf "kind" is the observed page revision, not a piece number.
        internal bool Safe => (uint)command<=17 && target>=0 && basis>=0 && at.sqrMagnitude<4000 &&
            corner.sqrMagnitude<4000 && (title==null || title.Length<=WaterName.Limit) &&
            (uint)tier<Wharf.Stories && (uint)datum<=850 && (uint)yaw<360 && (uint)dye<4 &&
            lift>=-2 && lift<=3 && (command==17?(uint)kind<=3:command>=15?kind>=0:Wharf.Known((Works)kind));
    }

    [Serializable]
    public sealed partial class Wharf
    {
        public int id, yaw, lift, dye;
        public Works type;
        public Vector2 at;
        public bool open, stocked;
        public float growth,netDelay;
        public Vector2 Net=>at+Forward*1.67f;
        public const float GrowSeconds=24;
        public void Grow(float dt,bool enclosed,float depth)
        {
            if(stocked && enclosed && depth>=.35f)growth=Mathf.Min(1,growth+dt/GrowSeconds);
        }
        public bool Harvest()
        {
            if(!stocked || growth<1)return false;
            growth=0;
            return true;
        }
        public float aperture;
        public int notch;
        internal int Setting=>!open?0:!Sluice || notch==0?3:notch;
        internal float Goal=>Setting/3f;
        internal float Drop=>1.85f+Mathf.Max(0,lift*.18f-.12f);
        internal float Sill=>type==Works.Gate?Crest-Drop*aperture:Crest;
        internal float Lip=>lift*.18f-3+aperture*5.4f;
        public Vector2 Axis => Vector2.right.Turn(yaw);
        public Vector2 Forward => Vector2.up.Turn(yaw);
        public bool Barrier => type==Works.Dam || type==Works.Weir || Sluice || type==Works.Wall;
        public bool Joint => Barrier || type==Works.Walk || type==Works.Arch || Rim || type==Works.Rail;
        public float Crest => (type==Works.Weir?.08f:type==Works.Wall?2.88f:type==Works.ChainGate?1.18f:.83f)+lift*.18f;
        public float Distance(Vector2 p) => Footprint.BoxDistance((p-at).Turn(-yaw),Half);

        public Vector2 Snap(Vector2 pointer,List<Wharf> placed,int moving)
        {
            var result=new Vector2(Mathf.Round(pointer.x),Mathf.Round(pointer.y));
            if(!Joint)return result;
            float best=.76f;
            foreach(var w in placed)
            {
                if(!w.Joint || w.id==moving)continue;
                for(int s=-1;s<=1;s+=2)
                for(int u=-1;u<=1;u+=2)
                {
                    Vector2 candidate=w.at+w.Axis*(2*s)+Axis*(2*u);
                    float d=(pointer-candidate).sqrMagnitude;
                    if(d<best){best=d;result=candidate;}
                }
            }
            return result;
        }

        public bool Overlaps(Wharf other)
        {
            var a=Axis;
            var b=other.Axis;
            Vector2 ab=at-other.at;
            if(ab.sqrMagnitude>36)return false;
            if(Modular && other.Modular && DifferentLevels(other))return false;
            if(Joint && other.Joint && Mathf.Abs(Vector2.Dot(a,b))<.999f)
            {
                for(int i=-1;i<=1;i+=2)
                for(int j=-1;j<=1;j+=2)
                    if(Vector2.Dot(a*i,b*j)<.867f && (ab+a*(2*i)-b*(2*j)).sqrMagnitude<.01f)return false;
            }
            bool Apart(Vector2 n)
            {
                float support=Half.x*Mathf.Abs(Vector2.Dot(n,a))+Half.y*Mathf.Abs(Vector2.Dot(n,a.Side()))
                    +other.Half.x*Mathf.Abs(Vector2.Dot(n,b))+other.Half.y*Mathf.Abs(Vector2.Dot(n,b.Side()));
                return Mathf.Abs(Vector2.Dot(n,ab))>=support-.03f;
            }
            return !Apart(a) && !Apart(a.Side()) && !Apart(b) && !Apart(b.Side());
        }
    }

    [Serializable]
    public sealed partial class TideState
    {
        internal const int Limit=256, Sheet=48;
        public List<Wharf> works=new List<Wharf>();
        public int winch, revision, next=1, pilot=-1, dock, catches, towSeat=-1, drawing;
        public int designer; // Seat + 1. Zero denotes an older plan with no recorded author.
        public Vector2 boat;
        public float heading, clock, fishing, towing;
        public int passenger=-1,hull=100;
        public float steering,knots,impact,exchange,stroke;
        public bool belayed;
        public string levels;
        public List<WaterName> names=new List<WaterName>();
        public List<Wharf> pattern=new List<Wharf>();
        public PlanBook folio=new PlanBook();
        public Freight freight=new Freight();

        internal int Changed()=>revision=revision==int.MaxValue?1:revision+1;

        public bool Valid()
        {
            if((uint)designer>2 || works==null || names==null || pattern==null || folio==null || !folio.Valid() || freight==null || works.Count>Limit || names.Count>64 ||
               pattern.Count>Sheet || pilot< -1 || pilot>1 || !Roadstead.InBounds(boat,1.93f) || !(Mathf.Abs(heading)<10000) || !(fishing>=0 && fishing<=14) || !(towing>=0 && towing<=1.4f) ||
               towSeat< -1 || towSeat>1 || !(clock>=0 && clock<=TideGrid.Period) || next<=0 || revision<0 ||
               (levels!=null && levels.Length>TideGrid.Count*4))return false;
            bool hasDock=dock==0,hasGate=winch==0;
            for(int i=0;i<works.Count;i++)
            {
                var w=works[i];
                if(!Safe(w) || !Field.Inside(w.at) || w.id<1 || w.id>=next)return false;
                for(int j=0;j<i;j++)if(works[j].id==w.id)return false;
                if(w.id==dock && w.Marina)hasDock=true;
                if(w.id==winch && w.Sluice)hasGate=true;
            }
            if(!hasGate || !hasDock || pilot>=0 && dock==0 || catches<0 || next==int.MaxValue || drawing<0 ||
                !Wharf.Sound(works))return false;
            if(passenger< -1 || passenger>1 || passenger>=0 && (pilot<0 || passenger==pilot) ||
                (uint)hull>100 || !(Mathf.Abs(steering)<450 && Mathf.Abs(knots)<12 && impact>=0 && impact<=3 &&
                exchange>=0 && exchange<=2 && stroke>=0 && stroke<=6.284f))return false;
            foreach(var w in pattern)if(!Safe(w) || w.id<0 || w.id>=next || w.at.sqrMagnitude>961)return false;
            foreach(var name in names)if(name==null || name.name<0 || name.name>=8 || !Field.Inside(name.at) ||
                !string.IsNullOrEmpty(name.title) && !WaterName.Valid(name.title))return false;
            return storm.Valid() && ValidFittings() && ValidNets() && freight.Valid(this);
        }

        static bool Safe(Wharf w)=>w!=null && w.Safe;
    }

    [Serializable]
    public sealed class WaterName
    {
        public Vector2 at;
        public int name;
        public string title;
        public const int Limit=12;

        public static bool Valid(string text)
        {
            if(string.IsNullOrEmpty(text) || text.Length>Limit || text[0]==' ' || text[text.Length-1]==' ')return false;
            bool letter=false;
            foreach(char c in text)
            {
                if(c>='a' && c<='z' || c>='A' && c<='Z' || c>='0' && c<='9' || c>=0x4e00 && c<=0x9fff)
                    letter=true;
                else if(c!=' ' && c!='-' && c!=0xb7)return false;
            }
            return letter;
        }
    }
}
