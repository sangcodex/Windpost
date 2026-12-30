using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public static class HuntWaterAudit
    {
        static void Require(bool ok,string issue)
        {
            if(!ok)throw new InvalidOperationException("Water audit: "+issue);
        }

        public static void Run()
        {
            var state=new TideState();
            var g=new TideGrid(p=>-2,state);
            var c=new Vector2(-12.5f,9.5f);
            var gate=new Wharf{type=Gate};
            // An eight-metre square, built off-shore, without a natural bank.
            for(int i=0;i<8;i++)state.works.Add(i==0?gate:new Wharf{type=Dam});
            int rotations=0;
            foreach(var origin in new[]{c,new Vector2(7.2f,-2.64f),new Vector2(2,6)})
            for(int yaw=0;yaw<90;yaw++)
            {
                for(int i=0;i<8;i++)
                {
                    var w=state.works[i];
                    w.yaw=yaw+(i/2)*90;
                    w.at=origin+w.Forward*4+w.Axis*(i%2==0?2:-2);
                }
                g.Rebuild(state);
                rotations++;
                Require(g.pools.Count==1 && g.Inside(origin) && g.Area>=56 && g.Area<=72 && g.LockArea==g.Area,
                    "Corner leak at "+origin+" heading "+yaw+" regions "+g.pools.Count+" area "+g.Area);
                if(yaw%15!=0)continue;
                gate.aperture=1;
                g.Rebuild(state);
                Require(!g.Inside(origin) && g.Area==0,"Lock not connected "+yaw);
                gate.aperture=0;
                gate.type=Dam;
                g.Rebuild(state);
                Require(g.Inside(origin) && g.LockArea==0 && g.Area>=56,"No door required for a pool");
                gate.type=Gate;
            }
            // Do not create an inland sea between two crossings of the same centred wall.
            state.works.RemoveRange(1,7);
            gate.at=c;gate.yaw=0;
            g.Rebuild(state);
            Require(g.pools.Count==0,"Phantom enclosed row");
            for(int n=-12;n<=12;n++)
            {
                gate.at=c+new Vector2(n,n*.5f);
                gate.yaw=n*9+110;
                g.Rebuild(state);
                Require(g.pools.Count==0,"Phantom single segment");
            }
            Debug.Log("RUNE_WATER_GEOMETRY squares="+rotations+" solitary=26");
            Runoff();
        }

        static void Runoff()
        {
            static float Coast(Vector2 p)=>p.y<0 || Abs(p.x)>4 && p.y<6?1.2f:-1.6f;
            var state=new TideState();
            var g=new TideGrid(Coast,state);
            var at=new Vector2(2.1f,3.1f);
            var gate=new Wharf{type=Gate,at=new Vector2(2,4)};
            state.works.Add(gate);
            state.works.Add(new Wharf{type=Wall,at=new Vector2(-2,4)});
            g.Rebuild(state);
            for(int n=0;n<384;n++)g.Advance(state);
            Require(g.Current(at).sqrMagnitude<.00000001f,"flow through shut gate");
            int k=TideGrid.Index(at);
            float inside=g.Corner(k,1,TideGrid.N);
            float outside=g.Corner(k+TideGrid.N,1,-TideGrid.N);
            Require(inside-outside>.7f && Abs(inside-g.Level(at))<.0002f,"surface bridged dam");
            gate.open=true;
            gate.aperture=gate.Goal;
            g.Rebuild(state);
            Require(Abs(g.Corner(k,1,TideGrid.N)-g.Corner(k+TideGrid.N,1,-TideGrid.N))<.00001f,
                "discontinuous surface in open lock");
            float speed=g.Current(at).y;
            Require(speed>.15f && g.Current(at+Vector2.up).y>.15f,"Reversed current "+speed);
            gate.notch=1;
            gate.aperture=gate.Goal;
            g.Rebuild(state);
            float slow=g.Current(at).y;
            Require(slow>0 && slow<speed && !g.Inside(at),"Opening did not adjust current");
            var packed=g.Pack();
            state.levels=packed;
            var restored=new TideGrid(Coast,state);
            Require(Abs(restored.Level(at)-g.Level(at))<.00051f &&
                Abs(restored.Current(at).y-slow)<.002f,"Hydraulic load changed");
            float before=restored.Level(at);
            restored.Advance(state);
            Require(restored.Level(at)<before-.03f && restored.Level(at)>restored.Sea,"Aperture flow");
            Debug.Log($"RUNE_WATER_SPEED notch={slow:F3} full={speed:F3}");
        }
    }
}
