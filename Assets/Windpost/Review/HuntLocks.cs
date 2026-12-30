using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntLocks()
        {
            HuntWaterAudit.Run();
            HuntBuildingAudit.Run();
            Tap("hunt");hunt.Select(4);
            hunt.Begin(false,false,false);
            hunt.CameraYaw=0;
            yield return Wait(15);
            var s=hunt.State;
            s.stage=7;
            var coast=s.tide;
            var water=hunt.Tides;
            var l=new Vector2(7,32);
            var r=new Vector2(11,32);
            yield return Design(Part(Dam,7,28));
            yield return Design(Part(Dam,11,28));
            yield return Design(Part(Dam,7,36));
            yield return Design(Part(Dam,5,30,90));
            yield return Design(Part(Dam,5,34,90));
            yield return Design(Part(Dam,13,30,90));
            yield return Design(Part(Dam,13,34,90));
            yield return Design(Part(Walk,11,36));
            Check(!water.Sealed && !water.Managed,"Leaking construction sealed the sea");
            yield return Design(Adjust(coast.works[^1],2));
            yield return Design(Part(Dam,11,36));
            Check(water.Sealed && !water.Managed && water.PoolArea==64 && s.stage==7,"Ungated enclosure "+water.PoolArea);
            float both=water.PoolLevel;
            CrewOrder(new WorksInput{command=9,at=l,title="Low 7"});
            yield return Wait(3);
            var upper=coast.works[^1];
            yield return Design(Part(Wall,9,30,90));
            yield return Design(Part(Dam,9,34,90));
            Check(water.PoolArea==32 && !water.Managed && Abs(water.Level(l)-both)<.002f,"Storage on partition");
            CrewOrder(new WorksInput{command=9,at=r,title="North 6"});
            yield return Wait(3);
            Check(coast.names.Count==2,"Independent names");
            yield return Design(Adjust(upper,2));
            Check(water.Sealed && water.PoolArea==32 && s.stage==7,"Partial breach");
            yield return Design(Part(ChainGate,11,36));
            var sluice=coast.works[^1];
            Check(water.Managed && s.stage==8,"Managed enclosure");
            yield return Wait(931);
            Check(both-water.Ocean>.5f,"Ebb difference");
            PlugIn();
            yield return Stroke(Key.B);
            water.PanCamera(new Vector2(9,16));
            yield return Wait(10);
            var point=lens.WorldToScreenPoint(new Vector3(11,1.42f,36));
            yield return PointMouse(point);
            yield return Still("01-valves",4);
            Check(water.SelectedId==sluice.id,"Gate selection "+water.SelectedId);
            yield return Stroke(Key.LeftShift,Key.G);
            yield return Wait(13);
            Check(sluice.Setting==1 && Abs(sluice.aperture-1f/3)<.001f,"Notch "+sluice.aperture);
            yield return Still("02-first",3);
            float leak=water.Current(new Vector2(11.5f,35.5f)).y;
            Check(leak>.004f && water.Level(l)-water.Level(r)>.017f && water.PoolArea==32,
                "Outgoing stream "+leak+" flow="+(water.Level(l)-water.Level(r)));
            yield return Stroke(Key.LeftShift,Key.G);
            yield return Wait(3);
            float partial=sluice.aperture;
            Check(sluice.Setting==2 && partial>1f/3 && partial<2f/3,"Valve not in motion "+partial);
            Unplug();
            Check(hunt.Save(),"Cannot save halfway");
            hunt.Leave();yield return Wait(10);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(3);
            coast=hunt.State.tide;
            water=hunt.Tides;
            Check(hunt.Running && coast.names.Count==2 && coast.names[0].title=="Low 7" &&
                coast.names[1].title=="North 6" && coast.works.Count==10,"Split save");
            sluice=coast.works[^1];
            Check(sluice.Setting==2 && sluice.aperture>partial && sluice.aperture<=2f/3,"Carry notch");
            yield return Wait(21);
            var stale=Adjust(sluice,17);
            stale.basis=1;stale.kind=0;
            yield return Design(stale,"locks.already");
            Check(sluice.Setting==2,"Stale order changed lock");
            yield return Wait(110);
            float left=water.Level(l),right=water.Level(r);
            Check(Abs(left-both)<.002f && right<left-.31f,"Independent water loss "+left+" / "+right);
            yield return Design(Adjust(sluice,3));
            yield return Wait(64);
            Check(water.Managed && !sluice.open && sluice.aperture==0,"Relock");
            float Volume()
            {
                float total=0;
                for(int x=5;x<13;x++)
                for(int z=28;z<36;z++)total+=water.Level(new Vector2(x+.5f,z+.5f));
                return total;
            }
            float volume=Volume();
            yield return Design(Adjust(coast.works.Find(w=>w.type==Wall),2));
            yield return Wait(142);
            float difference=Abs(Volume()-volume);
            Check(water.PoolArea==64 && difference<.0004f && Abs(water.Level(l)-water.Level(r))<.024f,
                "Lost water on merge "+difference+" area="+water.PoolArea);
            yield return Design(Part(Wall,9,30,90));
            Check(water.PoolArea==32,"Separate again");
            Debug.Log($"RUNE_LOCKS_OK cells=64 split=32/32 titles={coast.names.Count} held={left:F3} ebb={right:F3} speed={leak:F4} partial={partial:F3} restored=1 stale=1 drift={difference:F7}");
        }
    }
}
