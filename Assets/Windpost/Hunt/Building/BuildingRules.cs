using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        readonly List<Wharf> proposal=new List<Wharf>(TideState.Limit+1);

        bool Within(int seat,Vector2 point)
        {
            var builder=game.State.players[seat];
            return builder.pos.y<64 && point.sqrMagnitude<4000 && Vector2.Distance(point,builder.pos.Flat())<=Reach;
        }

        string Site(int seat,Wharf w,bool leavingBerth)
        {
            if(!Wharf.Known(w.type) || w.lift< -2 || w.lift>3 || (uint)w.yaw>=360 ||
               (uint)w.tier>=Wharf.Stories || (uint)w.dye>=4)return "works.invalid";
            var p=w.at;
            if(!Within(seat,p) || Max(Abs(p.x),Abs(p.y))>38)return "works.range";
            if(w.Modular && w.datum==0)w.SurveySite(Terrain,proposal);
            if(!w.Safe)return w.Modular && w.datum<30?"works.land":"works.invalid";
            if(Abs(p.x)<13 && p.y<16 && p.y> -18 || game.Wilds.Reserved(w))return "works.keep";
            if(w.Distance(new Vector2(0,16))<.9f || w.Distance(new Vector2(1.3f,16))<.9f ||
               w.Distance(new Vector2(2.7f,16.7f))<.75f || w.Distance(new Vector2(-1.42f,15.66f))<.8f)
                return "works.keep";
            if(PortReserved(w))return "port.reserved";
            if(Occupied(w,leavingBerth))return "works.obstructed";
            foreach(var other in proposal)
            {
                if(w.BlocksLanding(other) || other.BlocksLanding(w))return "dockfix.landing";
                if(w.Overlaps(other))return "works.overlap";
            }
            foreach(var lot in game.World.town.map.lots)
            {
                if(lot.kind.Soft() || lot.altitude<.05f || (lot.at-p).sqrMagnitude>100)continue;
                if(w.Distance(lot.at)<.15f)return "works.overlap";
                var u=w.Axis;var v=w.Forward;
                for(int i=-1;i<=1;i++)
                for(int j=-1;j<=1;j++)
                    if(lot.Distance(p+u*w.Half.x*i+v*w.Half.y*j)<.14f)return "works.overlap";
            }
            float bed=Terrain.Ground(p);
            if(w.Marina)
            {
                if(Terrain.Ground(w.Net)>-.37f || bed>.3f)return "works.water";
            }
            if(w.Sluice && bed>-.45f)return "works.water";
            if(w.Modular)return w.LandError(Terrain);
            if((w.type==Works.Rail || w.type==Works.Lantern) && bed<.39f)return "works.land";
            if(w.type>=Works.Shelter && w.type<=Works.Bench)
            {
                float floor=WharfArt.Top(Terrain,w);
                bool dry=w.type==Works.Arch || w.type==Works.Bench;
                w.Relief(Terrain,out var low,out var high);
                if(dry && low<.4f)return "works.land";
                if(high>floor+.12f || floor-low>(dry?.54f:4.8f))return "works.slope";
                if(w.type==Works.Shelter && floor<.48f)return "works.slope";
            }
            if(w.Barrier && bed>w.Crest+.1f)return "works.bank";
            if(!w.Barrier && !w.Marina && w.type<Works.Shelter)
            {
                w.Relief(Terrain,out var low,out var high);
                if(high-low>1.1f || bed>WharfArt.Top(Terrain,w)+.05f)return "works.slope";
            }
            return null;
        }

        string Allowed(Edit edit)
        {
            if(!game.State.freeCraft && (game.State.wood<edit.cost || game.State.wood-edit.cost>HuntState.MaxStock))return "works.cost";
            if(State.works.Count+edit.added.Count-edit.removed.Count>TideState.Limit ||
               State.next>int.MaxValue-TideState.Sheet-2)return "works.limit";
            int anchor=-1;
            for(int i=0;i<edit.removed.Count;i++)
            {
                var old=edit.removed[i];
                if(!Within(edit.seat,old.at))return "works.range";
                if(old.id==State.dock)
                {
                    if(State.pilot>=0 || State.towing>0 || old.Distance(Boat)>4)return "works.away";
                    if(edit.added.Count>0 && !old.SameBerth(edit.added[i]))anchor=i;
                }
                if(Occupied(old))return "works.obstructed";
            }
            proposal.Clear();
            foreach(var w in State.works)
                if(edit.removed.Count==0 || !edit.removed.Contains(w))proposal.Add(w);
            foreach(var w in edit.added)
            {
                var reason=Site(edit.seat,w,anchor>=0);
                if(reason!=null)return reason;
                proposal.Add(w);
            }
            if(!Wharf.Sound(proposal))return edit.removed.Count>0?"works.bearing":"works.unsupported";
            if(!DoorAccess(edit))return "works.access";
            // Resolve the berth after every piece has reached its final position.
            if(anchor>=0)
            {
                if(!Moor(edit.added[anchor],out edit.berth,proposal,edit.removed[anchor]))return "works.harbour";
            }
            else if(State.dock==0)
                foreach(var w in edit.added)
                    if(w.Marina && !Moor(w,out _,proposal))return "works.harbour";
            return null;
        }

        readonly Edit singlePreview=new Edit();

        string Check(int seat,Wharf w,int ignore=0)
        {
            var old=ignore>0?ById(ignore):null;
            if(ignore>0 && old==null)return "works.empty";
            singlePreview.Reset(seat);
            singlePreview.added.Add(w);
            if(old!=null)singlePreview.removed.Add(old);
            return Allowed(singlePreview);
        }

        static bool ConvertTo(Works from,Works to)
        {
            if(from==to)return true;
            if(from==Works.OakFloor && to==Works.StoneFloor || from==Works.StoneFloor && to==Works.OakFloor)return true;
            return from>=Works.OakPanel && from<=Works.StoneDoor &&
                to>=Works.OakPanel && to<=Works.StoneDoor && Abs((int)from-(int)to)==3;
        }
    }
}
