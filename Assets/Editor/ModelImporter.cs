using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

namespace Windpost.Editor
{
    [ScriptedImporter(3, "wpm")]
    public sealed class ModelImporter : ScriptedImporter
    {
        const string Finish = "Assets/Resources/Materials/Enamel.mat";

        static string Name(BinaryReader r) => Encoding.UTF8.GetString(r.ReadBytes(r.ReadUInt16()));
        static Vector3 Point(BinaryReader r) => new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());

        static Mesh ReadMesh(BinaryReader r, string label)
        {
            int count = r.ReadInt32(), size = r.ReadInt32();
            if (count == 0) return null;
            if (count < 3 || size % 3 != 0 || count > 8000000 || size > 18000000)
                throw new InvalidDataException("Invalid model geometry " + label);
            var vertices = new Vector3[count];
            var normals = new Vector3[count];
            var shading = new Vector4[count];
            var colors = new Color32[count];
            var ids = new int[size];
            for (int i = 0; i < count; i++)
            {
                vertices[i] = Point(r);
                normals[i] = new Vector3(r.ReadInt16(), r.ReadInt16(), r.ReadInt16()) / 32767f;
                colors[i] = new Color32(r.ReadByte(), r.ReadByte(), r.ReadByte(), r.ReadByte());
                shading[i] = new Vector4(Mathf.HalfToFloat(r.ReadUInt16()), Mathf.HalfToFloat(r.ReadUInt16()),
                    r.ReadByte() / 255f, r.ReadByte() / 255f);
            }
            for (int i = 0; i < size; i++) ids[i] = r.ReadInt32();
            var m = new Mesh {
                name = label,
                indexFormat = count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16,
                vertices = vertices, normals = normals, colors32 = colors, triangles = ids
            };
            m.SetUVs(0, shading);
            var bounds = m.bounds;
            bounds.Expand(.22f);
            m.bounds = bounds;
            m.Optimize();
            return m;
        }

        public override void OnImportAsset(AssetImportContext ctx)
        {
            ctx.DependsOnSourceAsset(Finish);
            Material material = AssetDatabase.LoadAssetAtPath<Material>(Finish);
            string name = Path.GetFileNameWithoutExtension(ctx.assetPath);
            using var stream = new GZipStream(File.OpenRead(ctx.assetPath), CompressionMode.Decompress);
            using var buffer = new BufferedStream(stream, 65536);
            using var r = new BinaryReader(buffer);
            if (Encoding.ASCII.GetString(r.ReadBytes(4)) != "WPM3")
                throw new InvalidDataException("Rebake " + name);
            int groups = r.ReadInt32();
            var nodes = new Dictionary<string, GameObject>();
            var parents = new Dictionary<string, string>();
            for (int k = 0; k < groups; k++)
            {
                string key = Name(r);
                parents[key] = Name(r);
                var part = new GameObject(key.Length == 0 ? name : key);
                nodes[key] = part;
                part.transform.localPosition = Point(r);
                Mesh mesh = ReadMesh(r, part.name);
                if (mesh == null) continue;
                ctx.AddObjectToAsset("Surface" + key, mesh);
                part.AddComponent<MeshFilter>().sharedMesh = mesh;
                var renderer = part.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = material;
                renderer.lightProbeUsage = LightProbeUsage.Off;
                renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
                renderer.shadowCastingMode = ShadowCastingMode.TwoSided;
                renderer.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion;
            }
            foreach (var pair in parents)
                if (pair.Key.Length > 0)
                    nodes[pair.Key].transform.SetParent(nodes[pair.Value].transform, false);
            ctx.AddObjectToAsset("Rig", nodes[""]);
            ctx.SetMainObject(nodes[""]);
        }
    }
}
