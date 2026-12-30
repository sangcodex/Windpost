using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Runs the same solver and serialized levels as the chapter, without changing the player's coast.
    public static class TideAudit
    {
        public static void Run()
        {
            Require(WaterName.Valid("West 7") && WaterName.Valid("\u6f6e\u6c50-07"),"Chinese and Latin names");
            Require(!WaterName.Valid("") && !WaterName.Valid(" --") && !WaterName.Valid("0123456789012") &&
                !WaterName.Valid("a<b>") && !WaterName.Valid("a\nb") && !WaterName.Valid("a\u200bb"),"unsafe harbour names");
            var nursery=new Wharf{type=Works.Pier,stocked=true};
            nursery.Grow(12,true,.8f);
            nursery.Grow(21,false,1.2f);
            nursery.Grow(21,true,.08f);
            Require(nursery.growth==.5f && !nursery.Harvest(),"gate and depth pause growth");
            nursery.Grow(12,true,.8f);
            Require(nursery.Harvest() && !nursery.Harvest() && nursery.stocked,"once per harvest");
            nursery.Grow(24,true,.8f);
            Require(nursery.Harvest(),"brood remains for next harvest");
            static float Coast(Vector2 p)=>p.y<0 || Abs(p.x)>4 && p.y<6?1.2f:-1.6f;
            var state=new TideState();
            var g=new TideGrid(Coast,state);
            var shelter=new Wharf{type=Works.Shelter,at=new Vector2(2,2),id=1};
            var wall=new Wharf{type=Works.Wall,at=new Vector2(-2,4),id=2};
            var arch=new Wharf{type=Works.Arch,at=new Vector2(2,4),id=3};
            var bench=new Wharf{type=Works.Bench,at=new Vector2(3,-1),id=4};
            var homes=new TideState{next=5};
            homes.pattern.AddRange(new[]{shelter,wall,arch,bench});
            Require(homes.Valid() && !wall.Overlaps(arch) && shelter.Overlaps(arch) &&
                wall.Cost+arch.Cost+bench.Cost+shelter.Cost==25,"housing bounds and blueprint cost");
            homes.pattern.Add(new Wharf{type=(Works)Wharf.KitSize});
            Require(!homes.Valid(),"reject unknown components");
            var left=new Vector2(-2,2);var right=new Vector2(2,2);
            var dam=new Wharf{type=Works.Dam,at=new Vector2(-2,4)};
            var gate=new Wharf{type=Works.Gate,at=new Vector2(2,4)};
            var deck=new Wharf{type=Works.Walk,at=dam.at};
            dam.id=1;gate.id=2;
            state.works.Add(dam);
            Require(gate.Snap(new Vector2(2.56f,4.1f),state.works,0)==gate.at,"snap adjoining gate");
            Require(!gate.Overlaps(dam) && gate.Overlaps(gate),"seams and duplicate occupancy");
            var corner=new Wharf{type=Works.Dam,at=new Vector2(0,2),yaw=90};
            Require(!corner.Overlaps(dam),"perpendicular end joints");
            state.works.Clear();
            state.works.Add(gate);
            state.works.Add(deck);
            g.Rebuild(state);
            Require(!g.Inside(left),"walkway cannot hold water");
            state.works[1]=dam;
            g.Rebuild(state);
            Require(g.Area==32 && g.Inside(left),"closed gate encloses a wet coast");
            state.works[1]=arch;
            g.Rebuild(state);
            Require(!g.Inside(left),"open arch must pass water");
            state.works[1]=wall;
            g.Rebuild(state);
            Require(g.Area==32,"fortifications retain water");
            var spare=new Wharf{type=Works.Gate,at=new Vector2(0,12),id=5};
            state.works.Add(spare);
            g.Rebuild(state);
            Require(g.Winch(state,spare.at,false)==gate,"remote selects retained bay over closer gate");
            state.winch=gate.id;
            gate.aperture=1;
            g.Rebuild(state);
            Require(g.Area==0 && g.Winch(state,spare.at,true)==gate,"remote stays on released bay");
            gate.aperture=0;
            state.works.Remove(spare);
            state.works[1]=dam;
            g.Rebuild(state);
            Tick(384);
            Require(Abs(g.Sea+TideGrid.High)<.001f && Abs(g.Level(left)-TideGrid.High)<.001f,"tide retention");
            var middle=new Wharf{type=Works.Gate,at=new Vector2(0,2),yaw=90};
            state.works.Add(middle);
            g.Rebuild(state);
            Require(g.pools.Count==2 && g.Area==16,"independent split");
            gate.aperture=.56f;
            g.Rebuild(state);
            float held=g.Level(right);
            Tick(1);
            Require(g.Level(right)<held && g.Level(right)>g.Sea,"gradual release");
            Tick(55);
            Require(g.Level(right)<g.Level(left)-.16f && !g.Inside(right) && g.Inside(left),"gate affects one pool");
            gate.aperture=0;
            g.Rebuild(state);
            float sum=Volume();
            state.works.Remove(middle);
            g.Rebuild(state);
            Tick(48);
            Require(Abs(Volume()-sum)<.001f && Abs(g.Level(left)-g.Level(right))<.01f,"conservative merge");
            state.levels=g.Pack();
            var loaded=new TideGrid(Coast,state);
            Require(loaded.Area==g.Area && Abs(loaded.Level(left)-g.Level(left))<=.00051f,"water restore");
            state.works.Remove(dam);
            g.Rebuild(state);
            Require(!g.Inside(left),"breach");
            Tick(32);
            state.works.Add(dam);
            g.Rebuild(state);
            Require(g.Area==32,"repair");
            state.works[1]=new Wharf{type=Works.Weir,at=dam.at};
            g.Rebuild(state);
            Tick(246);
            Require(g.Level(left)>.09f && !g.Inside(left),"overtopping a low barrier");
            var dry=new TideGrid(p=>1.1f,new TideState());
            dry.Rebuild(state);
            dry.Advance(state);
            Require(dry.Area==0 && dry.Depth(left)==0,"dry construction");
            void Tick(int steps){for(int k=0;k<steps;k++)g.Advance(state);}
            float Volume()
            {
                float water=0;
                for(int x=-4;x<4;x++)
                for(int z=0;z<4;z++)
                    water+=g.Depth(new Vector2(x+.5f,z+.5f));
                return water;
            }
        }

        static void Require(bool condition,string check)
        {
            if(!condition)throw new InvalidOperationException("Tide audit: "+check);
        }
    }
}
