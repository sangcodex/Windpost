using System;
using System.Collections;
using System.Text;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        // Build against the ordinary planner. Uneven rocks, protected quay paths and the
        // two promontories intentionally reject some sites, as in normal construction.
        IEnumerator HuntEstate()
        {
            Tap("hunt");
            hunt.freeChoice=true;
            hunt.Begin(false,false,false);
            hunt.CameraYaw=0;
            hunt.ViewBuild=true;
            yield return Wait(16);
            var s=hunt.State;
            var t=s.tide;
            int n=0;
            CrewOrder(new WorksInput{command=16,target=3});
            yield return Wait(4);
            float longest=0;
            for(int row=0;row<5 && n<28;row++)
            for(int col=-4;col<=4 && n<28;col++)
            {
                int before=t.works.Count;
                var c=new WorksInput{command=8,basis=t.drawing,at=new Vector2(col*5,20+4.5f*row),yaw=row%2==0?180:0};
                float start=Time.realtimeSinceStartup;
                CrewOrder(c);
                yield return Wait(1);
                longest=Max(longest,(Time.realtimeSinceStartup-start)*1000);
                if(t.works.Count==before)continue;
                n++;
                Check(t.works.Count==n*9 && s.Valid(),"Corrupt mansion "+n);
            }
            Check(n>=18,"Too few buildable plots "+n);
            for(int z=33;z>=18 && t.works.Count<TideState.Limit;z-=2)
            for(int x=24;x>=-24 && t.works.Count<TideState.Limit;x-=2)
            {
                CrewOrder(Part(Lantern,x,z));
                yield return Wait(1);
            }
            // Fall back to connected walkways if the rest of the surge coast lies under water.
            for(int z=36;z>=20 && t.works.Count<TideState.Limit;z-=2)
            foreach(int x in new[]{-24,24,-20,20,-16,16,-12,12,-8,8,-4,4,0})
            {
                if(t.works.Count==TideState.Limit)break;
                CrewOrder(Part(Walk,x,z));
                yield return Wait(1);
            }
            Check(t.works.Count==TideState.Limit && t.revision==n+TideState.Limit-9*n,"Load target "+t.works.Count);
            yield return Design(Part(Dam,3,25),"works.limit");
            int renderers=hunt.Root.GetComponentsInChildren<MeshRenderer>().Length;
            int colliders=hunt.Root.GetComponentsInChildren<Collider>().Length;
            Check(hunt.Save(),"Write dense world");
            int bytes=Encoding.UTF8.GetByteCount(JsonUtility.ToJson(s));
            hunt.State.time=313;
            hunt.Leave();yield return Wait(13);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(16);
            Check(hunt.Running && hunt.State.Valid() && hunt.State.tide.works.Count==TideState.Limit &&
                hunt.State.wood==80 && hunt.Root.GetComponentsInChildren<PlotAnchor>().Length==TideState.Limit,
                "Dense world restore");
            hunt.Warp(0,new Vector3(0,1.25f,16));
            hunt.ViewBuild=true;hunt.CameraYaw=9;
            Time.captureFramerate=0;
            QualitySettings.vSyncCount=0;
            Application.targetFrameRate=-1;
            yield return Still("01-neighbourhood",24);
            yield return Slice("estate");
            Debug.Log($"RUNE_ESTATE_OK houses={n} pieces={t.works.Count} renderers={renderers} colliders={colliders} bytes={bytes} slowest_click_frame_ms={longest:F2} save=1");
        }
    }
}
