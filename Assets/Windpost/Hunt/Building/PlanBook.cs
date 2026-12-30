using System;
using System.Collections.Generic;
using UnityEngine;
using static Windpost.Works;

namespace Windpost
{
    [Serializable]
    public sealed class PlanPage
    {
        public int version,author;
        public Wharf[] items=Array.Empty<Wharf>();

        internal bool Valid()
        {
            if(items==null || items.Length>TideState.Sheet || version<0 || (uint)author>1)return false;
            foreach(var w in items)
                if(w==null || !w.Safe || w.id!=0 || w.open || w.stocked || w.growth!=0 || w.netDelay!=0 ||
                    w.aperture!=0 || w.wear!=0 || w.at.sqrMagnitude>961)return false;
            return true;
        }

        internal void Store(int seat,List<Wharf> parts)
        {
            author=seat;
            items=new Wharf[parts.Count];
            for(int j=0;j<parts.Count;j++)items[j]=parts[j].Copy();
            version=version<int.MaxValue?version+1:1;
        }
    }

    [Serializable]
    public sealed class PlanBook
    {
        internal const int Pages=3;
        public PlanPage[] pages={new PlanPage(),new PlanPage(),new PlanPage()};

        internal bool Valid()
        {
            if(pages?.Length!=Pages)return false;
            foreach(var p in pages)if(p==null || !p.Valid())return false;
            return true;
        }

        // A master drawing carries measurements only. All sites still pass through
        // Print, Allowed and the same cost and structural checks as player work.
        internal static List<Wharf> Example(int index)
        {
            var parts=new List<Wharf>();
            void Put(Works type,float x,float z,int yaw=0,int tier=0,int dye=0)
            {
                var w=new Wharf{at=new Vector2(x,z),type=type,yaw=yaw,tier=tier,dye=dye,datum=68};
                w.onDeck=w.Appliance || w.NeedsDeck || tier!=0;
                parts.Add(w);
            }
            if(index==0)
            {
                Put(OakFloor,0,0);
                Put(OakDoor,0,2);
                Put(StoneWindow,-2,0,270);
                Put(OakWindow,2,0,90);
                Put(OakPanel,0,-2,180);
                Put(Gable,0,0,0,1);
                Put(TidemarkBed,1.16f,-.6f);
                Put(SailChest,-1.18f,-1.33f);
                Put(BeaconLamp,-1.47f,-.47f);
            }
            else if(index==1)
            {
                Put(CausewayBeam,0,0);
                Put(PierHead,0,4);
                Put(BeaconLamp,-1.34f,3.12f);
                Put(SailChest,1.27f,2.85f,270);
            }
            else if(index==2)
            {
                Put(StoneFloor,0,-4);
                Put(StoneFloor,0,0);
                Put(SquareTower,0,4);
                Put(OakStair,0,0);
                Put(OakRail,-2,-4,270);
                Put(OakRail,2,-4,90);
                Put(StoneFloor,0,8);
                Put(OakRail,0,10);
            }
            return parts;
        }
    }

    public sealed partial class HuntTides
    {
        bool album;
        int overwrite=-1,expectedLeaf,noticeBefore;
        float askUntil,readUntil;
        WorksInput request;
        internal bool Album=>album;
        internal bool ConfirmPage(int i)=>i==overwrite && Time.time<askUntil;
        internal bool MasterCopy=>State.pattern.Count>0 && State.pattern[0].id==0;

        internal void AskPage(int slot,bool store)
        {
            if(slot<0 || slot>=6)return;
            int version=slot<PlanBook.Pages?State.folio.pages[slot].version:0;
            if(store)
            {
                if(slot>=PlanBook.Pages)return;
                if(State.pattern.Count==0){game.Advise("works.select");return;}
                if(version>0 && (!ConfirmPage(slot) || expectedLeaf!=version))
                {
                    expectedLeaf=version;
                    overwrite=slot;
                    askUntil=Time.time+3;
                    game.Advise("album.confirm");
                    return;
                }
            }
            else if(slot<PlanBook.Pages && version==0){game.Advise("album.empty");return;}
            overwrite=-1;
            request=new WorksInput{command=store?15:16,target=slot,basis=State.drawing,kind=version};
            if(!store)
            {
                noticeBefore=game.State.players[game.Local].noticeId;
                readUntil=Time.time+3;
            }
        }

        void OpenDrawing(Hunter local)
        {
            if(readUntil<=Time.time || noticeBefore==local.noticeId)return;
            readUntil=0;
            if(local.notice!="album.ready")return;
            album=false;
            ClearModes();
            PrintMode();
        }

        void Leaf(int seat,WorksInput c)
        {
            if((uint)c.target>=6 || c.basis!=State.drawing){game.Notify(seat,"works.changed");return;}
            var page=c.target<PlanBook.Pages?State.folio.pages[c.target]:null;
            if(page!=null && page.version!=c.kind){game.Notify(seat,"works.changed");return;}
            if(c.command==15)
            {
                if(page==null || State.pattern.Count==0){game.Notify(seat,"works.select");return;}
                page.Store(seat,State.pattern);
                game.Notify(seat,"album.saved");
            }
            else
            {
                if(page==null)State.pattern=PlanBook.Example(c.target-PlanBook.Pages);
                else if(page.items.Length==0){game.Notify(seat,"album.empty");return;}
                else
                {
                    State.pattern=new List<Wharf>(page.items.Length);
                    foreach(var w in page.items)State.pattern.Add(w.Copy());
                }
                State.designer=seat+1;
                State.drawing=State.drawing<int.MaxValue?State.drawing+1:1;
                game.Notify(seat,"album.ready");
            }
            game.Sound("paper",1.08f);
        }
    }
}
