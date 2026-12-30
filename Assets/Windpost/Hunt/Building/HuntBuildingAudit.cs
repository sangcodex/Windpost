using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public static class HuntBuildingAudit
    {
        static void Require(bool ok,string issue)
        {
            if(!ok)throw new InvalidOperationException("Building audit: "+issue);
        }

        public static void Run()
        {
            CheckPlans();
            CheckPillars();
            CheckCounters();
            CheckPumping();
        }

        static void CheckPlans()
        {
            for(int n=0;n<3;n++)
            {
                var design=PlanBook.Example(n);
                Require(Wharf.Sound(design),"unsupported pattern "+n);
                for(int yaw=0;yaw<360;yaw+=3)
                {
                    var newSite=new List<Wharf>();
                    foreach(var part in design)
                    {
                        var copy=part.Copy();
                        copy.at=new Vector2(4.1f,8.5f)+copy.at.Turn(yaw);
                        copy.yaw=(copy.yaw+yaw)%360;
                        copy.datum+=37;
                        Require(copy.Safe,"out of range");
                        foreach(var old in newSite)
                            Require(!copy.Overlaps(old) && !old.Overlaps(copy),"intersection at "+yaw+" "+copy.type+" and "+old.type);
                        newSite.Add(copy);
                    }
                    newSite.Reverse();
                    Require(Wharf.Sound(newSite),"order-dependent support at "+yaw);
                    newSite.RemoveAt(newSite.Count-1);
                    if(n==0)Require(!Wharf.Sound(newSite),"missing floor");
                }
            }
            var wall=new Wharf{type=Wall};
            var join=new Wharf{type=Dam};
            for(int yaw=0;yaw<=90;yaw++)
            {
                join.yaw=yaw;
                join.at=(wall.Axis-join.Axis)*2;
                if(yaw<=25)Require(wall.Overlaps(join),"nearly parallel overlap");
                if(yaw>=30)Require(!wall.Overlaps(join),"wide corner");
                join.at=(wall.Axis+join.Axis)*2;
                Require(!wall.Overlaps(join),"outward corner");
            }
            var live=new Wharf{type=ChainGate,id=1,dye=3,aperture=.92f,open=true,wear=5,lastUse=1,spin=25};
            var page=new PlanPage();
            page.Store(1,new List<Wharf>{live});
            var stamp=page.items[0];
            Require(page.Valid() && stamp.spin==0 && stamp.wear==0 && stamp.dye==3 && stamp.lastUse==0,"copied runtime state");
            stamp.Transfer(live);
            Require(stamp.open && stamp.wear==5 && stamp.spin==25 && !page.Valid(),"lost gate on recolor");
            live.Copy(stamp);
            Require(page.Valid(),"pooled preview kept gate state");
            stamp.yaw=15;stamp.Transfer(live);
            Require(!stamp.open && stamp.wear==5,"moving restored gate condition");
        }

        static void CheckPillars()
        {
            var t=new TideState();
            var bays=t.works;
            void Place(Works kind,int x,int z,int tier=0)
            {
                bays.Add(new Wharf{id=t.next++,type=kind,at=new Vector2(x,z),datum=68,
                    tier=tier,onDeck=tier>0 || kind==OakPillar});
            }
            Place(OakFloor,8,22);
            Place(OakPillar,7,23);
            Place(OakPillar,9,23);
            Place(OakPillar,8,22);
            Place(OakFloor,8,23,1);
            int count=0;
            void Permute(int start)
            {
                if(start==bays.Count)
                {
                    Require(Wharf.Sound(bays) && t.Valid(),"pillar permutation "+count);
                    count++;
                    return;
                }
                for(int k=start;k<bays.Count;k++)
                {
                    (bays[k],bays[start])=(bays[start],bays[k]);
                    Permute(start+1);
                    (bays[k],bays[start])=(bays[start],bays[k]);
                }
            }
            Permute(0);
            Require(count==120,"pillar coverage");
            bays.RemoveAt(2);
            Require(!Wharf.Sound(bays),"short span accepted");
        }

        static void CheckCounters()
        {
            var t=new TideState{revision=int.MaxValue};
            Require(t.Valid() && t.Changed()==1,"revision wrap");
            for(int i=0;i<TideState.Limit;i++)
                t.works.Add(new Wharf{id=t.next++,type=Lantern,at=new Vector2(i%16-24,i/16)});
            Require(t.Valid(),"building limit");
            var last=t.works[^1];
            last.id=1;
            Require(!t.Valid(),"duplicate id");
            last.id=TideState.Limit;
            t.works.Add(new Wharf{id=t.next++,type=Bench});
            Require(!t.Valid(),"excess works");
            foreach(int v in new[]{int.MinValue,-1,Wharf.KitSize,byte.MaxValue,int.MaxValue})
                Require(!new HuntInput{works=new WorksInput{command=1,kind=v}}.Valid,"unchecked part "+v);
            Require(new WorksInput{command=15,kind=1531}.Safe,"old page");
            Require(!new WorksInput{command=12,dye=4}.Safe && !new WorksInput{command=3,yaw=360}.Safe &&
                !new WorksInput{command=14,basis=-1}.Safe && !new WorksInput{command=2,at=Vector2.positiveInfinity}.Safe,
                "unsafe request");
        }

        static void CheckPumping()
        {
            static float Coast(Vector2 p)=>p.y<0 || Abs(p.x)>4 && p.y<6?1.2f:-1.6f;
            var state=new TideState();
            var g=new TideGrid(Coast,state);
            var gate=new Wharf{type=Gate,at=new Vector2(2,4),aperture=1,open=true};
            var pump=new Wharf{type=TidePump,at=new Vector2(-.5f,2),yaw=90,datum=68,aperture=1};
            state.works.AddRange(new[]{gate,new Wharf{type=Dam,at=new Vector2(-2,4)},
                new Wharf{type=Wall,at=new Vector2(0,2),yaw=90},pump});
            g.Rebuild(state);
            for(int n=0;n<336;n++)g.Advance(state);
            gate.open=false;gate.aperture=0;
            g.Rebuild(state);
            float full=g.Level(pump.Inlet),low=g.Level(pump.Outlet);
            Require(full-low>.4f && g.pools.Count==2 && g.PumpStatus(pump)==null,"independent pools");
            float water=Volume();
            pump.open=true;
            for(int n=0;n<32;n++)g.Advance(state);
            Require(g.Level(pump.Inlet)<full-.18f && g.Level(pump.Outlet)>low+.18f &&
                Abs(Volume()-water)<.0003f && pump.spin>0,"non-conservative pump");
            var stopped=Volume();
            float turn=pump.spin;
            pump.yaw=180;
            Require(g.PumpStatus(pump)=="home.pumpDry","solid rock");
            for(int n=0;n<12;n++)g.Advance(state);
            Require(Abs(Volume()-stopped)<.0003f && pump.spin==turn,"blocked flow");
            pump.at=new Vector2(-2,1);
            pump.yaw=0;
            Require(g.PumpStatus(pump)=="home.pumpDry","dry inlet");

            float Volume()
            {
                float total=0;
                for(int x=-4;x<4;x++)
                for(int z=0;z<4;z++)
                    total+=g.Depth(new Vector2(x+.5f,z+.5f));
                return total;
            }
        }
    }
}
