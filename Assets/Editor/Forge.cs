using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

namespace Windpost.Editor
{
    public static partial class Forge
    {
        const string Root = "Assets/Resources/Materials/";
        const string Scene = "Assets/Scenes/Lake.unity";

        [MenuItem("Windpost/Rebuild surfaces")]
        public static void Surfaces()
        {
            var map = Grain.Get(false);
            foreach (var shader in Resources.LoadAll<Shader>("Shaders").Where(s=>s.name.StartsWith("Windpost/")))
            {
                string key = shader.name.Split('/').Last();
                string path = Root+key+".mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
                bool create = !mat;
                if (create)
                    mat = new Material(shader) { name=key,enableInstancing = true };
                if (mat.HasProperty("_Detail")) mat.SetTexture("_Detail",map);
                foreach (string source in new[]{"rough_wood","rough_plaster_03","sakura_bark","mossy_rock","grass_ground","gravelly_sand","grass_path_2","dry_river_pebbles","mossy_cobblestone"})
                {
                    if(mat.HasProperty("_"+source))
                        mat.SetTexture("_"+source,AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Textures/"+source+".jpg"));
                }
                if (create)
                    AssetDatabase.CreateAsset(mat,path);
                else EditorUtility.SetDirty(mat);
                Debug.Log("SURFACE "+shader.name+" passes="+shader.passCount);
                foreach (var msg in ShaderUtil.GetShaderMessages(shader))
                    Debug.Log("SHADER "+msg.severity+" "+msg.message+" "+msg.file+" L"+msg.line);
            }
            AssetDatabase.SaveAssets();
            foreach (var path in Directory.EnumerateFiles("Assets/Resources/Models","*.wpm",SearchOption.AllDirectories))
            {
                var imported = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                if (!imported || imported.GetComponentsInChildren<MeshRenderer>().Any(r=>!r.sharedMaterial))
                    AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceUpdate);
            }
            Audit();
        }

        public static void Audit()
        {
            int total = 0;
            foreach (var path in Directory.EnumerateFiles("Assets/Resources/Models","*.wpm",SearchOption.AllDirectories))
            {
                GameObject obj = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                if (obj == null) throw new InvalidDataException("Model failed: "+path);
                int tris=0, count=0;
                foreach (MeshFilter f in obj.GetComponentsInChildren<MeshFilter>())
                {
                    Mesh m=f.sharedMesh;
                    if (!m || !m.HasVertexAttribute(VertexAttribute.Color) || !f.GetComponent<Renderer>().sharedMaterial)
                        throw new InvalidDataException("Missing attributes: "+path+" "+f.name);
                    count++;
                    tris+=(int)m.GetIndexCount(0)/3;
                }
                if (tris==0) throw new InvalidDataException(path+" is empty");
                Debug.Log("MODEL "+obj.name+" triangles="+tris+" parts="+count);
                total+=tris;
            }
            Debug.Log("TOTAL_TRIANGLES "+total);
        }

        public static void Catalogue()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            const string path="Assets/Resources/Hunt/Joinery.png";
            HarbourCatalogue.Capture(path);
            AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
            var importer=(TextureImporter)AssetImporter.GetAtPath(path);
            importer.alphaIsTransparency=true;
            importer.npotScale=TextureImporterNPOTScale.None;
            importer.mipmapEnabled=false;
            importer.textureCompression=TextureImporterCompression.Uncompressed;
            importer.SaveAndReimport();
        }

        public static void Studio()
        {
            string[] models = (Environment.GetEnvironmentVariable("WP_STUDY") ?? "Botany/Cherry").Split(',');
            string output = Path.GetFullPath(".local/studio");
            Directory.CreateDirectory(output);
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var cam = new GameObject("Study").AddComponent<Camera>();
            cam.tag = "MainCamera";
            cam.fieldOfView = 35;
            cam.nearClipPlane = .025f;
            cam.farClipPlane = 180;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(.54f,.70f,.71f);
            cam.GetUniversalAdditionalCameraData().renderShadows = true;
            var light = new GameObject("Key").AddComponent<Light>();
            light.type = LightType.Directional;
            light.transform.rotation = Quaternion.LookRotation(new Vector3(.6f,-.91f,-.69f));
            light.color = new Color(1,.936f,.823f);
            light.intensity = 1.24f;
            light.shadows = LightShadows.Soft;
            RenderSettings.sun = light;
            Shader.SetGlobalVector("_BaySky",new Vector4(.55f,.69f,.86f,1));
            Shader.SetGlobalVector("_BayGround",new Vector4(.32f,.214f,.148f,1));
            Shader.SetGlobalVector("_BayClimate",Vector4.zero);
            Shader.SetGlobalVector("_BayWeather",new Vector4(65,0,0,0));
            GameObject floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.GetComponent<MeshRenderer>().sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/Lit")) {
                color = new Color(.64f,.68f,.55f)
            };
            floor.transform.localScale=Vector3.one*20;
            var rt = new RenderTexture(1400,1100,24,RenderTextureFormat.ARGB32) { antiAliasing=4 };
            cam.targetTexture=rt;
            foreach (string key in models)
            {
                var asset = Resources.Load<GameObject>("Models/"+key);
                if (!asset) throw new InvalidDataException("No model "+key);
                GameObject obj = (GameObject)PrefabUtility.InstantiatePrefab(asset);
                var bounds = new Bounds(Vector3.zero,Vector3.zero);
                foreach (var r in obj.GetComponentsInChildren<Renderer>()) bounds.Encapsulate(r.bounds);
                float size=Mathf.Max(bounds.size.x*.93f,bounds.size.z*.93f,bounds.size.y);
                for (int i=0;i<3;i++)
                {
                    var aim = bounds.center+Vector3.up*size*(i==2?.12f:-.015f);
                    var dir = new Vector3(i==1?.84f:-.52f,i==1?.8f:.28f,i==1?-.86f:1);
                    cam.transform.position = aim+dir.normalized*size*(i==2?.96f:1.94f);
                    cam.transform.LookAt(aim);
                    cam.Render();
                    cam.Render();
                    var old = RenderTexture.active;
                    RenderTexture.active=rt;
                    var tex = new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false,false);
                    tex.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
                    tex.Apply();
                    File.WriteAllBytes(Path.Combine(output,asset.name+"-"+i+".png"),tex.EncodeToPNG());
                    RenderTexture.active=old;
                    Object.DestroyImmediate(tex);
                }
                Debug.Log("STUDIO "+key+" "+bounds);
                Object.DestroyImmediate(obj);
            }
            cam.targetTexture=null;
            rt.Release();
            Object.DestroyImmediate(rt);
        }

        public static void Mac() => Build(BuildTarget.StandaloneOSX,"build/Windpost.app");
        public static void TideboundMac() => Build(BuildTarget.StandaloneOSX,"build/Tidebound/Windpost.app");
        public static void HuntMac() => Build(BuildTarget.StandaloneOSX,"build/Hunt/Windpost.app");
        public static void ProfileMac() => Build(BuildTarget.StandaloneOSX,"build/Profile/Windpost.app",BuildOptions.Development);
        public static void Web() => Build(BuildTarget.WebGL,"build/Web");

        static void Build(BuildTarget target,string path,BuildOptions options=BuildOptions.None)
        {
            if (!File.Exists(Scene)) throw new FileNotFoundException(Scene);
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = new[] {Scene},
                locationPathName=path,
                target=target, options=options
            });
            var s=report.summary;
            Debug.Log($"WINDPOST_BUILD {target} {s.result} {s.totalErrors} errors {s.totalWarnings} warnings {s.totalSize} bytes in {s.totalTime.TotalSeconds:F2}s");
            if (s.result!=BuildResult.Succeeded) throw new Exception(s.result.ToString());
        }
    }
}
