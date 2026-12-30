using System;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    // The director owns only camera cues. Voyage data never enters this file.
    [Serializable]
    internal sealed class TideDirectorTrack
    {
        internal const int Count=9;
        public string display="F6",camera="F7",store="F8",recall="F9",controls="F10";
        public float speed=4.5f,response=9f,secondsPerLeg=4f,degreesPerSecond=16f;
        public Cue[] shots=new Cue[Count];
        [NonSerialized] internal Key displayKey,cameraKey,storeKey,recallKey,controlsKey;
        [NonSerialized] internal bool readOnly;

        [Serializable]
        internal struct Cue
        {
            public bool set;
            public Vector3 position,angles;
            public float fov,focus,hour,rain;
            internal readonly Quaternion Rotation=>Quaternion.Euler(angles);

            internal readonly bool Valid()=>!set || (
                position.sqrMagnitude<1000000 && angles.sqrMagnitude<1000000 &&
                fov>=5 && fov<=130 && focus>=0 && focus<=300 &&
                hour>=0 && hour<24 && rain>=0 && rain<=1);

            internal static Cue Between(Cue before,Cue from,Cue to,Cue after,float u)
            {
                Vector3 a=from.position,b=to.position;
                var m=(b-before.position)*.5f;
                var n=(after.position-a)*.5f;
                float v=1-u;
                float blend=SmoothStep(0,1,u);
                return new Cue
                {
                    set=true,
                    position=Vector3.Lerp(a,b,blend)+u*v*(v*m-u*n),
                    angles=Quaternion.Slerp(from.Rotation,to.Rotation,blend).eulerAngles,
                    fov=Lerp(from.fov,to.fov,blend),
                    focus=Lerp(from.focus,to.focus,blend),
                    hour=Repeat(from.hour+DeltaAngle(from.hour*15,to.hour*15)*blend/15,24),
                    rain=Lerp(from.rain,to.rain,blend)
                };
            }
        }

        internal void Validate()
        {
            int used=0;
            Key Bind(string name)
            {
                if(!Enum.TryParse<Key>(name,true,out var key) || (int)key<(int)Key.F1 ||
                    (int)key>(int)Key.F12 || key==Key.F5)throw new InvalidDataException("Use F1 to F12 except F5.");
                int bit=1<<((int)key-(int)Key.F1);
                if((used&bit)!=0)throw new InvalidDataException("Duplicate director key.");
                used|=bit;
                return key;
            }
            displayKey=Bind(display);
            cameraKey=Bind(camera);
            storeKey=Bind(store);
            recallKey=Bind(recall);
            controlsKey=Bind(controls);
            if(!(speed>=.1f && speed<=70 && response>=1 && response<=100 &&
                secondsPerLeg>=.25f && secondsPerLeg<=120 && Abs(degreesPerSecond)<=180 &&
                Abs(degreesPerSecond)>=.1f))throw new InvalidDataException("Invalid director timing.");
            if(shots==null || shots.Length!=Count)throw new InvalidDataException("Nine cue slots required.");
            foreach(var shot in shots)
                if(!shot.Valid())throw new InvalidDataException("Invalid camera cue.");
        }

        internal void Write(string path)
        {
            if(readOnly)throw new InvalidDataException("Repair camera cues before saving.");
            Validate();
            string temp=path+"."+Guid.NewGuid().ToString("N")+".tmp";
            try
            {
                File.WriteAllText(temp,JsonUtility.ToJson(this,true));
                if(File.Exists(path))File.Replace(temp,path,path+".bak");
                else File.Move(temp,path);
            }
            finally
            {
                if(File.Exists(temp))File.Delete(temp);
            }
        }
    }
}
