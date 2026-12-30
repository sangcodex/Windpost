using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Only BayTrial can enter this route. Shot boundaries have no effect on the live keyboard.
    public sealed partial class BayGame
    {
        string takeFolder;
        internal string TakeFolder=>takeFolder??=Path.Combine(Application.temporaryCachePath,"TideReel",Guid.NewGuid().ToString("N"));

        [Serializable]
        sealed class ShotList
        {
            public int rate,jpegQuality;
            public float title,looks,land,combat,run,work,sail,night;
            public Vector3 workIn,workOut,workAim,nightIn,nightOut,nightAim;
            public void CheckRange(bool coastal)
            {
                if(rate!=60 && rate!=30 || jpegQuality<70 || jpegQuality>100)
                    throw new InvalidDataException("Invalid capture settings");
                if(coastal)return;
                if(!(title>=6 && looks>=4 && land>=3 && combat>=4 && run>=2 && work>=3.5f && sail>=3 && night>=3) ||
                   !(title+looks+land+combat+run+work+sail+night<80))throw new InvalidDataException("Invalid take lengths");
            }
        }

        IEnumerator TideReel()
        {
            Check(Trial && Has("--tide-director"),"Isolated studio required");
            string spec=Path.Combine(proofDir,"shots.json");
            var shots=JsonUtility.FromJson<ShotList>(File.ReadAllText(spec));
            bool wide=Has("--coast-film");
            shots.CheckRange(wide);
            Time.captureFramerate=shots.rate;
            int hz=shots.rate;
            int mode=Has("--clean")?2:0;
            bool sample=Has("--contact");
            Tap("hunt");
            hunt.ReplayOpening();
            hunt.Select(0,StarfallWardrobe.Strand,0);
            hunt.SetDirectorDisplay(mode);
            int index=-1;
            string segment="";
            var cues=new List<string>();
            var end=new WaitForEndOfFrame();
            // A portrait window can be clamped by the OS. Render the same camera to a
            // full-size target, with no second listener, camera render or HUD pass.
            RenderTexture film=null;
            Texture2D readback=null;
            var previous=lens.targetTexture;
            byte[] ReadFrame()
            {
                if(film==null)
                {
                    var screen=ScreenCapture.CaptureScreenshotAsTexture();
                    try{return screen.EncodeToJPG(shots.jpegQuality);}
                    finally{Destroy(screen);}
                }
                var active=RenderTexture.active;
                try
                {
                    RenderTexture.active=film;
                    readback.ReadPixels(new Rect(0,0,film.width,film.height),0,0,false);
                    return readback.EncodeToJPG(shots.jpegQuality);
                }
                finally{RenderTexture.active=active;}
            }
            var timer=System.Diagnostics.Stopwatch.StartNew();
            void Note(string name,float pitch,float gain)
            {
                if(index<0)return;
                cues.Add(FormattableString.Invariant($"{segment},{index},{name},{pitch:F5},{gain:F5}"));
            }
            sound.Cue+=Note;
            IEnumerator Take(string id,float seconds,Action<int,float> direct)
            {
                phase=segment=id;
                string folder=Path.Combine(proofDir,id);
                Directory.CreateDirectory(folder);
                int frames=RoundToInt(seconds*hz);
                for(index=0;index<frames;index++)
                {
                    direct(index,index/(float)(frames-1));
                    yield return end;
                    proofFrames++;
                    if(sample && index%(hz/(wide?4:2))!=0 && index!=frames-1 &&
                        !(id=="stride" && index>=hz && index<=hz+9))continue;
                    File.WriteAllBytes(Path.Combine(folder,index.ToString("D5",CultureInfo.InvariantCulture)+".jpg"),ReadFrame());
                }
                index=-1;
                Debug.Log($"TIDE_SHOT id={id} count={frames} rate={hz} mode={mode} wall_ms={timer.ElapsedMilliseconds} pos={lens.transform.position}");
                File.WriteAllLines(Path.Combine(proofDir,"foley.csv"),cues);
            }
            void CameraAt(Vector3 position,Vector3 point,float fov,float hour)=>
                hunt.DirectorJump(position,Quaternion.LookRotation(point-position),fov,hour,0);
            try
            {
                if(wide)
                {
                    bool portrait=Has("--coast-portrait");
                    if(portrait)
                    {
                        Check(mode==2,"Portrait render requires a clean lens");
                        film=new RenderTexture(1080,1920,24,RenderTextureFormat.ARGB32);
                        Check(film.Create(),"Cannot allocate portrait target");
                        readback=new Texture2D(film.width,film.height,TextureFormat.RGB24,false);
                        lens.targetTexture=film;
                    }
                    yield return CoastFilm(Take,hz,portrait || Screen.height>Screen.width,mode);
                    Debug.Log($"TIDE_REEL_OK fps_target={hz} width={film?.width??Screen.width} height={film?.height??Screen.height} sample={sample} clean={mode==2} elapsed_ms={timer.ElapsedMilliseconds} cues={cues.Count}");
                    yield break;
                }
                yield return Take("inlet",shots.title,(i,u)=>{
                    if(i==0)Check(hunt.OpeningVisible,"Missing harbour");
                });
                hunt.ChooseEntry(1);
                hunt.Select(3,StarfallWardrobe.Evelyn,HuntMoves.Twins);
                yield return Take("crew",shots.looks,(i,u)=>{
                    if(i==RoundToInt(hz*.47f))hunt.PreviewLens(.8f);
                    if(i==RoundToInt(hz*1.42f))hunt.Select(3,StarfallWardrobe.MoonRose,HuntMoves.Twins);
                    if(i==RoundToInt(hz*1.46f))hunt.PreviewLens(0);
                    if(i==RoundToInt(hz*2.82f))hunt.Select(0,StarfallWardrobe.Kael,HuntMoves.Heavy);
                    if(i==RoundToInt(hz*3.11f))hunt.PreviewAction(Cut.Slash,true);
                    Traveler.yaw=180+Sin(PI*4*u)*18;
                });
                hunt.Select(0,StarfallWardrobe.Strand,0);
                hunt.PreviewLens(0);
                hunt.Begin(false,false,false);
                Check(hunt.Running && hunt.Host && Traveler.appearance==StarfallWardrobe.Strand,"Solo launch failed");
                yield return Take("gatehouse",shots.land,(i,u)=>{
                    float v=SmoothStep(0,1,u);
                    var p=Vector3.Lerp(new Vector3(7.4f,4.3f,34),new Vector3(.87f,2.1f,18.94f),v);
                    CameraAt(p,Vector3.Lerp(new Vector3(0,4.9f,2),Traveler.pos+Vector3.up*1.13f,v),43+v*7,7.8f);
                });
                hunt.DirectorReturn();
                hunt.SetDirectorDisplay(mode);
                yield return ActionAt(1);
                hunt.Driven=new HuntInput{gear=new GearOrder{action=GearAction.Clothes,
                    item=StarfallWardrobe.Kael,revision=Traveler.gear.revision}};
                yield return Wait(3);
                Check(Traveler.appearance==StarfallWardrobe.Kael,"Unlocked armor unavailable");
                var duel=hunt.State.fight.duel[0];
                var enemy=hunt.State.fight.enemies[0];
                bool chain=false;
                yield return Take("counter",shots.combat,(i,u)=>{
                    var delta=(enemy.pos-Traveler.pos).Flat();
                    float bearing=Atan2(delta.x,delta.y)*Rad2Deg;
                    var input=new HuntInput{yaw=bearing};
                    if(!hunt.Combat.Cleared)
                    {
                        if(delta.magnitude>1.34f)input.move=delta.normalized;
                        if(duel.parries==0)input.block=enemy.wind>0 && enemy.wind<.115f;
                        else if(duel.cut==Cut.Idle || duel.cut==Cut.Guard)
                        {
                            if(duel.series>=3 && duel.casts==0)input.skill=true;
                            else input.attack=true;
                        }
                    }
                    chain|=duel.combo>=2;
                    hunt.CameraYaw=Lerp(180,141,SmoothStep(0,1,u));
                    hunt.Driven=input;
                });
                hunt.Driven=default;
                Debug.Log($"TIDE_DUEL parries={duel.parries} hits={enemy.hits} combo={chain} casts={duel.casts} stage={hunt.State.stage}");
                Check(duel.parries>0 && enemy.hits>0 && chain && duel.casts>0,"No usable counter sequence");
                yield return Wait(hz/2);
                hunt.Warp(0,new Vector3(0,1.26f,5.2f));
                Traveler.yaw=0;
                yield return Wait(14);
                var start=Traveler.pos;
                yield return Take("stride",shots.run,(i,u)=>{
                    var at=Traveler.pos;
                    hunt.Driven=new HuntInput{move=at.z<15.3f?Vector2.up:Vector2.zero,sprint=true};
                    // The ferry keeper stands on the west shoulder of the promenade.
                    var track=Vector3.Lerp(new Vector3(1.16f,1.38f,4.1f),new Vector3(.36f,1.45f,3.36f),u);
                    CameraAt(at+track,at+Vector3.up,44,15.03f);
                });
                Check((Traveler.pos-start).magnitude>6,"Promenade blocked");
                hunt.Warp(0,new Vector3(6,1.26f,16));
                hunt.CameraYaw=0;
                yield return Wait(12);
                yield return Take("masonry",shots.work,(i,u)=>{
                    CameraAt(Vector3.Lerp(shots.workIn,shots.workOut,u),shots.workAim,42,16.47f);
                    if(i==hz/2)hunt.Driven=BuildAt(0,6,24);
                    if(i==hz*3/2)hunt.Driven=BuildAt(1,10,24);
                    if(i==hz*5/2)hunt.Driven=BuildAt(2,6,20);
                });
                var water=hunt.Tides;
                Check(water.Sealed && water.Docked,"Gate or mooring rejected: "+Traveler.notice);
                yield return WalkTo(6,19.6f,.68f);
                yield return WalkTo(6.49f,20.5f,.68f);
                yield return ActionAt();
                Check(Traveler.boat,"Boarding failed");
                yield return Take("sailing",shots.sail,(i,u)=>{
                    if(i==0)hunt.Driven=BuildAt(1,10,24,3);
                    if(i>hz*.24f)
                    {
                        bool side=water.Boat.x<9.53f && water.Boat.y<21.5f;
                        hunt.Driven=new HuntInput{move=side?Vector2.right:Vector2.up,stroll=side};
                    }
                    var target=water.Boat.Up(1.17f);
                    var delta=Vector3.Lerp(new Vector3(-3.1f,4.19f,-4.42f),new Vector3(-.81f,2.53f,-4.44f),u);
                    if(u<.5f)CameraAt(target+delta,target,50,16.97f);
                    else
                    {
                        var bow=Vector3.Lerp(new Vector3(3.83f,2.16f,5.79f),new Vector3(.98f,1.55f,6.7f),(u-.5f)*2);
                        CameraAt(target+bow,target,42,16.97f);
                    }
                });
                hunt.Driven=default;
                Debug.Log($"TIDE_SAIL at={water.Boat} pieces={hunt.State.tide.works.Count} hull={hunt.State.tide.hull}");
                Check(water.Boat.y>25,"Skiff did not clear gate");
                yield return Take("lanterns",shots.night,(i,u)=>{
                    CameraAt(Vector3.Lerp(shots.nightIn,shots.nightOut,SmoothStep(0,1,u)),shots.nightAim,39,21.26f);
                    if(i==hz)sound.Sound("bell",.51f,.75f);
                });
                Debug.Log($"TIDE_REEL_OK fps_target={hz} width={Screen.width} height={Screen.height} sample={sample} clean={mode==2} elapsed_ms={timer.ElapsedMilliseconds} cues={cues.Count}");
            }
            finally
            {
                if(film!=null)
                {
                    lens.targetTexture=previous;
                    film.Release();
                    Destroy(film);
                    if(readback!=null)Destroy(readback);
                }
                sound.Cue-=Note;
                hunt.DirectorReturn();
            }
        }
    }
}
