using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace Windpost.Editor
{
    public static partial class Forge
    {
        [MenuItem("Windpost/Generate lake scene")]
        public static void Prepare()
        {
            Surfaces();
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var root=new GameObject("Windpost");
            var app=root.AddComponent<BayGame>();
            var cam=Art.Node("Village Lens",root.transform).gameObject.AddComponent<Camera>();
            cam.tag="MainCamera";
            cam.nearClipPlane=.055f;
            cam.farClipPlane=304;
            cam.fieldOfView=35.5f;
            cam.GetUniversalAdditionalCameraData().renderPostProcessing=true;
            cam.gameObject.AddComponent<AudioListener>();
            cam.transform.position=new Vector3(-14,22,39);
            cam.transform.LookAt(new Vector3(1,3,0));
            app.lens=cam;
            var sun=Art.Node("Afternoon sun",root.transform).gameObject.AddComponent<Light>();
            sun.type=LightType.Directional;
            sun.color=new Color(1,.94f,.83f);
            sun.intensity=1.3f;
            sun.shadows=LightShadows.Soft;
            sun.transform.rotation=Quaternion.Euler(42,-22,0);
            app.sun=sun;
            RenderSettings.sun=sun;
            RenderSettings.skybox=Art.Finish("AlpineSky");
            EditorSceneManager.SaveScene(scene,Scene);
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Scene,true)};
            PlayerSettings.productName="Windpost";
            PlayerSettings.companyName="Windpost Studio";
            PlayerSettings.defaultScreenWidth=1280;
            PlayerSettings.defaultScreenHeight=800;
            PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
            PlayerSettings.resizableWindow=true;
            PlayerSettings.runInBackground=true;
            Icon();
            AssetDatabase.SaveAssets();
            Debug.Log("WINDPOST scene ready");
        }

        public static void Icon()
        {
            const string path="Assets/Brand/Windpost.png";
            var settings=AssetImporter.GetAtPath(path) as TextureImporter;
            if(!settings)throw new System.IO.FileNotFoundException(path);
            if(settings.textureCompression!=TextureImporterCompression.Uncompressed || !settings.alphaIsTransparency)
            {
                settings.textureCompression=TextureImporterCompression.Uncompressed;
                settings.alphaIsTransparency=true;
                settings.maxTextureSize=1024;
                settings.mipmapEnabled=true;
                settings.SaveAndReimport();
            }
            var icon=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            foreach(var target in new[]{NamedBuildTarget.Unknown,NamedBuildTarget.Standalone})
            {
                var sizes=PlayerSettings.GetIconSizes(target,IconKind.Any);
                var images=new Texture2D[Mathf.Max(1,sizes.Length)];
                for(int i=0;i<images.Length;i++)images[i]=icon;
                if(sizes.Length>0 || target==NamedBuildTarget.Unknown)
                    PlayerSettings.SetIcons(target,images,IconKind.Any);
                Debug.Log("ICONS "+target.TargetName+" "+sizes.Length);
            }
            AssetDatabase.SaveAssets();
        }
    }
}
