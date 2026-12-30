using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        readonly RaycastHit[] hits=new RaycastHit[64];
        int picked;
        int requestedYaw;
        bool manual,free,isolated,help;
        internal bool Grid=>!free;
        internal bool LowOnly=>isolated;
        internal bool Instructions=>help;
        internal Wharf Guide=>guide;
        internal int PageIndex=>(int)guide.type/8;
        internal int WorkLevel=>guide.tier;
        internal bool LivePreview=>sampled;
        internal Vector2 Pan{get;private set;}
        internal int SelectedId=>picked;
        internal Wharf Selected=>sampled && !printing && !selecting && picked>0?ById(picked):null;
        internal bool Printing=>printing;
        internal float AimHeight=>guide.tier*Wharf.Rise;
        internal bool Blocked=>warning!=null;
        internal bool Moving=>moving!=0;
        internal bool Selecting=>selecting;
        internal Vector3 WorkPoint=>guide.at.Up(Baseline(guide));
        bool AboveGuide(Wharf w)=>w.tier>guide.tier ||
            w.tier==guide.tier && (w.type==Gable || w.type==OakStair && guide.Appliance);

        void Probe(Vector2 cursor,bool exact)
        {
            var ray=game.Eye.ScreenPointToRay(cursor);
            float plane=Ocean;
            bool elevated=guide.Modular && guide.tier>0 && !printing && !selecting;
            if(elevated)plane=.78f+AimHeight;
            if(ray.direction.y>=-.02f){sampled=false;return;}
            float reach=(plane-ray.origin.y)/ray.direction.y;
            float surface=elevated || selecting || printing?reach:SurveyRay(ray,reach);
            float best=surface;
            picked=0;
            Wharf hitItem=null;
            int count=Physics.RaycastNonAlloc(ray,hits,Max(0,(Ocean-.65f-ray.origin.y)/ray.direction.y),
                ~((1<<4)|(1<<8)),QueryTriggerInteraction.Ignore);
            for(int i=0;i<count;i++)
            {
                ref var hit=ref hits[i];
                if(hit.distance>best+.01f)continue;
                var anchor=hit.collider.GetComponentInParent<PlotAnchor>();
                var candidate=anchor?anchor.Art.source:null;
                if(candidate==null || isolated && AboveGuide(candidate))continue;
                best=hit.distance;
                hitItem=candidate;
            }
            // A fully open sluice offers no solid middle for the cursor to strike.
            // The space inside its stanchions remains an operable target.
            if(hitItem==null && !selecting && !printing)
            {
                foreach(var w in State.works)
                {
                    if(!w.Sluice)continue;
                    var normal=w.Forward.Up(0);
                    float alignment=Vector3.Dot(ray.direction,normal);
                    if(Abs(alignment)<.001f)continue;
                    float along=Vector3.Dot(w.at.Up(0)-ray.origin,normal)/alignment;
                    if(along<0 || along>best)continue;
                    var point=ray.GetPoint(along);
                    if(Abs(Vector2.Dot(point.Flat()-w.at,w.Axis))>1.7f ||
                        point.y>w.lift*.18f+(w.type==Works.Gate?3.27f:4.18f))continue;
                    hitItem=w;
                    best=along;
                }
            }
            if(hitItem!=null)
            {
                picked=hitItem.id;
                if(guide.Modular && hitItem.Modular && !printing && !selecting)
                    best=(hitItem.datum*.01f+AimHeight-ray.origin.y)/ray.direction.y;
            }
            // Coordinates for a group are measured against one fixed survey plane.
            pointer=ray.GetPoint(selecting || printing?reach:guide.Modular?best:surface).Flat();
            if(!guide.Modular && !selecting && !printing && hitItem!=null &&
                (hitItem.type==Gable || hitItem.tier>0) && hitItem.Distance(pointer)>.35f)
            {
                // The cutaway lens exposes the work below a roof. Keep removal on the visible shore.
                var lower=Nearest(pointer,.24f,guide.type);
                if(lower!=null)picked=lower.id;
            }
            sampled=best>0 && pointer.sqrMagnitude<3900;
            if(!sampled)return;
            guide.yaw=requestedYaw;
            guide.datum=0;guide.onDeck=false;
            if(dragging)
            {
                // Keep the first work plane while passing behind tall structures.
                // One contiguous piece is proposed per order even if input skips a whole tile.
                guide.yaw=railHeading;
                pointer=ray.GetPoint((railPlane-ray.origin.y)/ray.direction.y).Flat();
                float along=Vector2.Dot(pointer-lastBuilt,guide.Axis);
                float across=Abs(Vector2.Dot(pointer-lastBuilt,guide.Forward));
                guide.at=Abs(along)>3.13f && across<1.78f?
                    lastBuilt+guide.Axis*(Sign(along)*Wharf.Unit):lastBuilt;
            }
            else if(exact)guide.at=RoundPoint(pointer,100);
            else if(selecting || printing)guide.at=RoundPoint(pointer,1);
            else guide.at=guide.Modular?Align():guide.Snap(pointer,State.works,moving);
            if(guide.Modular)guide.SurveySite(Terrain,State.works,moving);
        }

        // The site under a tree or an awning is on the terrain, not on top of the canopy.
        // Solve the intersection with the live water or earth before picking built surfaces.
        float SurveyRay(Ray ray,float reach)
        {
            float slope=-ray.direction.y;
            float a=Max(0,(ray.origin.y-5f)/slope);
            float end=reach+(Ocean+2.68f)/slope;
            for(float b=a;b<=end+.51f;b+=.42f)
            {
                if(Above(b)){a=b;continue;}
                for(int k=0;k<9;k++)
                {
                    float mid=(a+b)*.5f;
                    if(Above(mid))a=mid;
                    else b=mid;
                }
                return (a+b)*.5f;
            }
            return reach;
            bool Above(float t)
            {
                var p=ray.GetPoint(t);
                return p.y>Max(Terrain.Ground(p.Flat()),Level(p.Flat()));
            }
        }

        static Vector2 RoundPoint(Vector2 p,int units)=>new Vector2(Round(p.x*units),Round(p.y*units))/units;

        Vector2 Align()
        {
            Vector2 result=RoundPoint(pointer,guide.Appliance?8:guide.type==OakPillar?4:1);
            if(guide.Appliance)return result;
            float best=guide.Rim?2.16f:1.625f;
            void Try(Vector2 point,int yaw)
            {
                float score=(point-pointer).sqrMagnitude;
                if(score>=best)return;
                float turn=DeltaAngle(requestedYaw,yaw);
                if(manual && Abs(DeltaAngle(requestedYaw,yaw))>7 && Abs(turn)<173 && guide.Rim)return;
                result=point;
                if(!manual)guide.yaw=(yaw+360)%360;
                best=score;
            }

            foreach(var w in State.works)
            {
                if(w.id==moving || !w.Modular || (pointer-w.at).sqrMagnitude>39)continue;
                bool same=guide.tier==w.tier;
                bool higher=guide.tier==w.tier+1;
                bool panel=guide.Rim || guide.type==OakPillar;
                if(panel && same && w.Decking)
                {
                    if(guide.Rim)
                    {
                        for(int j=0;j<4;j++)
                        {
                            int yaw=(w.yaw+90*j)%360;
                            Try(w.at+Vector2.up.Turn(yaw)*2,yaw);
                        }
                    }
                    else for(int x=-1;x<=1;x+=2)
                        for(int z=-1;z<=1;z+=2)Try(w.Corner(x,z),w.yaw);
                }
                if(guide.type==OakStair && same && w.Platform)
                {
                    Try(w.at,w.yaw);
                    if(!manual || Abs(DeltaAngle(requestedYaw,w.yaw))<1)
                    {
                        Try(w.at+w.Axis*.944f,w.yaw);
                        Try(w.at-w.Axis*.944f,w.yaw);
                    }
                }
                if(guide.Stilted || guide.type==Gable)
                {
                    if(w.Stilted && same || higher && w.Platform && guide.type==Gable)
                    {
                        if(higher)Try(w.at,w.yaw);
                        else for(int j=0;j<4;j++)Try(w.at+Vector2.up.Turn(w.yaw+j*90)*4,w.yaw);
                    }
                    if(higher && w.Panel)
                    {
                        Try(w.at-w.Forward*2,w.yaw);
                        Try(w.at+w.Forward*2,w.yaw);
                    }
                    if(higher && guide.Platform && w.type==OakStair)Try(w.at+w.Forward*4,w.yaw);
                }
            }
            if(guide.Rim && best>=2.16f)return guide.Snap(pointer,State.works,moving);
            return result;
        }
    }
}
