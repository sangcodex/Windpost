using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        // West of the public ferry. The east inlet remains available to the lock and skiff.
        static List<WorksInput> WestHouse()
        {
            var plan=new List<WorksInput>(48);
            void Add(Works type,float x,float z,int yaw=0,int level=0,int paint=0)
            {
                var order=Part(type,x,z,yaw,level);
                order.dye=paint;
                plan.Add(order);
            }

            // A four-metre approach takes the surveyed datum from the original promenade.
            Add(OakFloor,-7,19);
            Add(StoneFloor,-7,23);
            Add(StoneFloor,-11,23);
            Add(OakFloor,-11,27);
            Add(OakFloor,-7,27);
            Add(OakFloor,-7,31);
            Add(OakFloor,-11,31);

            // Start on the far side so that the open rooms are readable from the water.
            Add(StoneWindow,-11,21,180);
            Add(OakDoor,-7,21,180);
            Add(StoneWindow,-13,23,270);
            Add(OakWindow,-5,23,90);
            Add(OakDoor,-9,23,90);
            Add(TidemarkBed,-11.84f,23.56f,180);
            Add(SailChest,-10.36f,21.68f);
            Add(BeaconLamp,-10.68f,24.28f);
            Add(LampChair,-8.43f,21.9f,70);
            Add(PantryHutch,-5.64f,23,270);
            Add(OakDoor,-7,25);
            Add(BeaconLamp,-5.47f,25.82f);

            // The stair climbs from the seaward landing to the upper gallery.
            Add(OakStair,-11,27,180);
            Add(OakFloor,-11,23,0,1);
            Add(OakFloor,-7,23,0,1);
            Add(OakRail,-11,21,180,1);
            Add(OakRail,-13,23,270,1);
            Add(OakPanel,-7,21,180,1);
            Add(OakWindow,-5,23,90,1);
            Add(OakDoor,-9,23,270,1);
            Add(WatchClock,-7,21.66f,0,1);
            Add(OakWindow,-7,25,0,1);
            Add(Gable,-7,23,0,2,1);
            Add(ChartEasel,-11.49f,22.18f,0,1);
            Add(BeaconLamp,-12.54f,24.46f,0,1);

            // Outside the stair run and door swing, face the dining terrace out to sea.
            Add(OakRail,-13,27,270);
            Add(OakRail,-13,31,270);
            Add(OakRail,-11,33);
            Add(OakRail,-7,33);
            Add(OakRail,-5,31,90);
            Add(OakRail,-5,27,90);
            Add(StraitTable,-7,30.76f);
            Add(LampChair,-7.86f,29.58f,345);
            Add(LampChair,-6.14f,29.58f,15);
            Add(BeaconLamp,-5.48f,32.47f);
            Add(BeaconLamp,-12.52f,32.48f);
            Add(Beacon,-15.18f,30.5f,0,0,3);
            return plan;
        }

        IEnumerator RaiseHomestead(Func<string,float,Action<int,float>,IEnumerator> take,int hz,bool vertical)
        {
            Check(Trial && hunt.Running && hunt.Host && hunt.Link==null && hunt.State.freeCraft &&
                hunt.DirectorEnabled && hz>0,"West house needs an isolated free-build director voyage");
            var orders=WestHouse();
            var tide=hunt.State.tide;
            int first=tide.works.Count;
            int sent=0,accepted=0;
            int wood=hunt.State.wood;
            bool prior=hunt.ViewBuild;
            const float buildSeconds=12,arcSeconds=5;
            void Receipt()
            {
                if(sent==accepted)return;
                var order=orders[accepted];
                if(tide.works.Count!=first+sent)
                    throw new InvalidOperationException($"West house piece {sent} {(Works)order.kind} at {order.at} refused: {Traveler.notice}");
                var placed=tide.works[first+accepted];
                Check((int)placed.type==order.kind && placed.at==order.at &&
                    placed.tier==order.tier && placed.yaw==order.yaw,"Wrong west house module");
                accepted++;
            }

            // Angle zero faces the castle from the water. Keep the roof and outer piles in frame.
            void View(float angle,float elevation,float span,float height,float hour,float progress)
            {
                float fov=vertical?48:38;
                float radius=span*.5f/Tan(fov*.5f*Deg2Rad);
                // Make room on the west side for the light as the upper gallery is completed.
                float deck=SmoothStep(0,1,InverseLerp(.05f,.78f,progress));
                float light=SmoothStep(0,1,InverseLerp(.64f,.94f,progress));
                var target=new Vector3(-9.49f-1.88f*light,height,25.54f+1.44f*deck);
                var offset=Quaternion.Euler(-elevation,angle,0)*Vector3.forward*radius;
                hunt.DirectorJump(target+offset,Quaternion.LookRotation(-offset),fov,hour,0);
            }
            try
            {
                hunt.ViewBuild=true;
                yield return take("homestead",buildSeconds,(i,u)=>{
                    Receipt();
                    // The director owns the lens. Simulation receives one ordinary player order.
                    if(sent<orders.Count && i>=RoundToInt(hz*Lerp(.56f,buildSeconds-.74f,sent/(orders.Count-1f))))
                        hunt.Driven=new HuntInput{works=orders[sent++]};
                    float v=SmoothStep(0,1,u);
                    View(Lerp(52,14,v),Lerp(49,24,v),vertical?Lerp(35,32,v):Lerp(17.5f,16.4f,v),
                        Lerp(1.1f,2.86f,SmoothStep(0,1,InverseLerp(.14f,.71f,u))),Lerp(13.4f,16.75f,v),u);
                });
                Receipt();
                Check(accepted==orders.Count && hunt.State.wood==wood && hunt.State.Valid(),"Invalid west house");
                hunt.ViewBuild=prior;
                yield return take("overlook",arcSeconds,(i,u)=>{
                    float v=SmoothStep(0,1,u);
                    View(Lerp(14,-43,v),Lerp(24,15,v),vertical?Lerp(32,36,v):Lerp(16.4f,17,v),
                        Lerp(2.86f,2.43f,v),Lerp(16.75f,18.81f,v),1);
                });
                Debug.Log($"TIDE_HOME_OK orders={accepted} stair=1 roof=1 beacon=1 wood={wood} vertical={vertical}");
            }
            finally
            {
                hunt.Driven=default;
                hunt.ViewBuild=prior;
            }
        }
    }
}
