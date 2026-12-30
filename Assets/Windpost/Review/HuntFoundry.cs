using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        static WorksInput Adjust(Wharf w,int operation)=>new WorksInput
        {
            kind=(int)w.type,command=operation,target=w.id,at=w.at
        };

        IEnumerator Job(GearAction job,int item=0)
        {
            int before=Traveler.gear.revision;
            var order=new GearOrder{action=job,revision=before,item=item,slot=Traveler.weapon};
            hunt.Driven=new HuntInput{gear=order};
            yield return Wait(4);
            Check(Traveler.gear.revision!=before,"Job "+job+" failed "+Traveler.notice+" "+hunt.Station(Traveler));
        }

        IEnumerator HuntFoundry()
        {
            Tap("hunt");
            hunt.Select(4,4,1);
            hunt.Begin(false,false,false);
            yield return Wait(13);
            var s=hunt.State;
            var h=Traveler;
            var t=s.tide;
            var sea=hunt.Tides;
            var start=h.pos;
            int meshes=0,shapes=0;
            bool[] covered=new bool[Wharf.KitSize];
            IEnumerator Fit(Works type,float x,float z,int yaw=0,int tier=0)
            {
                yield return Design(Part(type,x,z,yaw,tier));
                var w=t.works[^1];
                PlotAnchor tag=null;
                foreach(var part in hunt.Root.GetComponentsInChildren<PlotAnchor>())
                    if(part.Art.source.id==w.id)tag=part;
                Check(w.type==type && tag!=null && tag.Art!=null,"No marker");
                int count=tag.GetComponentsInChildren<MeshRenderer>().Length;
                int solids=tag.GetComponentsInChildren<Collider>().Length;
                Check(count>0 && solids>0 && (tag.transform.position-w.at.Up(WharfArt.Top(hunt.World.field,w))).sqrMagnitude<.00001f,
                    "Missing art or physical body for "+type);
                Check(s.Valid() && Wharf.Sound(t.works),"Unsafe assembly "+type);
                if(covered[(int)type])yield break;
                covered[(int)type]=true;
                shapes+=solids;
                meshes+=count;
            }
            IEnumerator RemoveAll()
            {
                if(h.AtRest)yield return ActionAt();
                hunt.Warp(0,start);yield return Wait(3);
                while(t.works.Count>0)yield return Design(Adjust(t.works[^1],2));
            }
            yield return Fit(Dam,6,24);
            yield return Fit(ChainGate,10,24);
            var gate=t.works[1];
            Check(sea.Sealed,"Chain seal");
            yield return Fit(OakFloor,8,21);
            var deck=t.works[^1];
            yield return Fit(TidePump,8,22);
            var pump=t.works[^1];
            hunt.Warp(0,new Vector3(8,deck.Elevation+.043f,19.93f));
            hunt.CameraYaw=0;
            yield return Wait(5);
            yield return WalkTo(8,20.31f,deck.Elevation,.06f);
            Check(sea.Home(h)==pump,"Pump target "+hunt.Prompt+" at "+h.pos);
            float before=sea.PoolLevel;
            yield return ActionAt();
            yield return Still("01-sluice",22);
            Check(pump.open && pump.wear>0,"Pump start "+h.notice);
            yield return Wait(427);
            float drained=sea.PoolLevel;
            Debug.Log($"RUNE_PUMP retained={before:F3} after={drained:F3} ocean={sea.Ocean:F3} spin={pump.spin:F2} flow={pump.aperture:F2}");
            Check(sea.Sealed && pump.spin>1 && drained<sea.Ocean-.025f && before-drained>.15f,"Pump had no effect");
            yield return ActionAt();
            Check(!pump.open,"Pump stop");
            yield return Design(Adjust(pump,13));
            yield return Design(Adjust(pump,13),"works.sound");
            yield return Design(Adjust(gate,3));
            yield return Still("02-chains",52);
            Check(!sea.Sealed && gate.open && gate.aperture==1 && gate.wear==1,"Open chain gate");
            yield return Design(Adjust(gate,3));
            yield return Wait(50);
            Check(sea.Sealed && gate.aperture==0,"Close chain gate");
            yield return Design(Adjust(gate,13));
            Check(s.wood==80-deck.Cost-gate.Cost-pump.Cost-t.works[0].Cost-2,"Repair spending");
            yield return RemoveAll();
            Check(s.wood==78,"Partial refund of repair");

            yield return Fit(Drawbridge,-8,22);
            var bridge=t.works[0];
            hunt.Warp(0,bridge.at.Up(bridge.Elevation+.06f));
            yield return Wait(8);
            yield return Design(Adjust(bridge,3),"works.obstructed");
            hunt.Warp(0,start);
            yield return Design(Adjust(bridge,3));
            hunt.ViewBuild=true;
            yield return Still("03-bridge",60);
            hunt.ViewBuild=false;
            Check(bridge.open && bridge.aperture==1,"Raised bridge");
            yield return Design(Adjust(bridge,3));
            yield return Wait(59);
            Check(bridge.aperture==0,"Lowered bridge");
            yield return RemoveAll();

            // Each part is commissioned once on its intended class of support.
            foreach(var type in new[]{Gate,Pier,Walk,Weir,Stone,Shelter,Wall,SquareTower,RoundTower,Battlement,CausewayBeam,Beacon,PierHead})
            {
                yield return Fit(type,-8,23);
                if(type==SquareTower || type==RoundTower)
                {
                    float level=t.works[0].Elevation;
                    yield return Fit(OakFloor,-8,27);
                    hunt.Warp(0,new Vector3(-8,level+.08f,26.67f));
                    hunt.CameraYaw=180;
                    yield return Wait(9);
                    yield return WalkTo(-8,22.7f,level);
                    yield return Still(type==SquareTower?"04-tower":"05-lookout",8);
                    yield return WalkTo(-8,26.53f,level);
                }
                if(type==PierHead || type==Pier)Check(sea.Docked,"Ship spawn "+type);
                yield return RemoveAll();
            }
            foreach(var type in new[]{Rail,Lantern,Arch,Bench})
            {
                yield return Fit(type,8,16);
                yield return RemoveAll();
            }
            yield return Fit(StoneFloor,-7,23);
            float floor=t.works[0].Elevation;
            foreach(var type in new[]{OakPanel,OakWindow,OakDoor,StonePanel,StoneWindow,StoneDoor,OakRail})
            {
                yield return Fit(type,-7,25);
                yield return Design(Adjust(t.works[^1],2));
            }
            yield return Fit(OakStair,-7,23);
            yield return Design(Adjust(t.works[^1],2));
            yield return Fit(OakPillar,-9,21);
            yield return Design(Part(Gable,-7,23,0,1),"works.unsupported");
            yield return Fit(OakPillar,-5,21);
            yield return Fit(Gable,-7,23,0,1);
            yield return Design(Adjust(t.works[1],2),"works.bearing");
            yield return Design(Adjust(t.works[^1],2));
            yield return Design(Adjust(t.works[^1],2));
            yield return Design(Adjust(t.works[^1],2));

            h.fish=7;
            int jobs=0;
            for(int n=(int)LampChair;n<Wharf.KitSize;n++)
            {
                var type=(Works)n;
                yield return Fit(type,-7,22.91f);
                var furnishing=t.works[^1];
                hunt.Warp(0,new Vector3(-7,floor+.07f,24.545f));
                h.yaw=hunt.CameraYaw=180;
                yield return Wait(10);
                Check(sea.Home(h)==furnishing,"Unreachable "+type+" at "+h.pos+" prompt="+hunt.Prompt);
                switch(type)
                {
                    case SailChest:
                        yield return Job(GearAction.StoreFish);
                        yield return Job(GearAction.StoreMeal);
                        yield return Job(GearAction.Deposit);
                        Check(s.catchBank==1 && s.mealBank==1 && s.oreBank==1,"Shared cargo");
                        yield return Job(GearAction.TakeFish);
                        yield return Job(GearAction.TakeMeal);
                        yield return Job(GearAction.Withdraw);
                        Check(s.catchBank+s.mealBank+s.oreBank==0,"Shared withdrawal");
                        jobs+=6;break;
                    case FishBooth:yield return Job(GearAction.Barter);jobs++;break;
                    case KilnBench:yield return Job(GearAction.Temper);jobs++;break;
                    case PilotStove:yield return Job(GearAction.Cook);jobs++;break;
                    case PortWardrobe:yield return Job(GearAction.Clothes,0);jobs++;break;
                    default:
                        if(type==StraitTable || type==PantryHutch)h.hp=43;
                        bool sheathed=h.stowed;
                        yield return ActionAt();
                        if(type==LampChair || type==TidemarkBed)
                        {
                            Check(h.AtRest,"Rest "+type);
                            yield return ActionAt();
                        }
                        if(type==BeaconLamp)Check(furnishing.open,"Light");
                        if(type==StraitTable || type==PantryHutch)Check(h.hp==75,"Dining");
                        if(type==HarborBell)Check(h.recorded && h.voice==Voice.Bell,"Chime");
                        if(type==WatchClock)Check(h.notice=="home.low" || h.notice=="home.high","Clock");
                        if(type==RegistryShelf)Check(h.notice=="home.register","Register");
                        if(type==ChartEasel)Check(s.markOwner==0 && s.marker.Flat()==furnishing.at,"Share home");
                        if(type==WatchArmor)Check(h.stowed!=sheathed,"Armor");
                        break;
                }
                hunt.Warp(0,start);
                yield return Wait(5);
                yield return Design(Adjust(furnishing,2));
            }
            yield return RemoveAll();
            Check(s.Valid() && h.level==2 && h.fish==2 && h.ore==2 && h.supplies==5 && h.appearance==0,"Jobs and bank");
            for(int j=0;j<covered.Length;j++)Check(covered[j],"Missing "+(Works)j);
            Check(s.wood==78 && hunt.Save(),"Remainder");
            Debug.Log($"RUNE_FOUNDRY_OK pieces={covered.Length} renderers={meshes} colliders={shapes} jobs={jobs} pump={before-drained:F3} closed=1 repaired=2 towers=2 wood={s.wood}");
        }
    }
}
