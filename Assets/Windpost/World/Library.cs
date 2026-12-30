using System;
using System.IO;
using UnityEngine;

namespace Windpost
{
    [Serializable]
    public sealed class Preferences
    {
        public float music=.67f, sounds=.78f;
        public int quality=2, pace=1;
        public bool fog=true, focus=true;
    }

    public sealed class Library
    {
        readonly string folder;
        readonly string prefix;
        public string Error{get;private set;}
        public Library(bool trial=false,bool tideSettings=false)
        {
            folder=trial?Path.Combine(Application.persistentDataPath,"Proofs"):Application.persistentDataPath;
            if(trial && tideSettings)folder=Path.Combine(folder,"TideSettings");
            prefix=trial?"proof-":"bay-";
            if(!Web)Directory.CreateDirectory(folder);
        }
        static bool Web => Application.platform==RuntimePlatform.WebGLPlayer;
        string Key(int id)=>id==0?"preferences":"slot-"+id;
        string PathOf(string key)=>Path.Combine(folder,key+".json");

        static bool Valid(Town town)
        {
            if(town==null || town.version!=2 || town.map==null || town.map.lots==null || town.map.strokes==null)return false;
            if(town.day<1 || town.serial<1 || town.season<0 || town.season>3 || town.hour<0 || town.hour>=24)return false;
            if(town.map.lots.Count>10000 || town.map.strokes.Count>10000)return false;
            foreach(var o in town.map.lots)
                if(o==null || !Enum.IsDefined(typeof(Kind),o.kind) || o.id<1 || !Field.Inside(o.at) || o.size.x<=0 || o.size.y<=0)return false;
            foreach(var s in town.map.strokes)
                if(s==null || s.points==null || s.points.Length<1 || s.width<.05f || s.width>30 || !Enum.IsDefined(typeof(Ink),s.ink))return false;
            return true;
        }

        string Read(string key)
        {
            if(Web)return PlayerPrefs.GetString(prefix+key,"");
            string path=PathOf(key);
            return File.Exists(path)?File.ReadAllText(path):"";
        }

        bool Write(string key,string payload)
        {
            try
            {
                Error="";
                if(Web)
                {
                    string full=prefix+key;
                    if(PlayerPrefs.HasKey(full))PlayerPrefs.SetString(full+".bak",PlayerPrefs.GetString(full));
                    PlayerPrefs.SetString(full,payload);
                    PlayerPrefs.Save();
                }
                else
                {
                    string path=PathOf(key);
                    string temp=path+".part";
                    File.WriteAllText(temp,payload);
                    if(File.ReadAllText(temp)!=payload)throw new IOException("Write mismatch");
                    if(File.Exists(path))File.Replace(temp,path,PathOf(key+".bak"));
                    else File.Move(temp,path);
                }
                return true;
            }
            catch(Exception e)
            {
                Error=e.Message;
                Debug.LogError("Windpost save: "+Error);
                return false;
            }
        }

        public bool Save(int id,Town state)
        {
            if(id<1 || id>4 || !Valid(state))return false;
            state.saved=DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffZ",System.Globalization.CultureInfo.InvariantCulture);
            bool result=Write(Key(id),JsonUtility.ToJson(state));
            if(result)
            {
                PlayerPrefs.SetInt(prefix+"latest",id);
                PlayerPrefs.Save();
            }
            return result;
        }

        public Town Open(int id)
        {
            if(id<1 || id>4)return null;
            string key=Key(id);
            foreach(string path in new[]{key,key+".bak","Imported-"+id})
            {
                try
                {
                    string json=Read(path);
                    if(json.Length<12)continue;
                    var town=JsonUtility.FromJson<Town>(json);
                    if(!Valid(town))continue;
                    town.mail??=new System.Collections.Generic.List<Letter>();
                    town.actors??=new System.Collections.Generic.List<ResidentMemory>();
                    town.zoom=Mathf.Clamp(town.zoom,8.2f,107);
                    town.elevation=Mathf.Clamp(town.elevation,9,83);
                    return town;
                }
                catch(Exception e){Error=e.Message;}
            }
            return null;
        }

        public int Latest()
        {
            int previous=PlayerPrefs.GetInt(prefix+"latest",0);
            if(previous>0 && Open(previous)!=null)return previous;
            int latest=0;
            string stamp="";
            for(int i=1;i<=4;i++)
            {
                var t=Open(i);
                if(t!=null && (latest==0 || string.CompareOrdinal(t.saved,stamp)>0)){latest=i;stamp=t.saved;}
            }
            return latest;
        }
        public Preferences LoadPreferences()
        {
            try
            {
                var data=Read(Key(0));
                if(data.Length>2)
                {
                    var p=JsonUtility.FromJson<Preferences>(data);
                    p.quality=Mathf.Clamp(p.quality,0,2);
                    p.pace=Mathf.Clamp(p.pace,0,2);
                    return p;
                }
            }
            catch(Exception e){Error=e.Message;}
            return new Preferences();
        }
        public bool Remember(Preferences p)=>Write(Key(0),JsonUtility.ToJson(p));
    }
}
