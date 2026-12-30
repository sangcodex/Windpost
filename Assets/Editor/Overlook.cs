using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Windpost.Editor
{
    public static partial class Forge
    {
        public static void Overlook()
        {
            string dir=Path.GetFullPath(".local/overlook");
            Directory.CreateDirectory(dir);
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var host=new GameObject("Lake study");
            var cam=Art.Node("Survey",host.transform).gameObject.AddComponent<Camera>();
            cam.tag="MainCamera";
            cam.aspect=1.6f;
            var sun=Art.Node("Sun",host.transform).gameObject.AddComponent<Light>();
            var light=new Daylight(host.transform,cam,sun,2);
            light.TiltShift=0;
            var watch=System.Diagnostics.Stopwatch.StartNew();
            var t=Village.New(116,0,true);
            var world=new World(host.transform,t);
            Debug.Log($"STUDY world ms={watch.ElapsedMilliseconds} objects={t.map.lots.Count} plants={world.flora.Samples} spans={world.field.spans.Count} hours={world.models.Chimneys.Count}");
            foreach(var o in t.map.lots)
            {
                if(o.kind.House()) Debug.Log($"HOUSE {o.kind} y={o.altitude:F2} step={o.Door} walk={world.field.CanWalk(o.Door)}");
            }
            foreach(var b in world.field.spans)Debug.Log($"BRIDGE {b.road.id} {b.line[0]} {b.line[b.line.Length-1]}");
            var rt=new RenderTexture(1536,960,24,RenderTextureFormat.ARGB32) {antiAliasing=4};
            cam.targetTexture=rt;
            void Shot(string id,Vector3 pos,Vector3 aim,float fov,float hour,int season)
            {
                float dist=Vector3.Distance(pos,aim);
                cam.transform.position=pos;
                cam.transform.LookAt(aim);
                cam.fieldOfView=fov;
                for(int i=0;i<3;i++)
                {
                    light.Update(hour,season,0,5,dist,dist<19);
                    world.models.Update(.01f,3.42f,hour,light.Night);
                    if(light.Reflecting)light.Mirror.Render();
                    world.flora.Draw(cam,2,season);
                    world.hills.Draw(cam);
                    cam.Render();
                }
                var prev=RenderTexture.active;
                RenderTexture.active=rt;
                var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false,false);
                tex.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
                tex.Apply();
                File.WriteAllBytes(Path.Combine(dir,id+".png"),tex.EncodeToPNG());
                RenderTexture.active=prev;
                Object.DestroyImmediate(tex);
                Debug.Log("SHOT "+id);
            }
            Shot("town",new Vector3(14,28,43),new Vector3(.5f,2,0),36,14.85f,0);
            Shot("harbor",new Vector3(-14,22,38),new Vector3(1,3,0),40,9.85f,1);
            var player=Art.Model("Characters/Courier",host.transform);
            var cat=Art.Model("Characters/Cat",host.transform);
            player.position=world.field.Place(new Vector2(-2.27f,4.54f));
            player.rotation=Quaternion.Euler(0,127,0);
            cat.position=world.field.Place(new Vector2(-2.27f,3.84f));
            cat.rotation=player.rotation;
            Shot("street",new Vector3(-5.99f,3.26f,6.21f),new Vector3(4.85f,3.53f,-3.8f),59,10.3f,0);
            Shot("from-well",new Vector3(9.9f,3.15f,5.48f),new Vector3(4,3.54f,-3.8f),67,15,0);
            Shot("twilight",new Vector3(9,18,36),new Vector3(1,3,0),37,18.4f,2);
            Shot("snow",new Vector3(-16,26,49),new Vector3(0,1,0),36,21,3);
            cam.targetTexture=null;
            rt.Release();
            light.Dispose();
            world.Dispose();
        }
    }
}
