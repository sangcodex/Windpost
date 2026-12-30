using System.Collections.Generic;
using UnityEngine;

namespace Windpost
{
    public sealed class LakeAudio
    {
        readonly AudioSource score, shore, rain, fire;
        readonly AudioSource[] voices = new AudioSource[12];
        readonly Dictionary<string,AudioClip> clips=new Dictionary<string,AudioClip>();
        readonly Preferences prefs;
        readonly Transform parent;
        int index;
        public float Ambience=-1;
        static AudioClip Load(string label)
        {
            var clip=Resources.Load<AudioClip>("Audio/"+label);
            if(!clip)throw new System.IO.FileNotFoundException("Audio/"+label);
            if(clip.loadState==AudioDataLoadState.Unloaded)clip.LoadAudioData();
            return clip;
        }

        public bool Prepared=>score.isPlaying && shore.isPlaying && clips["click"].loadState==AudioDataLoadState.Loaded;

        public LakeAudio(Transform root, Preferences p)
        {
            prefs=p;
            parent=Art.Node("Music and foley",root);
            AudioSource Source(string label,bool loop)
            {
                var audio=Art.Node(label,parent).gameObject.AddComponent<AudioSource>();
                audio.playOnAwake=false;
                audio.loop=loop;
                if(loop)
                {
                    audio.clip=Load(label);
                    audio.volume=0;
                    if(audio.clip.loadState==AudioDataLoadState.Loaded)audio.Play();
                }
                return audio;
            }
            score=Source("lake",true);
            shore=Source("waves",true);
            rain=Source("rain",true);
            fire=Source("fire",true);
            for(int i=0;i<voices.Length;i++)voices[i]=Source("Foley",false);
            foreach(string key in new[]{"build","splash","click","cat","paper","bell","wood","gravel","chime","swords","forge","bow","guard","hurt","thunder","zap","break","howl","drop","whistle","shell","vellum","seal"})
                clips[key]=Load(key);
        }
        public System.Action<string,float,float> Cue;
        public void Sound(string key,float pitch=1,float gain=1)
        {
            if(!clips.TryGetValue(key,out var clip) || !clip || clip.loadState!=AudioDataLoadState.Loaded || prefs.sounds<=.001f)return;
            var v=voices[(index++)%voices.Length];
            v.pitch=pitch;
            v.volume=Mathf.Clamp01(gain*prefs.sounds);
            v.clip=clip;
            v.Play();
            Cue?.Invoke(key,v.pitch,v.volume);
        }

        public void Mix(float dt,bool room,bool pause,bool rainOn)
        {
            void PlayWhenReady(AudioSource track)
            {
                if(!track.isPlaying && track.clip.loadState==AudioDataLoadState.Loaded)track.Play();
            }
            PlayWhenReady(score); PlayWhenReady(shore);
            if(room)PlayWhenReady(fire);
            if(rainOn)PlayWhenReady(rain);
            float goal=prefs.music*(pause?.43f:1);
            score.volume=Mathf.MoveTowards(score.volume,goal,dt*1.7f);
            float ambience=Ambience<0?prefs.sounds:Ambience;
            shore.volume=Mathf.MoveTowards(shore.volume,ambience*(room?.16f:.95f),dt*2.6f);
            fire.volume=Mathf.MoveTowards(fire.volume,room?ambience:0,dt*1.8f);
            if(!room && fire.volume<=.001f && fire.isPlaying)fire.Stop();
            rain.volume=Mathf.MoveTowards(rain.volume,rainOn?(room?.34f:.81f)*ambience:0,dt*1.44f);
            if(!rainOn && rain.volume<=.001f && rain.isPlaying)rain.Stop();
        }
    }
}
