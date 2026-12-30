using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        readonly TideGlint lines;
        readonly List<WharfArt> printGhosts=new List<WharfArt>();
        readonly Edit surveyDraft=new Edit();
        readonly Wharf[] spare=new Wharf[TideState.Sheet];
        static readonly Color Wrong=new Color(1,.185f,.076f);
        int hiddenTier=-1,hiddenAtRevision=-1,priorDrawing,priorEdit,priorAngle,priorMode;
        bool hidingStairs;
        int areaCount,reused;
        float draftedAt;
        Vector2 lastPrint;

        internal int InArea=>areaCount;
        internal int PlanCost=>transplant?0:surveyDraft.cost;

        internal string Instruction
        {
            get
            {
                if(game.State.players[game.Local].boat)return game.T("works.pilot");
                if(selecting)return game.T("works.second");
                if(!sampled)return game.T("craft.pos");
                if(placed && moving==0 && !printing)return game.T(guide.Joint?"craft.more":"craft.next");
                if(warning!=null)return game.T(warning);
                if(moving>0)return game.T("works.move");
                if(printing && !transplant && reused>0)return game.T("dockfix.plan",reused);
                if(printing)return game.T(transplant?"craft.transfer":"craft.press");
                int wear=State.AvailableWear(guide.type);
                if(wear>0)return game.T("dockfix.fit",RoundToInt(Wharf.EfficiencyAt(wear)*100));
                if(grid.Inside(pointer))return game.T("works.namedtip");
                return game.T(guide.Joint?"craft.chain":"works.build");
            }
        }

        void LayerVisibility()
        {
            int tier=Building && isolated?guide.tier:-1;
            if(tier==hiddenTier && (tier==-1 || State.revision==hiddenAtRevision && hidingStairs==guide.Appliance))return;
            foreach(var p in pieces.Values)p.Conceal(tier>=0 && AboveGuide(p.source));
            hiddenAtRevision=State.revision;
            hiddenTier=tier;
            hidingStairs=guide.Appliance;
        }

        void ClearPreview(bool retain)
        {
            if(preview!=null)
            {
                if(retain)preview.Root.gameObject.SetActive(false);
                else{preview.Dispose();preview=null;}
            }
            if(printGhosts.Count==0)return;
            foreach(var p in printGhosts)
            {
                if(retain)p.Root.gameObject.SetActive(false);
                else p.Dispose();
            }
            if(!retain)
            {
                printGhosts.Clear();
                priorDrawing=0;
                surveyDraft.Reset(game.Local);
            }
        }

        void Preview()
        {
            if(selecting)
            {
                ClearPreview(false);
                FrameSelection();
                return;
            }
            if(printing)
            {
                if(preview!=null){preview.Dispose();preview=null;}
                FramePlan();
                return;
            }
            if(printGhosts.Count>0)ClearPreview(false);
            if(placed && moving==0 && lastBuilt==guide.at)
            {
                ClearPreview(true);
                warning=null;
                Outline(guide,Chalk,.87f);
                return;
            }
            placed=false;
            bool aboard=game.State.players[game.Local].boat;
            warning=aboard?"works.pilot":Check(game.Local,guide,moving);
            var item=picked!=0?ById(picked):null;
            if(item!=null)Outline(item,Chalk,.83f);
            if(aboard)
            {
                if(preview!=null)ClearPreview(false);
                return;
            }
            if(preview==null || !Equivalent(preview,guide))
            {
                preview?.Dispose();
                preview=new WharfArt(root,Terrain,guide.Copy(),true);
            }
            preview.Root.gameObject.SetActive(true);
            preview.Show(Terrain,guide,warning==null);
            Color tint=warning==null?SeaInk:Wrong;
            float y=Baseline(guide);
            if(Grid && !guide.Appliance && !manual)Ticks(guide.at,y);
            Outline(guide,tint,.91f);
            int size=guide.type==Works.TidePump?2:1;
            var tip=(guide.at+guide.Forward*(guide.Half.y+.55f*size)).Up(y);
            var tail=tip-guide.Forward.Up(0)*.47f;
            lines.Line(tail,tip,.058f,tint);
            for(int k=-1;k<=1;k+=2)lines.Line(tip,tail+guide.Axis.Up(0)*(.26f*k),.062f,tint);
            if(guide.type==Works.TidePump)
            {
                Pipe(guide.Inlet,SeaInk);
                Pipe(guide.Outlet,Chalk);
            }
            void Pipe(Vector2 pipe,Color tone)
            {
                float h=Max(Level(pipe),Terrain.Ground(pipe))+.09f;
                lines.Line(guide.at.Up(y),pipe.Up(y),.068f,tone);
                lines.Line(pipe.Up(y),pipe.Up(h),.056f,tone);
                lines.Ring(pipe.Up(h),0,360,.31f,.052f,tone,.94f);
            }
        }

        static bool Equivalent(WharfArt art,Wharf w)=>art.source.type==w.type &&
            art.source.dye==w.dye && art.source.lift==w.lift;

        float Baseline(Wharf w)=>Max(Max(.57f,WharfArt.Top(Terrain,w)),Terrain.Ground(w.at))+.066f;

        void Ticks(Vector2 at,float y)
        {
            var origin=new Vector2(Round(at.x),Round(at.y));
            for(int x=-3;x<=3;x++)
            for(int z=-3;z<=3;z++)
            {
                var p=(origin+new Vector2(x,z)).Up(y);
                float a=.48f-.019f*(x*x+z*z);
                lines.Line(p-Vector3.right*.093f,p+Vector3.right*.093f,.027f,SeaInk,a);
                lines.Line(p-Vector3.forward*.093f,p+Vector3.forward*.093f,.027f,SeaInk,a);
            }
        }

        void Outline(Wharf w,Color tint,float a)
        {
            Vector2 x=w.Axis*(w.Half.x+.044f),z=w.Forward*(w.Half.y+.044f);
            float y=Baseline(w);
            for(int k=-1;k<=1;k+=2)
            {
                lines.Line((w.at+x*k-z).Up(y),(w.at+x*k+z).Up(y),.049f,tint,a);
                lines.Line((w.at-x+z*k).Up(y),(w.at+x+z*k).Up(y),.049f,tint,a);
                if(w.Joint)lines.Ring((w.at+x*k).Up(y),0,360,.105f,.05f,Chalk,.96f,12);
            }
        }

        void FrameSelection()
        {
            areaCount=0;
            var lo=Vector2.Min(corner,guide.at)-Vector2.one*.1f;
            var hi=Vector2.Max(corner,guide.at)+Vector2.one*.1f;
            float y=Max(Ocean+.13f,Max(Terrain.Ground(lo),Terrain.Ground(hi))+.19f);
            foreach(var w in State.works)
            {
                if(w.at.x<lo.x || w.at.y<lo.y || w.at.x>hi.x || w.at.y>hi.y)continue;
                Outline(w,Chalk,.92f);
                areaCount++;
            }
            var tone=areaCount==0 || areaCount>TideState.Sheet?Wrong:SeaInk;
            var a=new Vector2(lo.x,hi.y).Up(y);
            var b=new Vector2(hi.x,lo.y).Up(y);
            lines.Line(lo.Up(y),a,.058f,tone);
            lines.Line(a,hi.Up(y),.058f,tone);
            lines.Line(hi.Up(y),b,.058f,tone);
            lines.Line(b,lo.Up(y),.058f,tone);
        }

        void FramePlan()
        {
            int mode=transplant?11:8;
            bool moved=priorDrawing!=State.drawing || priorAngle!=requestedYaw || priorMode!=mode ||
                lastPrint!=guide.at || priorEdit!=State.revision || printGhosts.Count==0;
            // Occupancy can change under a stationary pointer. The host checks every submitted order again.
            if(moved || Time.unscaledTime-draftedAt>.095f)
            {
                surveyDraft.Reset(game.Local);
                var command=new WorksInput{command=mode,at=guide.at,yaw=requestedYaw,basis=planBasis};
                warning=Print(surveyDraft,command,spare)??Allowed(surveyDraft);
                reused=transplant?0:State.Reused(surveyDraft.added);
                priorDrawing=State.drawing;
                priorEdit=State.revision;
                priorAngle=requestedYaw;
                lastPrint=guide.at;
                draftedAt=Time.unscaledTime;
                priorMode=mode;
            }
            while(printGhosts.Count>surveyDraft.added.Count)
            {
                int index=printGhosts.Count-1;
                printGhosts[index].Dispose();
                printGhosts.RemoveAt(index);
            }
            for(int i=0;i<surveyDraft.added.Count;i++)
            {
                var w=surveyDraft.added[i];
                if(i==printGhosts.Count)printGhosts.Add(new WharfArt(root,Terrain,w.Copy(),true));
                else if(!Equivalent(printGhosts[i],w))
                {
                    printGhosts[i].Dispose();
                    printGhosts[i]=new WharfArt(root,Terrain,w.Copy(),true);
                }
                printGhosts[i].Root.gameObject.SetActive(true);
                printGhosts[i].Show(Terrain,w,warning==null);
                if(w.tier==0)Outline(w,warning==null?SeaInk:Wrong,.74f);
            }
        }
    }
}
