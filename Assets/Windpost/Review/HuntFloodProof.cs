using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        static bool LoftOrder(TideState state)
        {
            if(state.works.Count!=5)return false;
            for(int k=0;k<5;k++)if(state.works[k].id!=k+1)return false;
            return Wharf.Sound(state.works);
        }

        IEnumerator FloodLoft()
        {
            var world=hunt.State;
            var t=world.tide;
            yield return Design(Part(OakFloor,8,22,0,0,68));
            yield return Design(Part(OakPillar,7,23,0,0,68));
            yield return Design(Part(OakPillar,9,23,0,0,68));
            yield return Design(Part(OakPillar,8,22,0,0,68));
            yield return Design(Part(OakFloor,8,23,0,1,68));
            int balance=world.wood;
            Check(LoftOrder(t) && world.Valid(),"Invalid lower frame");
            yield return Design(new WorksInput{command=7,at=new Vector2(8,23),corner=new Vector2(9,24)});
            Check(t.pattern.Count==2,"Column selection");
            yield return Design(new WorksInput{command=14,basis=t.drawing,at=new Vector2(9,24)});
            Check(t.works.Count==3 && world.Valid() && world.wood>balance,"Partial dismantle");
            yield return Design(new WorksInput{command=4});
            Check(LoftOrder(t) && world.Valid() && world.wood==balance,"Column and deck undo");
        }

        IEnumerator HuntFloodProof()
        {
            Tap("hunt");hunt.Select(4);
            hunt.Begin(false,false,false);
            yield return Wait(12);
            HuntBuildingAudit.Run();
            yield return FloodLoft();
            int wood=hunt.State.wood;
            Check(hunt.Save(),"Loft not saved");
            hunt.Leave();yield return Wait(10);
            Tap("hunt");hunt.Begin(true,false,false);yield return Wait(12);
            Check(LoftOrder(hunt.State.tide) && hunt.State.wood==wood && hunt.State.Valid(),"Loft reload");
            float worst=0;
            int n=0,tests=0;
            var inside=new Vector2(8,21);
            foreach(int mode in new[]{0,1,2,3,4,5})
            {
                var t=new TideState{next=3};
                var left=new Wharf{id=1,type=mode==2 || mode==3?Weir:Dam,lift=mode==3?-1:0,at=new Vector2(6,24)};
                var right=new Wharf{id=2,type=mode==5?ChainGate:Gate,at=new Vector2(10,24)};
                t.works.Add(left);
                t.works.Add(right);
                int notch=mode==1?1:mode==4?3:mode==5?2:0;
                right.notch=notch%3;right.open=notch>0;right.aperture=notch/3f;
                var sea=new TideGrid(hunt.World.field.Ground,t);
                var read=new TideGrid(hunt.World.field.Ground,t);
                int sealedTicks=0;
                for(int tick=0;tick<768;tick++)
                {
                    sea.Advance(t);
                    t.levels=sea.Pack();
                    read.Read(t);read.SetOpenings(t);read.Detect();
                    if(sea.Inside(inside))sealedTicks++;
                    if(sea.Area!=read.Area || sea.LockArea!=read.LockArea || sea.Inside(inside)!=read.Inside(inside))
                        Check(false,$"Flood mode={mode} tick={tick} pond={sea.Area}/{read.Area} lock={sea.LockArea}/{read.LockArea}");
                    for(int j=0;j<8;j++)
                    {
                        int k=TideGrid.Index(new Vector2(4.5f+j,23.5f));
                        float gap=Abs(sea.Corner(k,1,TideGrid.N)-read.Corner(k,1,TideGrid.N));
                        worst=Max(worst,gap);
                        if(gap>.00051f)Check(false,$"Crest opening={mode} tick={tick} col={j} diff={gap}");
                        tests++;
                    }
                    n++;
                    if(tick%48==0)yield return Wait(1);
                }
                Debug.Log($"RUNE_FLOOD_PHASE mode={mode} retained={sealedTicks} wetCorners={tests} worst={worst:F7}");
                if(mode==0)Check(sealedTicks==768,"Closed bay");
                if(mode==1 || mode==4 || mode==5)Check(sealedTicks==0,"Partially or fully open gate");
                if(mode==2 || mode==3)Check(sealedTicks>0 && sealedTicks<768,"Weir transition");
            }
            Debug.Log($"RUNE_FLOOD_OK permutations=120 undo=1 saved=1 wood={wood} snapshots={n} corners={tests} max_mm={worst*1000:F4}");
        }
    }
}
