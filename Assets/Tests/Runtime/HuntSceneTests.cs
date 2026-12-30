using System;
using System.Collections;
using System.Reflection;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace Windpost.Tests
{
    public sealed class HuntSceneTests
    {
        [UnityTest]
        public IEnumerator PreviewAndReturnTwiceWithoutReplacingTown()
        {
            yield return SceneManager.LoadSceneAsync("Lake");
            yield return null;
            yield return null;
            Type type=Type.GetType("Windpost.BayGame, Assembly-CSharp",true);
            var bay=UnityEngine.Object.FindFirstObjectByType(type);
            Assert.IsNotNull(bay);
            var field=type.GetField("hunt",BindingFlags.Instance | BindingFlags.NonPublic);
            object world=type.GetProperty("world").GetValue(bay);
            var root=(Transform)world.GetType().GetField("root").GetValue(world);
            for(int i=0;i<2;i++)
            {
                type.GetMethod("Act").Invoke(bay,new object[]{"hunt"});
                yield return null;
                object chapter=field.GetValue(bay);
                Assert.IsFalse(root.gameObject.activeInHierarchy);
                var port=(Transform)chapter.GetType().GetProperty("Root").GetValue(chapter);
                Assert.IsTrue(port.gameObject.activeInHierarchy);
                chapter.GetType().GetField("Exit").SetValue(chapter,true);
                yield return null;
                yield return null;
                Assert.IsTrue(port==null,"Chapter root still in scene");
                Assert.IsNull(field.GetValue(bay));
                Assert.AreSame(world,type.GetProperty("world").GetValue(bay));
                Assert.IsTrue(root.gameObject.activeInHierarchy);
            }
        }
    }
}
