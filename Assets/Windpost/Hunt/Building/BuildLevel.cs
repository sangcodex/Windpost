using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class Wharf
    {
        // Topology is evaluated on the completed proposal, independent of the order of its pieces.
        internal static bool Sound(List<Wharf> list)
        {
            foreach(var w in list)
                if(w.Modular && !w.Bears(list))return false;
            return true;
        }

        bool Above(Wharf w)=>Abs(Elevation-w.Elevation-Rise)<.006f;

        bool Bears(List<Wharf> list)
        {
            if(tier==0 && Stilted)return true;
            if(Platform || type==Gable)
            {
                if(tier==0)return false;
                for(int i=0;i<list.Count;i++)
                {
                    var w=list[i];
                    if(!w.Modular || !Above(w))continue;
                    if(w.Panel && Distance(w.at+w.Axis*2)<.024f && Distance(w.at-w.Axis*2)<.024f)return true;
                    if(w.type==OakStair && Distance(w.at+w.Forward*2+w.Axis*.82f)<.024f &&
                        Distance(w.at+w.Forward*2-w.Axis*.82f)<.024f)return true;
                    if(w.type!=OakPillar || Distance(w.at)>.024f)continue;
                    // A third, central post must not hide the span of the outer pair.
                    for(int j=0;j<i;j++)
                    {
                        var other=list[j];
                        if(other.type==OakPillar && Above(other) && (w.at-other.at).sqrMagnitude>2.25f &&
                            Distance(other.at)<=.024f)return true;
                    }
                }
                return false;
            }
            if(type==OakPillar)return OnFloor(at);
            if(Rim)return OnFloor(at) && OnFloor(at+Axis*1.999f) && OnFloor(at-Axis*1.999f);
            if(!NeedsDeck && !Appliance)return true;
            if(Appliance && tier==0 && !Mounted())return true;
            return OnFloor(at) && OnFloor(Corner(-1,-1)) && OnFloor(Corner(-1,1)) &&
                OnFloor(Corner(1,1)) && OnFloor(Corner(1,-1));

            bool OnFloor(Vector2 p)
            {
                for(int i=0;i<list.Count;i++)
                {
                    var w=list[i];
                    if(w.Decking && SupportsHeight(w) && w.Distance(p)<.024f)return true;
                }
                return false;
            }
        }

        // Distinguish a floor-mounted furnishing from a low item fitted directly to land.
        public bool onDeck;
        internal bool Mounted()=>onDeck || tier>0;

        internal float TopExtent=>Elevation+(Platform?0:Part.height);
        internal float LowExtent=>Elevation-(Stilted?.16f:0);
        // Only ground-storey foundations run down to the bed. On an upper
        // platform the deepest member is the chord 0.491 + 0.055 m below deck.
        internal bool Piled=>Stilted && tier==0;
        internal float Soffit=>Platform && tier>0?Elevation-.55f:LowExtent;

        // Reject new roofs across the stair exit without invalidating old saves.
        internal bool BlocksLanding(Wharf roof)
        {
            if(type!=OakStair || roof.type!=Gable || !roof.Above(this))return false;
            return roof.Distance(at+Forward*2.3f)<.28f;
        }

        bool DifferentLevels(Wharf other)
        {
            if(Piled && other.Piled)return false;
            if(Decking && other.onDeck && SupportsHeight(other))return ClearDeck(other);
            if(other.Decking && onDeck && SupportsHeight(other))return other.ClearDeck(this);
            if(LowExtent>=other.TopExtent-.005f || other.LowExtent>=TopExtent-.005f)return true;
            if(Platform && Above(other) && (other.Panel || other.type==OakPillar))return true;
            if(other.Platform && other.Above(this) && (Panel || type==OakPillar))return true;
            return false;
        }

        bool ClearDeck(Wharf upper)
        {
            if(upper.Stilted || upper.type==Gable)return false;
            if(Platform)return true;
            if(type==CausewayBeam)
            {
                float half=Abs(Vector2.Dot(Axis,upper.Axis))*upper.Half.x+
                    Abs(Vector2.Dot(Axis,upper.Forward))*upper.Half.y;
                return Abs(Vector2.Dot(upper.at-at,Axis))+half<1.808f;
            }
            if(type!=PierHead)return false;
            // Leave the capstan, hawser and lamp clear on an otherwise buildable deck.
            Vector2 far=at+Forward*1.4f;
            return upper.Distance(far+Axis*1.425f)>.722f && upper.Distance(far-Axis*1.69f)>.5f;
        }

        // The site probe includes all four corners, all four sides and the centre of each footprint.
        internal void Relief(Field field,out float low,out float high)
        {
            var along=Axis*Half.x;
            var across=Forward*Half.y;
            low=high=field.Ground(at);
            for(int i=-2;i<=2;i++)
            for(int j=-2;j<=2;j++)
            {
                float h=field.Ground(at+along*(i*.5f)+across*(j*.5f));
                low=Min(low,h);high=Max(high,h);
            }
        }

        internal int Natural(Field field)
        {
            Relief(field,out _,out float high);
            if(Appliance)return CeilToInt(high*100);
            return Max(68,CeilToInt((high+.121f)*20)*5)+lift*18;
        }

        internal void SurveySite(Field field,List<Wharf> list,int moving=0)
        {
            if(!Modular){datum=tier=0;onDeck=false;return;}
            if(!CanRise)tier=0;
            onDeck=NeedsDeck || tier>0;
            float nearest=float.MaxValue;
            int measured=Natural(field);
            if(tier==0 && Stilted && lift!=0){datum=measured;return;}
            int chosen=0;
            foreach(var w in list)
            {
                if(w.id==moving && moving>0 || !w.Modular)continue;
                float distance=(at-w.at).sqrMagnitude;
                if(distance>nearest || distance>37)continue;
                if(NeedsDeck || Appliance)
                {
                    if(!w.Decking || tier!=w.tier || w.Distance(at)>.03f)continue;
                    onDeck=true;
                }
                else if(tier>0)
                {
                    if(!(w.tier==tier && w.Platform || w.tier==tier-1 &&
                        (w.Panel || w.type==OakPillar || w.type==OakStair)))continue;
                }
                else
                {
                    if(!w.Stilted || w.tier!=0 || distance>32.1f || w.Distance(at)>2.025f)continue;
                    if(w.datum<measured-12 || w.datum>measured+145)continue;
                }
                chosen=w.datum;
                nearest=distance;
            }
            datum=chosen!=0?chosen:measured;
        }

        internal string LandError(Field field)
        {
            if(!Modular)return null;
            if(type==Gable && tier==0)return "works.roof";
            if(tier>0 || NeedsDeck || Appliance && onDeck)
                return field.Ground(at)>Elevation+.013f?"works.slope":null;
            Relief(field,out float low,out float high);
            if(Appliance)
            {
                if(low<.4f)return "works.land";
                if(high-low>.094f || Abs(Elevation-high)>.018f)return "works.slope";
            }
            else if(Stilted)
            {
                if(Elevation<.46f || Elevation<high-.012f || Elevation-low>5.85f ||
                    Elevation>Max(2.65f,high+1.92f))return "works.slope";
            }
            return null;
        }
    }
}
