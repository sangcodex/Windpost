using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        // Compare the posed skin with the actual top triangles of the quilt.
        float HemProbe(Transform kit,int style)
        {
            var quilt=hunt.Motion[0].Quilt;
            var cloth=new Vector3[17,18];
            var top=quilt.GetComponent<MeshFilter>().sharedMesh;
            var pins=top.vertices;
            var faces=top.triangles;
            for(int n=0;n<faces.Length;n+=3)
            {
                var a=pins[faces[n]];var b=pins[faces[n+1]];var c=pins[faces[n+2]];
                if(Vector3.Cross(b-a,c-a).y<.0014f)continue;
                for(int j=0;j<3;j++)
                {
                    var p=pins[faces[n+j]];
                    cloth[RoundToInt(8+p.x/.076f),RoundToInt((p.z-.154f)/.043f)]=p;
                }
            }
            float peak=-1;
            int count=0;
            Vector3 hit=default;
            string layer="";
            void Inspect(Transform joint,Vector3[] vertices)
            {
                var view=quilt.worldToLocalMatrix*joint.localToWorldMatrix;
                foreach(var point in vertices)
                {
                    var v=view.MultiplyPoint3x4(point);
                    if(v.z<.175f || v.z>.865f || Abs(v.x)>.524f)continue;
                    float column=8+v.x/.076f;
                    int i=FloorToInt(column);
                    float t=column-i;
                    float Depth(int row)=>Lerp(cloth[i,row].z,cloth[i+1,row].z,t);
                    int j=Clamp(FloorToInt((v.z-.154f)/.043f),1,15);
                    if(Depth(j)>v.z)j--;else if(Depth(j+1)<v.z)j++;
                    var a=cloth[i,j];var b=cloth[i+1,j];
                    var c=cloth[i+1,j+1];var d=cloth[i,j+1];
                    float diagonal=Lerp(a.z,c.z,t);
                    float baseY=Lerp(a.y,c.y,t);
                    float height=v.z<diagonal?
                        Lerp(Lerp(a.y,b.y,t),baseY,InverseLerp(Depth(j),diagonal,v.z)):
                        Lerp(baseY,Lerp(d.y,c.y,t),InverseLerp(diagonal,Depth(j+1),v.z));
                    float gap=v.y-height;
                    if(gap>0)count++;
                    if(gap<=peak)continue;
                    peak=gap;hit=v;layer=joint.name;
                }
            }
            if(!kit)
            {
                // The hands rest above the blanket. Only the clothed torso
                // and lower body are expected to stay below its surface.
                var body=hunt.Bodies[0];
                foreach(string label in new[]{"Spine","CoatL","CoatR","LegL","LegR","KneeL","KneeR","FootL","FootR"})
                {
                    var joint=body.Joint(label);
                    var source=joint.GetComponent<MeshFilter>().sharedMesh;
                    Check(source.isReadable,"Missing bedding proof vertices "+style+"/"+label);
                    Inspect(joint,source.vertices);
                }
            }
            else
            {
                var mesh=new Mesh();
                foreach(var skin in kit.GetComponentsInChildren<SkinnedMeshRenderer>())
                {
                    if(!skin.enabled)continue;
                    skin.BakeMesh(mesh);
                    Inspect(skin.transform,mesh.vertices);
                }
                Object.Destroy(mesh);
            }
            Debug.Log($"RUNE_QUILT style={style} gap={peak:F5} point={hit:F3} layer={layer} clipped={count}");
            return peak;
        }

        IEnumerator HuntNightcaps()
        {
            Tap("hunt");hunt.Select(0);hunt.Begin(false,false,false);
            yield return Wait(16);
            var s=hunt.State;
            s.stage=10;s.wardrobe.Discover(s.stage);s.fight.enemies[0].hp=0;
            Debug.Log("RUNE_FIXTURE pose fitting at the berth and settee");
            var body=hunt.Bodies[0];
            var face=body.Joint("Head").GetComponent<Renderer>();
            float worst=0;
            for(int i=0;i<StarfallWardrobe.Count;i++)
            {
                Traveler.appearance=i;
                Traveler.weapon=StarfallWardrobe.Look(i).Weapon;
                hunt.Warp(0,new Vector3(9.173f,424.066f,7.185f));
                yield return Wait(13);
                yield return ActionAt();
                Check(Traveler.rest==Resting.Seated,"Seat "+i);
                yield return Wait(21);
                var kit=body.expedition.Kit;
                bool standard=!kit;
                CheckStarfallModel(0);
                Vector3 Hips()=>standard?body.Joint("Body").position:Art.Find(kit.transform,"Hips").position;
                Vector3 Ankle()=>standard?body.Joint("FootL").position:Art.Find(kit.transform,"FootL").position;
                var seat=Hips().y-424;
                var boot=Ankle().y-424;
                yield return Still("seat-"+i.ToString("00"));
                yield return ActionAt();
                hunt.Warp(0,new Vector3(7.635f,424.071f,0));
                yield return Wait(15);yield return ActionAt();
                Check(Traveler.rest==Resting.Asleep && Traveler.notice=="keep.sleep" && s.Valid(),"Berth and save "+i+" "+Traveler.notice);
                if(i==5 || i==0)yield return Still("rise-"+i,8);
                yield return Wait(33);
                yield return Still("sleep-"+i.ToString("00"));
                var pelvis=Hips();
                var head=standard?body.Joint("Head"):Art.Find(kit.transform,"Head");
                var heel=Ankle().y-424;
                float error=Abs(heel-.637f);
                worst=Max(worst,error);
                Check(error<.012f && Abs(boot-.358f)<.034f && Abs(seat-.595f)<.012f,
                    $"Support error {i} heel={heel:F4} footrest={boot:F4} seat={seat:F4}");
                Debug.Log($"RUNE_FIT suit={i} seat={seat:F3} feet={boot:F3} hip={pelvis:F3} heel={heel:F3} chin={head.position:F3}");
                if(standard && i>=StarfallWardrobe.LegacyCount)
                {
                    var blink=body.Joint("Blink");
                    var curls=head.Find("Curls");
                    for(int sample=0;sample<5;sample++)
                    {
                        Check(hunt.Motion[0].RestLook==i && !face.forceRenderingOff &&
                            (!curls || !curls.gameObject.activeSelf) && !body.Joint("Bag").gameObject.activeSelf &&
                            blink.localScale.y<=.1f && CrewSurface(blink),"Named sleeper changed face or opened eyes "+i);
                        yield return Wait(1);
                    }
                    CheckStarfallModel(0);
                }
                else if(standard)
                {
                    var key=HunterLivery.Key(i);
                    var target=Art.Find(Art.Prefab("Quarters/Dreams").transform,key.Substring(key.LastIndexOf('/')+1)+"Asleep");
                    var curls=head.Find("Curls");
                    Check(hunt.Motion[0].RestLook==i && face.forceRenderingOff && !body.Joint("Bag").gameObject.activeSelf &&
                        curls && CrewSurface(curls) && curls.GetComponent<MeshFilter>().sharedMesh==target.GetComponent<MeshFilter>().sharedMesh,
                        "Helmet or wrong head on pillow "+i);
                }
                else
                {
                    int k=kit.face.sharedMesh.GetBlendShapeIndex("BlinkL");
                    Check(k>=0 && kit.face.GetBlendShapeWeight(k)>98,"Eyes open "+i);
                }
                float gap=HemProbe(standard?null:kit.transform,i);
                Check(gap<-.004f && gap>-.42f,"Quilt intersects "+i+" "+gap);
                yield return ActionAt();
                Check(!face.forceRenderingOff && hunt.Motion[0].RestLook==-1 && body.Joint("Bag").gameObject.activeSelf,
                    "Did not wake "+i);
                CheckStarfallModel(0);
            }
            Debug.Log($"RUNE_NIGHTCAPS_OK styles={StarfallWardrobe.Count} heelDeviation={worst:F4}");
        }
    }
}
