using System;
using System.Collections;
using NUnit.Framework;
using UnityEngine;

namespace Windpost.Tests
{
    // Named test assemblies cannot directly reference the built-in Assembly-CSharp.
    public sealed class HuntSaveTests
    {
        static Type GameType(string name)=>Type.GetType("Windpost."+name+", Assembly-CSharp",true);

        [TestCase("TideAudit")]
        [TestCase("HuntBuildingAudit")]
        [TestCase("HuntWaterAudit")]
        [TestCase("HuntCombatAudit")]
        public void ChapterRules(string suite)
        {
            GameType(suite).GetMethod("Run").Invoke(null,null);
        }

        [Test]
        public void GuestGearAndStorySurviveSnapshot()
        {
            Type type=GameType("HuntState");
            var data=Activator.CreateInstance(type);
            type.GetField("stage").SetValue(data,7);
            type.GetField("guestKnown").SetValue(data,true);
            var seats=type.GetField("players");
            var guest=((IList)seats.GetValue(data))[1];
            var fish=guest.GetType().GetField("fish");
            fish.SetValue(guest,9);
            var copy=JsonUtility.FromJson(JsonUtility.ToJson(data),type);
            Assert.IsTrue((bool)type.GetMethod("Valid").Invoke(copy,null));
            Assert.AreEqual(7,type.GetField("stage").GetValue(copy));
            Assert.AreEqual(true,type.GetField("guestKnown").GetValue(copy));
            Assert.AreEqual(9,fish.GetValue(((IList)seats.GetValue(copy))[1]));
            Assert.AreEqual(0,fish.GetValue(((IList)seats.GetValue(copy))[0]));
        }

        [TestCase("{\"version\":1}")]
        [TestCase("{\"version\":99}")]
        [TestCase("{\"markOwner\":3}")]
        [TestCase("{\"keep\":{\"drain\":2}}")]
        [TestCase("{\"stage\":11}")]
        [TestCase("{\"wood\":-1}")]
        [TestCase("{\"players\":[]}")]
        public void RejectIncompatibleSnapshot(string json)
        {
            Type type=GameType("HuntState");
            var data=Activator.CreateInstance(type);
            JsonUtility.FromJsonOverwrite(json,data);
            Assert.IsFalse((bool)type.GetMethod("Valid").Invoke(data,null));
        }
    }
}
