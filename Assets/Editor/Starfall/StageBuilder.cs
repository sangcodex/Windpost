using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Windpost.Editor
{
    public static partial class Forge
    {
        const string Stage="Assets/Scenes/CharacterShowcase.unity";

        public static void Starfall()
        {
            const string target="Assets/Characters/Prefabs";
            Directory.CreateDirectory(target);
            AssetDatabase.Refresh();
            for(int i=StarfallWardrobe.LegacyCount;i<StarfallWardrobe.Count;i++)
            {
                var source=Resources.Load<GameObject>(StarfallWardrobe.Look(i).Prefab);
                var item=(GameObject)PrefabUtility.InstantiatePrefab(source);
                var actor=item.GetComponent<ExpeditionKit>();
                if(!actor || !item.GetComponent<Animator>().avatar.isValid || actor.clips.Length!=28 ||
                    actor.face.sharedMesh.blendShapeCount<10 || actor.bones.Length<50 ||
                    actor.far.sharedMesh.GetIndexCount(0)>=actor.garment.sharedMesh.GetIndexCount(0))
                    throw new InvalidDataException("Bad skin "+source.name);
                PrefabUtility.SaveAsPrefabAsset(item,target+"/"+source.name+".prefab");
                UnityEngine.Object.DestroyImmediate(item);
            }
            if(!File.Exists(Stage))
            {
                var stage=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
                new GameObject("Character Showcase").AddComponent<CharacterShowcase>();
                if(!EditorSceneManager.SaveScene(stage,Stage))throw new IOException(Stage);
            }
            AssetDatabase.SaveAssets();
            Debug.Log($"STARFALL_IMPORT_OK prefabs={StarfallWardrobe.Count-StarfallWardrobe.LegacyCount}");
        }

        public static void StageMac()
        {
            Starfall();
            var report=BuildPipeline.BuildPlayer(new[]{Stage},"build/Showcase.app",BuildTarget.StandaloneOSX,BuildOptions.None);
            if(report.summary.result!=BuildResult.Succeeded || report.summary.totalErrors>0)
                throw new InvalidOperationException("Stage build failed");
        }
    }
}
