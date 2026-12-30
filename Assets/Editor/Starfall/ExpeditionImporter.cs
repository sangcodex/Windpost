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
    [ScriptedImporter(3,"rune")]
    public sealed class ExpeditionImporter : ScriptedImporter
    {
        const string Surface="Assets/Resources/Starfall/Glaze.shader";
        static Vector3 Point(BinaryReader r)=>new(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        static float Half(BinaryReader r)=>Mathf.HalfToFloat(r.ReadUInt16());
        static string Label(BinaryReader r)=>Encoding.UTF8.GetString(r.ReadBytes(r.ReadUInt16()));
        static int Count(BinaryReader r,int maximum)
        {
            int count=r.ReadInt32();
            if((uint)count>maximum)throw new InvalidDataException("Invalid count "+count);
            return count;
        }

        static Mesh Geometry(BinaryReader r,string label,Transform[] skeleton)
        {
            int n=Count(r,500000),length=Count(r,1800000);
            var verts=new Vector3[n];
            var normals=new Vector3[n];
            var colors=new Color32[n];
            var tex=new Vector4[n];
            var ids=new int[length];
            var weights=new BoneWeight[n];
            for(int i=0;i<n;i++)
            {
                verts[i]=Point(r);
                normals[i]=new Vector3(r.ReadInt16(),r.ReadInt16(),r.ReadInt16())/32767f;
                colors[i]=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
                float rough=r.ReadByte()/255f,glow=r.ReadByte()/85f;
                tex[i]=new Vector4(Half(r),Half(r),rough,glow);
                var w=new BoneWeight{
                    boneIndex0=r.ReadByte(),boneIndex1=r.ReadByte(),boneIndex2=r.ReadByte(),boneIndex3=r.ReadByte(),
                    weight0=Half(r),weight1=Half(r),weight2=Half(r),weight3=Half(r)
                };
                if(skeleton!=null && Mathf.Abs(w.weight0+w.weight1+w.weight2+w.weight3-1)>.002f)
                    throw new InvalidDataException($"Bad skin weight at {label}:{i}");
                weights[i]=w;
            }
            for(int j=0;j<length;j++)ids[j]=Count(r,n-1);
            var m=new Mesh{name=label,indexFormat=n>65535?IndexFormat.UInt32:IndexFormat.UInt16,
                vertices=verts,normals=normals,colors32=colors,triangles=ids};
            m.SetUVs(0,tex);
            if(skeleton!=null)
            {
                m.bindposes=Array.ConvertAll(skeleton,b=>b.worldToLocalMatrix);
                m.boneWeights=weights;
            }
            int shapes=Count(r,64);
            for(int i=0;i<shapes;i++)
            {
                string key=Label(r);
                int size=Count(r,n);
                var delta=new Vector3[n];
                for(int j=0;j<size;j++)delta[Count(r,n-1)]=Point(r);
                m.AddBlendShapeFrame(key,100,delta,null,null);
            }
            return m;
        }

        static AnimationClip Clip(BinaryReader r,Transform[] bones,Transform root)
        {
            var clip=new AnimationClip{name=Label(r),legacy=true,frameRate=30};
            int tracks=Count(r,bones.Length);
            for(int j=0;j<tracks;j++)
            {
                var bone=bones[Count(r,bones.Length-1)];
                string path=AnimationUtility.CalculateTransformPath(bone,root);
                int samples=Count(r,4096);
                var keys=new Keyframe[4][];
                for(int a=0;a<4;a++)keys[a]=new Keyframe[samples];
                for(int k=0;k<samples;k++)
                {
                    float t=r.ReadSingle();
                    for(int a=0;a<4;a++)keys[a][k]=new Keyframe(t,r.ReadSingle());
                }
                for(int a=0;a<4;a++)
                {
                    var curve=new AnimationCurve(keys[a]);
                    for(int k=0;k<samples;k++)curve.SmoothTangents(k,0);
                    clip.SetCurve(path,typeof(Transform),"localRotation."+"xyzw"[a],curve);
                }
            }
            clip.EnsureQuaternionContinuity();
            return clip;
        }

        public override void OnImportAsset(AssetImportContext ctx)
        {
            ctx.DependsOnArtifact(Surface);
            var shader=AssetDatabase.LoadAssetAtPath<Shader>(Surface);
            if(!shader)throw new InvalidDataException(Surface);
            var material=new Material(shader){name="Pier glaze"};
            const string fibres="Assets/Resources/Materials/Fibres.asset";
            ctx.DependsOnArtifact(fibres);
            material.SetTexture("_Fibres",AssetDatabase.LoadAssetAtPath<Texture2D>(fibres));
            ctx.AddObjectToAsset("Glaze",material);
            string title=Path.GetFileNameWithoutExtension(ctx.assetPath);
            using var input=new GZipStream(File.OpenRead(ctx.assetPath),CompressionMode.Decompress);
            using var r=new BinaryReader(new BufferedStream(input,65536));
            if(Encoding.ASCII.GetString(r.ReadBytes(4))!="STF1")throw new InvalidDataException(title);
            var model=new GameObject(title);
            var bones=new Transform[Count(r,255)];
            for(int i=0;i<bones.Length;i++)
            {
                var key=Label(r);
                int parent=r.ReadInt32();
                var bone=bones[i]=new GameObject(key).transform;
                bone.SetParent(parent<0?model.transform:bones[parent],false);
                bone.position=Point(r);
            }
            var avatar=AvatarBuilder.BuildGenericAvatar(model,"Root");
            if(!avatar.isValid)throw new InvalidDataException("Invalid Generic rig "+title);
            avatar.name=title+" Avatar";
            ctx.AddObjectToAsset("Avatar",avatar);
            var animator=model.AddComponent<Animator>();
            animator.avatar=avatar;
            animator.applyRootMotion=false;
            animator.enabled=false;
            var kit=model.AddComponent<ExpeditionKit>();
            kit.bones=bones;
            kit.clips=new AnimationClip[Count(r,100)];
            for(int j=0;j<kit.clips.Length;j++)
            {
                var clip=kit.clips[j]=Clip(r,bones,model.transform);
                ctx.AddObjectToAsset(clip.name,clip);
            }
            int count=Count(r,20);
            for(int j=0;j<count;j++)
            {
                string label=Label(r);
                bool rigid=label=="Relic" || label.StartsWith("Orbit",StringComparison.Ordinal);
                var mesh=Geometry(r,label,rigid?null:bones);
                ctx.AddObjectToAsset(label,mesh);
                var node=new GameObject(label);
                node.transform.SetParent(model.transform,false);
                if(rigid)
                {
                    node.AddComponent<MeshFilter>().sharedMesh=mesh;
                    node.AddComponent<MeshRenderer>().sharedMaterial=material;
                    if(label=="Relic")
                    {
                        kit.weapon=node.transform;
                        // The astrolabe has a separate orbit. Blades end at the authored cutting edge.
                        float extent=title=="Lyssia"?1.01f:mesh.bounds.max.y;
                        foreach(var (key,height) in new[]{("BladeRoot",.124f),("BladeTip",extent)})
                        {
                            var mark=new GameObject(key).transform;
                            mark.SetParent(node.transform,false);
                            mark.localPosition=Vector3.up*height;
                        }
                        node.SetActive(false);
                    }
                    else
                    {
                        node.transform.SetParent(kit.weapon,false);
                        node.transform.localPosition=Vector3.up*.785f;
                    }
                    continue;
                }
                var skin=node.AddComponent<SkinnedMeshRenderer>();
                skin.sharedMesh=mesh;
                skin.bones=bones;
                skin.rootBone=bones[1];
                skin.sharedMaterial=material;
                skin.localBounds=new Bounds(Vector3.zero,Vector3.one*3.25f);
                skin.skinnedMotionVectors=false;
                if(label=="Portrait")kit.face=skin;
                if(label=="Mantle")kit.garment=skin;
                if(label=="Distant"){kit.far=skin;skin.enabled=false;}
            }
            ctx.AddObjectToAsset("Actor",model);
            ctx.SetMainObject(model);
            Debug.Log($"STARFALL {title} bones={bones.Length} clips={kit.clips.Length} shapes={kit.face.sharedMesh.blendShapeCount} tris={(kit.face.sharedMesh.triangles.Length+kit.garment.sharedMesh.triangles.Length)/3} lod={kit.far.sharedMesh.triangles.Length/3}");
        }
    }
}
