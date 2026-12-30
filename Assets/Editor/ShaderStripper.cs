using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Rendering;
using UnityEngine;

namespace Windpost.Editor
{
    /// <summary>Opt-in build shader stripper for unused inference shaders when WP_PLAYER_STRIP=1.</summary>
    public sealed class ShaderStripper : IPreprocessShaders
    {
        const string InferencePackagePrefix = "Packages/com.unity.ai.inference/";
        public int callbackOrder => 0;

        public void OnProcessShader(Shader shader, ShaderSnippetData snippet, IList<ShaderCompilerData> data)
        {
            if (Environment.GetEnvironmentVariable("WP_PLAYER_STRIP") != "1")
                return;
            if (!shader || shader.name.StartsWith("Windpost/", StringComparison.Ordinal))
                return;
            string path = AssetDatabase.GetAssetPath(shader);
            if (!string.IsNullOrEmpty(path) &&
                path.StartsWith(InferencePackagePrefix, StringComparison.Ordinal))
                data.Clear();
        }
    }
}
