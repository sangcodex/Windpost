using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        // Offsets from the waterline pivot, beam radii and drafts of LanternYawl.
        // The folded oars lie along the stern. The bow tapers ahead of the painter.
        readonly struct Section
        {
            public readonly float z,beam,draft;
            public Section(float z,float beam,float draft)
            {this.z=z;this.beam=beam;this.draft=draft;}
        }

        static readonly Section[] Keel={
            new(-1.56f,.466f,.171f),new(-1.22f,.72f,.224f),new(-.63f,.735f,.27f),
            new(0,.739f,.287f),new(.61f,.689f,.274f),new(1.14f,.528f,.206f),
            new(1.599f,.359f,.203f),new(1.841f,.146f,.052f)
        };
        internal const float Draft=.28f,BoardRange=2.85f,GateReach=2.65f;
        internal bool Aground=>Docked && FreeDepth(Boat,State.heading)<-.012f;
        internal float BoatDepth=>Docked?FreeDepth(Boat,State.heading):0;

        float FreeDepth(Vector2 at,float heading)
        {
            Vector2 forward=Vector2.up.Turn(heading),right=forward.Side();
            float free=5;
            float water=Level(at);
            foreach(var part in Keel)
            {
                var c=at+forward*part.z;
                var rim=right*(part.beam*.73f);
                float center=Terrain.Ground(c);
                float flank=Max(Terrain.Ground(c+rim),Terrain.Ground(c-rim));
                free=Min(free,water-Max(center+part.draft,flank+part.draft*.51f));
            }
            return free;
        }

        bool Passage(Wharf w)
        {
            if(!w.Sluice || w.Goal<1)return false;
            float surface=Level(w.at);
            return w.type==Works.Gate?w.Sill<surface-Draft-.036f && w.Crest+2.07f>surface+1.84f:
                w.Lip>surface+1.84f;
        }

        bool KeelTouches(Wharf w,Vector2 at,float heading,bool passing)
        {
            if((at-w.at).sqrMagnitude>27)return false;
            if(w.Modular && !w.Piled && w.Soffit>Level(at)+1.89f)return false;
            bool open=passing && Passage(w);
            bool raised=passing && w.type==Works.Drawbridge && w.aperture>.98f && w.open;
            var direction=Vector2.up.Turn(heading);
            var center=(at-w.at).Turn(-w.yaw);
            var local=direction.Turn(-w.yaw);
            foreach(var part in Keel)
            {
                Vector2 offset=center+local*part.z;
                if(Footprint.BoxDistance(offset,w.Half)>part.beam+.025f)continue;
                if(open && Abs(offset.x)+part.beam<1.568f)continue;
                if(raised && offset.y-part.beam> -1.016f)continue;
                return true;
            }
            return false;
        }

        bool Channel(Vector2 center,float heading,List<Wharf> plan=null)
        {
            if(!Roadstead.InBounds(center,1.93f) || Terrain.OnBridge(center))return false;
            if(!Roadstead.Mainland(center))
            {
                Vector2 f=Vector2.up.Turn(heading);
                foreach(var part in Keel)if(Roadstead.Blocked(center+f*part.z,part.beam+.043f))return false;
            }
            if(Trade.Present && Alongside(Trade.at,Trade.heading,center,heading))return false;
            if(FerryOverlap(center,heading))return false;
            foreach(var w in plan??State.works)
                if(KeelTouches(w,center,heading,true))return false;
            return true;
        }

        // A dock can slide across its own empty berth, but commissioning it
        // must not drop the boat onto the other player in the water.
        bool SwimmersClear(Vector2 at,float yaw)
        {
            foreach(var h in game.State.players)
            {
                if(!h.active || h.boat || (h.pos.Flat()-at).sqrMagnitude>8 || h.pos.y>Level(at)+1.8f)continue;
                var local=(h.pos.Flat()-at).Turn(-yaw);
                foreach(var part in Keel)
                {
                    float limit=part.beam+.32f;
                    if((local-Vector2.up*part.z).sqrMagnitude<limit*limit)return false;
                }
            }
            return true;
        }

        bool Moor(Wharf w,out Vector2 point,List<Wharf> plan=null,Wharf previous=null)
        {
            // Preserve the tied side and offset as the pier slides or turns.
            if(previous!=null && State.belayed && Abs(DeltaAngle(State.heading,previous.yaw))<.1f)
            {
                point=w.at+(Boat-previous.at).Turn(w.yaw-previous.yaw);
                if(Fits(point))return true;
            }
            var along=w.Forward;
            var across=w.Axis*(w.Half.x+1.55f);
            for(int side=1;side>=-1;side-=2)
            for(int offset=0;offset<4;offset++)
            {
                point=w.at+across*side+along*(.57f+.46f*offset);
                if(Fits(point))return true;
            }
            point=w.at+along*4.31f;
            return Fits(point);

            bool Fits(Vector2 at)=>FreeDepth(at,w.yaw)>.054f && Channel(at,w.yaw,plan) && SwimmersClear(at,w.yaw);
        }

        bool VesselFree(Vector2 at,float yaw,float minimumDepth)
        {
            if(!Channel(at,yaw))return false;
            float depth=FreeDepth(at,yaw);
            return depth>.014f || depth>minimumDepth+.00015f;
        }

        // Every hull movement, including an oar turn, is sampled in strokes smaller
        // than the thinnest gate. Do not advance with an unapproved rotation.
        bool Push(Vector2 offset,float yaw)
        {
            int steps=Max(1,CeilToInt((offset.magnitude+.035f*Abs(yaw))/.114f));
            bool advanced=false;
            for(int tick=0;tick<steps;tick++)
            {
                float angle=Repeat(State.heading+yaw/steps,360);
                Vector2 next=Boat+offset/steps;
                float depth=BoatDepth;
                if(VesselFree(next,angle,depth))
                {
                    advanced|=offset.sqrMagnitude>0;
                    State.heading=angle;
                    State.boat=next;
                }
                else if(yaw!=0 && VesselFree(Boat,angle,depth))State.heading=angle;
                else if(yaw!=0 && VesselFree(next,State.heading,depth))
                {
                    State.boat=next;
                    advanced|=offset.sqrMagnitude>0;
                }
                else break;
            }
            return advanced;
        }
    }
}
