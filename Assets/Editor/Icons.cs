using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Windpost.Editor
{
    public static partial class Forge
    {
        [MenuItem("Windpost/Photograph tool icons")]
        public static void Icons()
        {
            const string target="Assets/Resources/Icons";
            Directory.CreateDirectory(target);
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var light=new GameObject("Sun").AddComponent<Light>();
            light.transform.rotation=Quaternion.LookRotation(new Vector3(.57f,-.87f,-.83f));
            light.type=LightType.Directional;
            light.intensity=1.045f;
            light.color=new Color(1,.945f,.841f);
            RenderSettings.sun=light;
            Shader.SetGlobalVector("_BaySky",new Vector4(.49f,.59f,.681f,1));
            Shader.SetGlobalVector("_BayGround",new Vector4(.343f,.233f,.181f,1));
            Shader.SetGlobalVector("_BayClimate",new Vector4(0,0,0,4));
            Shader.SetGlobalVector("_BayWeather",new Vector4(90,0,0,0));
            Shader.SetGlobalVector("_BayHaze",new Vector4(.5f,.66f,.75f,1));
            var camera=new GameObject("Lens").AddComponent<Camera>();
            camera.orthographic=true;
            camera.aspect=1;
            camera.allowHDR=false;
            camera.backgroundColor=new Color(0,0,0,0);
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.GetUniversalAdditionalCameraData().renderShadows=false;
            var rt=new RenderTexture(256,256,24,RenderTextureFormat.ARGB32){antiAliasing=4};
            camera.targetTexture=rt;
            var tex=new Texture2D(256,256,TextureFormat.RGBA32,false,false);
            var original=RenderTexture.active;
            foreach(string file in Directory.EnumerateFiles("Assets/Resources/Models","*.wpm",SearchOption.AllDirectories))
            {
                string key=Path.GetFileNameWithoutExtension(file);
                if(key.Contains("_") || key=="Room")continue;
                var source=AssetDatabase.LoadAssetAtPath<GameObject>(file);
                var item=(GameObject)PrefabUtility.InstantiatePrefab(source);
                Transform sails=Art.Find(item.transform,"Sails");
                if(sails)sails.localEulerAngles=Vector3.forward*26;
                var renderers=item.GetComponentsInChildren<Renderer>();
                Bounds bounds=renderers[0].bounds;
                foreach(var r in renderers)bounds.Encapsulate(r.bounds);
                if(key=="Dock")
                {
                    Vector3 min=bounds.min;
                    min.y=-.69f;
                    bounds.SetMinMax(min,bounds.max);
                }
                var direction=new Vector3(.47f,.379f,1).normalized;
                camera.transform.SetPositionAndRotation(bounds.center+direction*28,Quaternion.LookRotation(-direction));
                Vector2 lo=Vector2.positiveInfinity,hi=Vector2.negativeInfinity;
                foreach(var filter in item.GetComponentsInChildren<MeshFilter>())
                {
                    var matrix=camera.transform.worldToLocalMatrix*filter.transform.localToWorldMatrix;
                    foreach(var vertex in filter.sharedMesh.vertices)
                    {
                        var p=matrix.MultiplyPoint3x4(vertex);
                        lo=Vector2.Min(lo,p);
                        hi=Vector2.Max(hi,p);
                    }
                }
                Vector3 mid=(lo+hi)*.5f;
                camera.transform.position+=camera.transform.TransformDirection(mid);
                camera.orthographicSize=Mathf.Max(hi.x-lo.x,hi.y-lo.y)*.528f;
                camera.Render();
                camera.Render();
                RenderTexture.active=rt;
                tex.ReadPixels(new Rect(0,0,256,256),0,0);
                tex.Apply();
                if(tex.GetPixel(0,0).a>.4f)Debug.LogWarning("Icon background "+key+" is opaque.");
                File.WriteAllBytes(Path.Combine(target,key+".png"),tex.EncodeToPNG());
                Object.DestroyImmediate(item);
                RenderTexture.active=original;
            }
            rt.Release();
            Object.DestroyImmediate(rt); Object.DestroyImmediate(tex);
            AssetDatabase.Refresh();
            Debug.Log("ICONS "+Directory.GetFiles(target,"*.png").Length);
        }
    }
}
