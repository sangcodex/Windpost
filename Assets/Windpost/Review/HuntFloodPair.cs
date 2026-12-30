using System.Collections;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntFloodPair()
        {
            bool guest=Has("--hunt-guest-flood");
            yield return PairOpen("flood",guest);
            if(!guest)yield return FloodLoft();
            yield return Until("restored beams",()=>Navigator.notice=="works.undo" && LoftOrder(VoyageCoast));
            Check(hunt.State.wood==71 && hunt.State.Valid(),"Remote undo");
            if(guest)CrewOrder(new WorksInput{command=7,at=new Vector2(6,21),corner=new Vector2(10,24)});
            yield return Until("guest survey",()=>VoyageCoast.pattern.Count==5);
            var pond=new Vector2(8,21);
            var farm=new Vector2(6,20);
            if(!guest)
            {
                yield return Design(new WorksInput{command=14,basis=VoyageCoast.drawing,at=new Vector2(10,24)});
                yield return Design(Part(Dam,6,24));
                yield return Design(Part(Pier,6,20));
                yield return Design(Part(Gate,10,24));
                VoyageCoast.clock=36;
                CrewOrder(new WorksInput{command=9,at=pond,title="Wake"});
            }
            Wharf Valve()=>VoyageCoast.works[^1];
            yield return Until("bay restored",()=>VoyageCoast.works.Count==3 && hunt.Tides.PoolArea==36 &&
                hunt.Tides.WaterTitle(pond)=="Wake");
            Check(hunt.State.wood==61,"Undo balance");
            if(guest)
            {
                CrewOrder(Notch(Valve(),1));
                yield return Until("requested notch",()=>Valve().Setting==1);
                yield return PairWalk(10,16);
            }
            else yield return PairWalk(5.1f,16);
            float next=0;
            int comparisons=0;
            var read=new TideGrid(hunt.World.field.Ground,VoyageCoast);
            yield return Until("lowered crest",()=>
            {
                var t=VoyageCoast;
                var level=hunt.Tides.Level(pond);
                if(t.clock>=next)
                {
                    read.Read(t);read.SetOpenings(t);read.Detect();
                    int mm=RoundToInt(1000*level);
                    Debug.Log($"PAIR_LIP time={t.clock:F2} inner={level:F6} ocean={hunt.Tides.Ocean:F4} rise={Valve().aperture:F5} live={hunt.Tides.PoolArea} read={read.Area}");
                    Check(mm==RoundToInt(1000*read.Level(pond)) && hunt.Tides.PoolArea==read.Area,"Stale gate in scene");
                    comparisons++;
                    next=t.clock+1;
                }
                return Valve().Setting==1 && !hunt.Tides.Managed && RoundToInt(level*1000)<=213 && hunt.Tides.Ocean<-.05f;
            },34);
            float retained=hunt.Tides.Level(pond);
            Check(retained>.212f && !hunt.Tides.Sealed && hunt.Tides.WaterTitle(pond)==null,"False seal at notch");
            CrewOrder(new WorksInput{command=10,at=farm});
            yield return Until("open nursery refused",()=>Navigator.notice=="works.pier" && Passenger.notice=="works.pier");
            hunt.CameraYaw=0;
            yield return Still("01-ebb",3);
            if(guest)
            {
                CrewOrder(Notch(Valve(),3));
                yield return Until("passage",()=>Valve().aperture>=.999f);
                yield return PairWalk(10,24);
            }
            yield return Until("under gate",()=>Valve().aperture>=.999f && Passenger.swimming &&
                Valve().Distance(Passenger.pos.Flat())<.09f,24);
            if(!guest)yield return Design(Notch(Valve(),0),"works.obstructed");
            yield return Until("safety catch",()=>Navigator.notice=="works.obstructed");
            Check(Valve().Setting==3 && hunt.Link.Connected,"Gate through swimmer");
            if(guest)
            {
                yield return Still("02-swimmer",3);
                hunt.Link.Disconnect();
            }
            else
            {
                yield return Until("guest offline",()=>!Passenger.active);
                yield return Design(Notch(Valve(),0));
                Check(Valve().Distance(Passenger.pos.Flat())>=.39f && hunt.Save(),"Unsafe position while offline");
            }
            yield return Until("guest clear",()=>hunt.Link.Connected && Passenger.active &&
                Valve().aperture==0 && hunt.Tides.Managed);
            Check(Valve().Distance(Passenger.pos.Flat())>.31f && (Passenger.pos.Flat()-Valve().at).magnitude<2.8f &&
                Passenger.weapon==1 && Passenger.ore==2 && hunt.State.wood==61 && hunt.State.Valid(),"Unsafe arrival");
            Check(hunt.Tides.WaterTitle(pond)=="Wake","Lost water name");
            yield return Still("03-return");
            CrewOrder(new WorksInput{command=10,at=farm});
            yield return Until("safe nursery",()=>Navigator.notice=="works.needfish" && Passenger.notice=="works.needfish");
            string path=Path.Combine(proofDir,"..","hunt-host-flood","invitation");
            if(!guest)
            {
                File.Delete(path);
                hunt.Driven=new HuntInput{mark=true};
            }
            yield return Until("close invitation",()=>hunt.State.markOwner==0);
            if(guest)
            {
                hunt.Leave();yield return Wait(12);
            }
            else
            {
                yield return Until("guest closed",()=>!Passenger.active);
                Check(hunt.Save(),"Empty berth save");
                hunt.Leave();yield return Wait(11);
                Tap("hunt");hunt.Begin(true,false,false);
                yield return Wait(17);
                Check(!Passenger.active && hunt.Tides.Managed && hunt.Tides.WaterTitle(pond)=="Wake" &&
                    Valve().Distance(Passenger.pos.Flat())>.31f,"Single player restore");
                hunt.Leave();yield return Wait(10);
            }
            yield return PairOpen("flood",guest,true);
            Check(hunt.Tides.WaterTitle(pond)=="Wake" && !hunt.Tides.GateOpen && hunt.Tides.Managed &&
                Passenger.weapon==1 && Passenger.ore==2 && hunt.State.wood==61 && hunt.State.Valid(),"Crew reload");
            yield return Still("04-reload");
            Debug.Log($"PAIR_FLOOD_OK seat={hunt.Local} wood={hunt.State.wood} held={retained:F4} comparisons={comparisons} area={hunt.Tides.PoolArea} gap={Valve().Distance(Passenger.pos.Flat()):F3} title=Wake nursery=1 newRoom=1 ping={hunt.Link.Ping} ms");
            yield return Wait(27);
        }
    }
}
