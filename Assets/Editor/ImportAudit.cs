using System;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Windpost.Editor
{
    public static partial class Forge
    {
        public static void LegacyAudit()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            string folder=Environment.GetEnvironmentVariable("WP_LEGACY")??".local/qa-legacy";
            for(int slot=1;slot<=2;slot++)
            {
                var state=JsonUtility.FromJson<Town>(File.ReadAllText(Path.Combine(folder,"Imported-"+slot+".json")));
                var owner=new GameObject("Legacy check");
                var world=new World(owner.transform,state);
                try
                {
                    if(state.legacyRock?.Length!=Field.Count || state.map.lots.Count!=(slot==1?40:95) || world.field.spans.Count==0)
                        throw new InvalidDataException("Converted map did not migrate.");
                    Debug.Log($"MIGRATE slot={slot} lots={state.map.lots.Count} strokes={state.map.strokes.Count} bridges={world.field.spans.Count} actors={state.actors.Count} mail={state.mail.Count} affinity={state.affinity} samples={state.legacyRock.Length}");
                }
                finally {world.Dispose();Object.DestroyImmediate(owner);}
            }
        }
    }
}
