using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace Windpost.Editor
{
    public static partial class Forge
    {
        const string CollectionScene="Assets/Scenes/Collection.unity";

        [MenuItem("Windpost/Open the game")]
        static void OpenGame()
        {
            if(EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                EditorSceneManager.OpenScene(Scene);
        }

        [MenuItem("Windpost/Open model collection")]
        static void ShowCollection()
        {
            if(EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                EditorSceneManager.OpenScene(CollectionScene);
        }

        [MenuItem("Windpost/Open Blender source for selection")]
        static void Reveal()
        {
            var asset=Selection.activeGameObject;
            string path=AssetDatabase.GetAssetPath(Selection.activeObject);
            if(!path.EndsWith(".wpm") && asset)path=PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(asset);
            if(path==null || !path.EndsWith(".wpm"))return;
            string model=Path.ChangeExtension(path.Replace("Assets/Resources/Models/","ArtSource/"),"blend");
            if(File.Exists(model))EditorUtility.OpenWithDefaultApp(Path.GetFullPath(model));
        }

        public static void Collection()
        {
            if(!Application.isBatchMode)throw new InvalidOperationException("Generate the collection in a batch editor.");
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var study=new GameObject("Windpost | Original mesh library");
            study.AddComponent<EditorLight>();
            var light=Art.Node("Sun",study.transform).gameObject.AddComponent<Light>();
            light.type=LightType.Directional;
            light.color=new Color(1,.933f,.8f);
            light.intensity=1.17f;
            light.shadows=LightShadows.Soft;
            light.transform.rotation=Quaternion.LookRotation(new Vector3(.51f,-.89f,-.65f));
            RenderSettings.sun=light;
            RenderSettings.ambientMode=AmbientMode.Flat;
            RenderSettings.ambientLight=new Color(.54f,.6f,.64f);
            var camera=Art.Node("Inspector",study.transform).gameObject.AddComponent<Camera>();
            camera.tag="MainCamera";
            camera.transform.position=new Vector3(-3.4f,25,48);
            camera.transform.LookAt(new Vector3(0,2,-7));
            camera.fieldOfView=49;
            camera.backgroundColor=new Color(.83f,.87f,.83f);
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.gameObject.AddComponent<AudioListener>();
            var stage=GameObject.CreatePrimitive(PrimitiveType.Plane);
            stage.name="Clay deck";
            stage.transform.position=new Vector3(0,-.09f,-15);
            stage.transform.localScale=new Vector3(9,1,9);
            const string floorPath="Assets/Settings/StudyFloor.mat";
            var floor=AssetDatabase.LoadAssetAtPath<Material>(floorPath);
            if(!floor)
            {
                floor=new Material(Shader.Find("Universal Render Pipeline/Lit")) {color = new Color(.742f,.781f,.717f)};
                floor.SetFloat("_Smoothness",.14f);
                AssetDatabase.CreateAsset(floor,floorPath);
            }
            stage.GetComponent<MeshRenderer>().sharedMaterial=floor;
            int count=0;
            void Row(string category,string group,string[] keys,float y,float spacing)
            {
                var shelf=new GameObject(category);
                for(int j=0;j<keys.Length;j++)
                {
                    string k=keys[j];
                    string path=$"Assets/Resources/Models/{group}/{k}.wpm";
                    var model=AssetDatabase.LoadAssetAtPath<GameObject>(path);
                    if(!model)throw new FileNotFoundException(path);
                    var item=(GameObject)PrefabUtility.InstantiatePrefab(model,scene);
                    item.transform.SetParent(shelf.transform,false);
                    item.transform.localPosition=new Vector3((j-(keys.Length-1)*.5f)*spacing,0,y);
                    PrefabUtility.RecordPrefabInstancePropertyModifications(item.transform);
                    count++;
                }
            }
            Row("Homes","Architecture",new[]{"Windmill","Court","PostOffice","Cottage","Beacon"},-17,12.35f);
            Row("Extensions","Architecture",new[]{"Waterwheel","Workshop","Conservatory","Pergola"},-7.6f,6);
            Row("Woodland","Botany",new[]{"Cherry","CherryB","Birch","BirchB","Willow","Fir","FirB"},-28,7.4f);
            Row("Harbor","Harbor",new[]{"Dock","Ferry","Skiff","PaperBoat"},-1,6.2f);
            Row("Yard","Scenery",new[]{"Bench","Lamp","Postbox","Fence","Well","Pot","Posy","BridgePost","Garland"},4.2f,3.66f);
            Row("Neighbors","Characters",new[]{"Keeper","Baker","Courier","Florist","Cat","CatNap","CatSit","Tern","Trout"},6.63f,1.45f);
            Row("Garden","Botany",new[]{"Bush","Hydrangea","Meadow","Daisies","Lupine","Grass","Rush","Lotus","RockA","RockB","RockC","MossStone","Nest"},8.9f,2.42f);
            Row("Rooms","Rooms",new[]{"Room","Mailroom","Study","Bakery"},-38,10);
            EditorSceneManager.SaveScene(scene,CollectionScene);
            AssetDatabase.SaveAssets();
            EditorSceneManager.OpenScene(Scene);
            Debug.Log("COLLECTION models="+count);
        }
    }
}
