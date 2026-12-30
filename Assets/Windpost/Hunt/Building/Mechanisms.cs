using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        readonly Collider[] swingHits=new Collider[24];

        Wharf Mechanism(Vector2 at,float range)
        {
            Wharf best=null;
            foreach(var w in State.works)
            {
                if(!w.Hinged)continue;
                float d=w.Distance(at);
                if(d<range){range=d;best=w;}
            }
            return best;
        }

        bool Occupied(Wharf w,bool leavingBerth=false)
        {
            if(ShipThere(w))return true;
            if(!leavingBerth && Docked && KeelTouches(w,Boat,State.heading,false))return true;
            for(int i=0;i<2;i++)
            {
                var p=game.State.players[i];
                if(!p.active || p.pos.y>=64)continue;
                if(p.AtRest && w.Distance(p.stand.Flat())<.35f)return true;
                if(w.Modular && (p.pos.y>w.TopExtent+.11f || p.pos.y+1.64f<w.LowExtent && w.tier>0))continue;
                if(w.Distance(p.pos.Flat())<.32f)return true;
            }
            return false;
        }

        bool DoorAccess(Edit edit)
        {
            foreach(var w in proposal)
            {
                if(!w.Door)continue;
                bool affected=false;
                foreach(var item in edit.added)
                    if((item.at-w.at).sqrMagnitude<31 && (w==item || CrossesDoorLevel(w,item)))
                    {affected=true;break;}
                if(!affected)continue;
                if(LeafClear(w,w.reverse,true,edit))continue;
                if(w.open || w.aperture>0 || !LeafClear(w,!w.reverse,true,edit))return false;
            }
            return true;
        }

        bool CrossesDoorLevel(Wharf w,Wharf item)
        {
            float low=WharfArt.Top(Terrain,item);
            float high=item.Modular?item.TopExtent:low+item.Part.height;
            return low<w.Elevation+2.19f && high>w.Elevation+.075f;
        }

        // The proposed leaf and the furnishing each have two separating axes.
        static bool CrossesLeaf(Wharf part,Vector2 center,Vector2 across)
        {
            var gap=center-part.at;
            var u=part.Axis;
            var half=part.Half;
            float dot=Abs(Vector2.Dot(u,across)),side=Abs(Vector2.Dot(u.Side(),across));
            return Abs(Vector2.Dot(gap,across))<.818f+dot*half.x+side*half.y &&
                Abs(Vector2.Dot(gap,across.Side()))<.073f+side*half.x+dot*half.y &&
                Abs(Vector2.Dot(gap,u))<half.x+.818f*dot+.073f*side &&
                Abs(Vector2.Dot(gap,u.Side()))<half.y+.818f*side+.073f*dot;
        }

        bool LeafClear(Wharf w,bool flip,bool otherBuildings,Edit edit=null)
        {
            var origin=w.at.Up(w.Elevation);
            var frame=Quaternion.Euler(0,w.yaw,0);
            var pin=origin+frame*new Vector3(-.825f,0,.055f);
            for(int j=0;j<=12;j++)
            {
                float angle=(flip?95:-95)*(j/12f);
                var turn=frame*Quaternion.Euler(0,angle,0);
                var center=pin+turn*new Vector3(.825f,1.13f,.038f);
                if(edit==null)foreach(var p in game.State.players)
                {
                    if(!p.active || p.pos.y>w.Elevation+2.29f || p.pos.y+1.58f<w.Elevation)continue;
                    var local=(p.pos-center).Flat().Turn(-w.yaw-angle);
                    if(Footprint.BoxDistance(local,new Vector2(.82f,.047f))<.311f)return false;
                }
                if(edit!=null)foreach(var part in edit.added)
                {
                    if(part==w || (part.at-center.Flat()).sqrMagnitude>17 || !CrossesDoorLevel(w,part))continue;
                    if(CrossesLeaf(part,center.Flat(),(turn*Vector3.right).Flat()))return false;
                }
                if(!otherBuildings)continue;
                var count=Physics.OverlapBoxNonAlloc(center,new Vector3(.818f,1.056f,.073f),swingHits,
                    turn,~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore);
                for(int k=0;k<count;k++)
                {
                    var item=swingHits[k].GetComponentInParent<PlotAnchor>()?.Art.source;
                    if(item==null)return false;
                    if(item.id==w.id)continue;
                    bool deleting=false;
                    if(edit!=null)foreach(var old in edit.removed)if(item.id==old.id){deleting=true;break;}
                    if(!deleting)return false;
                }
                if(count==swingHits.Length)return false;
            }
            return true;
        }

        bool Switch(int i,Wharf w,int step=-1)
        {
            if(!w.Hinged || w.lastUse>0 && game.State.time-w.lastUse<.18f)return false;
            int setting=step<0?(w.open?0:3):step;
            if(setting==w.Setting || !w.Sluice && step>=0)return false;
            if(w.Door)
            {
                bool away=Vector2.Dot(game.State.players[i].pos.Flat()-w.at,w.Forward)>0;
                if(!w.open && w.aperture<.001f)
                    w.reverse=LeafClear(w,away,true)?away:!away;
                if(!LeafClear(w,w.reverse,true))
                {
                    game.Notify(i,"works.swing");
                    return false;
                }
            }
            else if((setting/3f<w.aperture || w.type==Drawbridge) && Occupied(w))
            {
                game.Notify(i,"works.obstructed");
                return false;
            }
            w.lastUse=game.State.time;
            if(!w.open && !w.Door)w.Strain();
            w.open=setting>0;
            w.notch=setting%3;
            State.Changed();
            game.State.players[i].Act(w.Door?Chore.Reach:Chore.Lever);
            if(!w.Door)game.Notify(i,w.type==Drawbridge?w.open?"works.raise":"works.lower":
                setting==1?"locks.low":setting==2?"locks.mid":w.open?"works.flow":"works.close");
            game.Sound("wood",w.open?.76f:.9f);
            return true;
        }

        bool AdvanceHardware(float dt)
        {
            bool changed=false;
            foreach(var w in State.works)
            {
                if(!w.Hinged && !w.Lively)continue;
                float before=w.aperture;
                float to=w.Goal;
                if(w.type==SailChest || w.type==PortWardrobe)
                    foreach(var h in game.State.players)
                        if(h.active && !h.AtRest && Abs(w.Elevation-h.pos.y)<1 && w.Distance(h.pos.Flat())<1.28f)to=1;
                if(before==to)continue;
                if(w.Door && !LeafClear(w,w.reverse,false))continue;
                if(!w.Door && w.Hinged && (to<before || w.type==Drawbridge) && Occupied(w))continue;
                w.aperture=MoveTowards(before,to,dt*w.Efficiency*(w.Door?2.56f:w.type==Drawbridge?.66f:w.Hinged?.85f:1.94f));
                changed|=w.Sluice && w.aperture!=before;
            }
            return changed;
        }
    }

    public sealed partial class Wharf
    {
        [System.NonSerialized] internal float lastUse;
    }
}
