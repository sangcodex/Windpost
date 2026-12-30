using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator QuayRevisit()
        {
            Tap("hunt");hunt.Select(1);
            var world=hunt.World;
            var old=(float[])world.field.bed.Clone();
            hunt.Begin(false,false,false);
            yield return Wait(19);
            var s=hunt.State;
            s.fight.enemies[0].hp=0;
            for(int i=1;i<=4;i++)hunt.Story(i);
            var mill=world.town.map.lots.Find(o=>o.kind==Kind.Windmill);
            var cottage=world.town.map.lots.Find(o=>o.kind==Kind.Cottage && o.at.y>0);
            for(int i=0;i<old.Length;i++)Check(old[i]==world.field.bed[i],"Moved the tide line");
            Vector2 c=cottage.at;
            var edge=c;
            float passage=100;
            for(int i=0;i<131;i++)
                for(int j=0;j<2;j++)
                    for(int sign=-1;sign<=1;sign+=2)
                    {
                        float u=i/65f-1;
                        var local=cottage.MainSize*(j==0?new Vector2(u,sign):new Vector2(sign,u))*.5f;
                        var test=c+local.Turn(cottage.yaw);
                        float gap=mill.Distance(test);
                        if(gap>=passage)continue;
                        edge=test;
                        passage=gap;
                    }
            float height=0,low=3;
            int count=0;
            foreach(var o in world.town.map.lots)
            {
                if(!o.kind.Soft() && mill.Distance(o.at)<6.5f)
                    Debug.Log($"RUNE_LOT {Models.PathFor(o.kind,o.variant)} {o.at.x:F6} {o.altitude:F6} {o.at.y:F6} {o.yaw:F2} {o.Scale.x:F6} {o.Scale.y:F6}");
                if(o!=mill && !o.kind.Soft() && mill.Distance(o.at)<2)
                {
                    Debug.Log($"RUNE_NEAR {o.kind} {o.at:F3} d={mill.Distance(o.at):F3}");
                    count++;
                }
            }
            for(int j=0;j<48;j++)
            {
                float y=world.field.Ground(mill.at+Vector2.up.Turn(7.5f*j)*2.85f)-mill.altitude;
                height=Max(height,y);low=Min(low,y);
            }
            var root=world.models.Get(mill.id);
            var level=root.GetComponent<LODGroup>();
            Debug.Log($"RUNE_MILL at={mill.at:F3} altitude={mill.altitude:F5} cottage={cottage.altitude:F5} edge={edge:F3} gap={passage:F4} spread={low:F4}..{height:F4} other={count} lod={level.lodCount}");
            Check(s.keep.yard==1 && passage>1.38f && level.lodCount==2,"Crowded land");
            var middle=edge+(mill.at-edge).normalized*(passage*.5f);
            var tangent=(mill.at-edge).normalized.Turn(90);
            var first=middle-tangent*2.235f;
            yield return AtCoast(first.x,first.y,-120,-17);
            yield return WalkTo(middle.x,middle.y);
            yield return Still("01-gap",12);
            var second=middle+tangent*2.235f;
            yield return WalkTo(second.x,second.y);
            yield return AtCoast(-22.64f,19.604f,150,-29);
            var sails=root.GetComponentsInChildren<Transform>();
            int pair=0;
            foreach(var part in sails)if(part.name=="Sails")pair++;
            level.ForceLOD(0);
            yield return Still("02-sails",18);
            level.ForceLOD(1);
            yield return Still("03-sails",6);
            level.ForceLOD(-1);
            Check(pair==2,"Missing vanes");
            float arc=0;
            var blades=Art.Find(root,"Sails");
            float angle=blades.localEulerAngles.z;
            for(int j=0;j<619;j++)
            {
                yield return Wait(1);
                float z=blades.localEulerAngles.z;
                arc+=Abs(DeltaAngle(angle,z));angle=z;
                if(j==251 || j==367 || j==487)yield return Still("04-wheel-"+j,1);
            }
            Check(arc>360,"Stopped sails "+arc);
            yield return AtCoast(-13.597f,13.456f,-85,-8);
            yield return Still("05-terrain",19);

            Debug.Log("RUNE_FIXTURE both edges of the upstairs window in the clear and in a squall");
            hunt.Warp(0,new Vector3(7.273f,424.078f,7.543f));
            s.time=41;
            PlugIn();yield return Wait(12);
            yield return LeanThrough("06-clear");
            Unplug();
            yield return WalkTo(7.115f,7.543f,424,.025f);
            PlugIn();yield return Wait(10);
            yield return LeanThrough("07-west");
            s.time=647.5f;
            yield return Wait(97);
            yield return LeanThrough("08-night");
            Unplug();
            yield return WalkTo(7.273f,7.543f,424,.025f);
            PlugIn();yield return Wait(12);
            yield return LeanThrough("09-wet");
            Unplug();
            Check(s.Valid(),"State after changing hours");

            Debug.Log("RUNE_FIXTURE legacy actor standing on the proposed mill site");
            var resume=new HuntState();
            resume.players[0].pos=world.field.Place(new Vector2(-21.734f,14.41f));
            Quay.Refit(world,resume);
            Check(resume.keep.yard==2 && mill.at==new Vector2(-18,14) && mill.Distance(resume.players[0].pos.Flat())>.4f,
                "Legacy mill over actor");
            Quay.Refit(world,s);
            Check(mill.at.x< -19.4f && mill.size==Kind.Windmill.Extent(),"Return to present");
            Debug.Log($"RUNE_LOOKOUT_OK sailing={arc:F1} heights={mill.altitude:F4}/{cottage.altitude:F4} width={passage:F3} legacy={resume.keep.yard}");
        }
    }
}
