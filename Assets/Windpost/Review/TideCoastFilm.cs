using System;
using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator CoastFilm(Func<string,float,Action<int,float>,IEnumerator> take,int hz,bool vertical,int mode)
        {
            Check(Trial && hunt.DirectorEnabled && !hunt.Running,"Fresh director voyage required");
            hunt.ChooseEntry(1);
            hunt.Select(3,StarfallWardrobe.Drift,HuntMoves.Twins);
            hunt.freeChoice=true;
            hunt.Begin(false,false,false);
            Check(hunt.Running && hunt.Host && hunt.State.freeCraft && hunt.Link==null,"Solo building charter required");
            hunt.SetDirectorDisplay(mode);
            yield return Wait(32);
            if(Has("--shore-leave"))
            {
                yield return FilmExcursions(take,hz,vertical);
                yield break;
            }
            void Lens(Vector3 from,Vector3 to,float fov,float hour)=>
                hunt.DirectorJump(from,Quaternion.LookRotation(to-from),fov,hour,0);
            int Tick(float s)=>RoundToInt(hz*s);
            var bay=hunt.Tides;
            var works=hunt.State.tide.works;
            var coast=hunt.State.tide;
            hunt.Warp(0,new Vector3(6,1.26f,16));
            hunt.Driven=new HuntInput{sheathe=!Traveler.stowed};
            yield return Wait(18);

            // From the morning headland, look straight down the channel to the keep.
            void Dawn(float u)
            {
                var p=vertical?new Vector3(-12+10*u,11-5*u,56-17*u):new Vector3(-29+18*u,15-6*u,53-15*u);
                Lens(p,new Vector3(vertical?.6f:8.4f-6*u,6.3f,5.4f),vertical?57:42,7.06f+.43f*u);
            }
            Dawn(0);
            yield return Wait(20);
            yield return take("headland",5,(i,u)=>Dawn(u));
            if(Has("--raise-house"))
            {
                hunt.DirectorReturn();
                hunt.SetDirectorDisplay(mode);
                yield return RaiseHomestead(take,hz,vertical);
                hunt.DirectorReturn();
                hunt.SetDirectorDisplay(mode);
            }
            hunt.Warp(0,new Vector3(6,1.26f,16));
            hunt.Driven=default;
            yield return Wait(18);
            int baseCount=works.Count;
            yield return take("basin",5.25f,(i,u)=>{
                var p=vertical?new Vector3(6.06f+u*1.32f,13.2f,12.1f):new Vector3(-1.6f+u*5.36f,10.3f-2.86f*u,13.6f+u*.67f);
                Lens(p,new Vector3(8,1.72f,22.88f),vertical?61:47,14.95f);
                if(i==Tick(.55f))hunt.Driven=BuildAt((int)Dam,6,24);
                if(i==Tick(1.55f))hunt.Driven=BuildAt((int)ChainGate,10,24);
                if(i==Tick(2.68f))hunt.Driven=BuildAt((int)Pier,6,20);
            });
            Debug.Log($"COAST_BASIN placed={works.Count-baseCount} pool={bay.PoolArea} sealed={bay.Sealed} dock={bay.Docked} note={Traveler.notice}");
            Check(works.Count==baseCount+3 && bay.Sealed && bay.Docked && bay.PoolArea>0,"Unfinished basin "+Traveler.notice);
            yield return WalkTo(6,19.6f,.68f);
            yield return WalkTo(6.49f,20.5f,.68f);
            yield return ActionAt();
            Check(Traveler.boat,"Boarding failed "+Traveler.notice);
            var gate=works.Find(w=>w.type==ChainGate && w.at==new Vector2(10,24));
            yield return take("sluice",3.55f,(i,u)=>{
                if(i==Tick(.42f))hunt.Driven=BuildAt((int)ChainGate,10,24,3);
                var from=vertical?new Vector3(13.5f,5.67f,37.5f-u*2.5f):new Vector3(17.9f-3.98f*u,5.36f-u*1.17f,34.4f);
                Lens(from,new Vector3(9.35f,3.08f,23.7f),vertical?55:43,16.55f);
            });
            Check(gate!=null && gate.aperture>.9f && bay.GateOpen,"Gate did not open");
            Debug.Log($"COAST_GATE aperture={gate.aperture:F3} vessel={bay.Boat}");
            yield return take("passage",6,(i,u)=>{
                bool side=bay.Boat.x<9.53f && bay.Boat.y<21.5f;
                hunt.Driven=new HuntInput{move=side?Vector2.right:Vector2.up,stroll=side};
                var focus=bay.Boat.Up(.96f);
                var p=Vector3.Lerp(new Vector3(14.3f,7.46f,37.3f),new Vector3(6.78f,6.27f,44.82f),u);
                if(u<.62f)Lens(p,Vector3.Lerp(new Vector3(9.3f,3.1f,23.7f),focus,SmoothStep(0,1,u*1.7f)),vertical?58:43,16.69f);
                else
                {
                    float mix=InverseLerp(.62f,1,u);
                    var bow=Vector3.Lerp(new Vector3(-6.33f,3.42f,12.9f),new Vector3(2.78f,3.15f,17.6f),mix);
                    Lens(focus+bow,focus+Vector3.up*.53f,vertical?53:37,16.69f);
                }
            });
            hunt.Driven=default;
            Debug.Log($"COAST_VOYAGE point={bay.Boat} works={works.Count} hull={coast.hull} board={Traveler.boat}");
            Check(Traveler.boat && bay.Boat.y>29 && coast.hull==100,"Vessel failed to clear the lock");
            hunt.Driven=new HuntInput{jump=true,mark=true};
            yield return Wait(10);
            void Lights(float u)
            {
                var p=vertical?new Vector3(-4+u*9,11+u*6,52+u*19):new Vector3(2-26*u,12+u*9,54+u*18);
                Lens(p,new Vector3(vertical?-4:9+u*8,vertical?9:4.7f,12.82f),vertical?55:41,20.4f);
            }
            Lights(0);
            yield return Wait(22);
            yield return take("evening",5.4f,(i,u)=>Lights(SmoothStep(0,1,u)));
        }
    }
}
