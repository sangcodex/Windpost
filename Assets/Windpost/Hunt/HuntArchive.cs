using System;
using System.IO;
using System.Text;
using UnityEngine;

namespace Windpost
{
    [Serializable]
    sealed class HuntBook
    {
        public string guest;
        public HuntState world;
    }

    // Read the format without constructing a current world from a partial record.
    [Serializable]
    sealed class VoyageHeader
    {
        [Serializable]
        public sealed class Summary
        {
            public int version,stage;
            public float time;
            public bool guestKnown,freeCraft;
            public Hunter[] players;
            public StarfallWardrobe wardrobe;

            internal bool ValidCrew()
            {
                if(players?.Length!=2 || (uint)stage>10)return false;
                if(version>=4 && (wardrobe==null || !wardrobe.Valid(stage,version==4)))return false;
                foreach(var h in players)
                {
                    if(h==null || (uint)h.role>=5 || (uint)h.weapon>=6)return false;
                    if(version==1)h.appearance=h.role;
                    if(version<4?(uint)h.appearance>=StarfallWardrobe.LegacyCount:!wardrobe.Owns(h.appearance))
                        return false;
                }
                return true;
            }
        }

        public Summary world;
        public bool invalid, newer;
        public bool Present => world!=null || invalid;
    }

    sealed class HuntArchive : IDisposable
    {
        public const int Slots=3;
        const int MaxBytes=1048576;
        readonly string folder;
        FileStream lease;
        public string Guest;
        public int Slot { get; private set; }
        public string FileName { get; private set; }
        public bool Exists => File.Exists(FileName) || File.Exists(FileName+".bak");
        public bool Recovered { get; private set; }
        public bool Upgraded { get; private set; }
        public bool NeedsSiteProtection { get; private set; }
        public bool Locked=>lease!=null;

        public HuntArchive(string folder)
        {
            this.folder=folder;
            Choose(0);
        }

        public void Choose(int index)
        {
            if(lease!=null || (uint)index>=Slots)throw new InvalidOperationException("Unavailable voyage");
            Slot=index;
            FileName=Path.Combine(folder,index==0?"quay.json":"quay-"+(index+1)+".json");
            Guest=null;
        }

        public void Acquire()
        {
            if(lease!=null)throw new InvalidOperationException("Voyage already in use");
            Directory.CreateDirectory(folder);
            var stream=new FileStream(FileName+".session",FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.None);
            try
            {
#if !UNITY_WEBGL || UNITY_EDITOR
                stream.Lock(0,1);
#endif
                lease=stream;
                Recovered=false;
                Upgraded=false;
                NeedsSiteProtection=false;
            }
            catch
            {
                stream.Dispose();
                throw;
            }
        }

        static string Read(string candidate)
        {
            var info=new FileInfo(candidate);
            if(info.Length<2 || info.Length>MaxBytes)return null;
            return File.ReadAllText(candidate);
        }

        public VoyageHeader Inspect()
        {
            bool present=false;
            foreach(string candidate in new[]{FileName,FileName+".bak"})
            {
                if(!File.Exists(candidate))continue;
                present=true;
                try
                {
                    var summary=JsonUtility.FromJson<VoyageHeader>(Read(candidate));
                    var w=summary?.world;
                    if(w==null || w.version<=0)continue;
                    if(w.version>HuntState.Format)return new VoyageHeader{invalid=true,newer=true};
                    if(!w.ValidCrew() || !(w.time>=0 && w.time<1e9f))continue;
                    return summary;
                }
                catch(Exception ex) when(ex is ArgumentException || ex is IOException || ex is UnauthorizedAccessException)
                {
                    Debug.LogWarning("Unreadable voyage summary: "+ex.GetType().Name);
                }
            }
            return new VoyageHeader{invalid=present};
        }

        static HuntBook Decode(string text,Func<Vector2,float> elevation)
        {
            if(string.IsNullOrEmpty(text))return null;
            var header=JsonUtility.FromJson<VoyageHeader>(text);
            if(header?.world==null || header.world.version<1)return null;
            if(header.world.version>HuntState.Format)throw new NotSupportedException("Newer save format");
            var book=JsonUtility.FromJson<HuntBook>(text);
            if(book?.world==null || string.IsNullOrEmpty(book.world.tide?.levels))return null;
            if(book.world.version==1)book.world.UpgradeFirstEdition();
            if(book.world.version==2)book.world.UpgradeSecondEdition();
            if(book.world.version==3)
            {
                if(book.world.players==null || Array.Exists(book.world.players,
                   p=>p==null || (uint)p.appearance>=StarfallWardrobe.LegacyCount))return null;
                book.world.UpgradeThirdEdition();
            }
            if(book.world.version==4 && !book.world.UpgradeFourthEdition())return null;
            if(book.world.version==5 && !book.world.UpgradeFifthEdition())return null;
            if(!book.world.Valid() || book.guest?.Length>64)return null;
            if(book.world.guestKnown && string.IsNullOrEmpty(book.guest))return null;
            _=new TideGrid(elevation,book.world.tide);
            return book;
        }

        public HuntState Load(Func<Vector2,float> elevation)
        {
            RequireWriter();
            foreach(string candidate in new[]{FileName,FileName+".bak"})
            {
                if(!File.Exists(candidate))continue;
                try
                {
                    string text=Read(candidate);
                    var book=Decode(text,elevation);
                    if(book==null)continue;
                    int source=JsonUtility.FromJson<VoyageHeader>(text).world.version;
                    if(source<HuntState.Format)
                    {
                        File.Copy(candidate,FileName+".v"+source+"-"+Stamp());
                        Upgraded=true;
                        // A wardrobe-only migration must preserve the third edition's salvage mask.
                        NeedsSiteProtection=source<3;
                    }
                    Guest=book.guest;
                    if(candidate!=FileName)
                    {
                        if(File.Exists(FileName))File.Move(FileName,FileName+".invalid-"+Stamp());
                        Recovered=true;
                        Debug.LogWarning("Recovered chapter from backup");
                    }
                    return book.world;
                }
                catch(Exception ex) when(ex is ArgumentException || ex is FormatException)
                {
                    Debug.LogWarning("Invalid chapter record: "+ex.GetType().Name);
                }
            }
            throw new InvalidDataException("No valid chapter record");
        }

        static string Stamp()=>DateTime.UtcNow.ToString("yyyyMMdd-HHmmss-fffffff");
        void RequireWriter()
        {
            if(!Locked)throw new InvalidOperationException("Voyage not acquired");
        }

        public void Archive()
        {
            RequireWriter();
            string suffix=Stamp();
            if(File.Exists(FileName+".bak"))File.Copy(FileName+".bak",FileName+"."+suffix+".bak");
            if(File.Exists(FileName))File.Copy(FileName,FileName+"."+suffix);
            Guest=null;
        }

        public void Write(HuntState data)
        {
            RequireWriter();
            if(!data.Valid() || string.IsNullOrEmpty(data.tide.levels) ||
               data.guestKnown && string.IsNullOrEmpty(Guest))throw new InvalidDataException("Invalid chapter snapshot");
            var bytes=Encoding.UTF8.GetBytes(JsonUtility.ToJson(new HuntBook {guest=Guest,world=data}));
            if(bytes.Length>MaxBytes)throw new InvalidDataException("Oversized chapter snapshot");
            string temp=FileName+".part";
            using(var stream=new FileStream(temp,FileMode.Create,FileAccess.Write,FileShare.None))
            {
                stream.Write(bytes,0,bytes.Length);
#if !UNITY_WEBGL || UNITY_EDITOR
                stream.Flush(true);
#endif
            }
            if(File.Exists(FileName))File.Replace(temp,FileName,FileName+".bak");
            else File.Move(temp,FileName);
        }

        public void Dispose()
        {
            lease?.Dispose();
            lease=null;
        }
    }
}
