using System;
using NUnit.Framework;
using UnityEngine;

namespace Windpost.Tests
{
    public sealed class HuntSoleTests
    {
        [TestCase("Characters/Courier")]
        [TestCase("Harborfolk/Chixi")]
        [TestCase("Harborfolk/Xiaohe")]
        [TestCase("Harborfolk/MengYan")]
        [TestCase("Harborfolk/Runner")]
        public void BothSolesReachTheGroundDuringGreeting(string outfit)
        {
            var actor=UnityEngine.Object.Instantiate(Resources.Load<GameObject>("Models/"+outfit));
            try
            {
                var type=Type.GetType("Windpost.Pose, Assembly-CSharp",true);
                var pose=Activator.CreateInstance(type,actor.transform,outfit,0f,false);
                var animate=type.GetMethod("Person");
                float error=0;
                foreach(string side in new[]{"L","R"})
                {
                    var foot=(Transform)type.GetMethod("Joint").Invoke(pose,new object[]{"Foot"+side});
                    var vertices=foot.GetComponent<MeshFilter>().sharedMesh.vertices;
                    Assert.Greater(vertices.Length,4);
                    for(int i=0;i<=24;i++)
                    {
                        float t=i/24f;
                        animate.Invoke(pose,new object[]{t,1f/30f,0f,0f,t,false,false});
                        float y=float.PositiveInfinity;
                        foreach(var point in vertices)y=Mathf.Min(y,foot.TransformPoint(point).y);
                        error=Mathf.Max(error,Mathf.Abs(y));
                    }
                }
                Debug.Log($"HUNT_GREETING {outfit} samples=50 maximum={error:F5}");
                Assert.Less(error,.014f);
            }
            finally { UnityEngine.Object.DestroyImmediate(actor); }
        }
    }
}
