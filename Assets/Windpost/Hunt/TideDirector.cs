using System;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static UnityEngine.Mathf;
using Cue=Windpost.TideDirectorTrack.Cue;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        // A single owner updates the existing lens before Daylight samples its reflection.
        enum CameraRun { Still, Orbit, Track }
        TideDirectorTrack film;
        Cue[] rail;
        Cue frame;
        CameraRun run;
        DepthOfField filmFocus;
        string cameraPath;
        bool freeLens,slate,hold,previewSky;
        int shot,railCount,originalRain;
        float travel,orbitAngle,flightSpeed,originalHour;
        float defaultFocalLength,defaultDistance;
        Vector3 velocity,orbitOffset;
        internal bool DirectorEnabled=>film!=null;
        internal float DirectorRain=>freeLens?frame.rain:-1;
        internal bool DirectorFlying=>freeLens;
        internal string DirectorTrackPath=>cameraPath;

        void InitializeDirector()
        {
            if(!bay.Has("--tide-director") && !(bay.Trial && bay.Has("--hunt-director")))return;
            film=new TideDirectorTrack();
            rail=new Cue[TideDirectorTrack.Count];
            string folder=VoyageFolder(bay);
            cameraPath=Path.Combine(folder,"camera.json");
            try
            {
                Directory.CreateDirectory(folder);
                if(!File.Exists(cameraPath))film.Write(cameraPath);
                else
                {
                    if(new FileInfo(cameraPath).Length>65536)throw new InvalidDataException("Camera sheet exceeds 64 KiB.");
                    JsonUtility.FromJsonOverwrite(File.ReadAllText(cameraPath),film);
                    film.Validate();
                }
            }
            catch(Exception ex) when(CameraFileIssue(ex))
            {
                film=new TideDirectorTrack{readOnly=true};
                film.Validate();
                Debug.LogWarning("Director cues unavailable. Original file kept: "+ex.Message);
            }
            var finish=bay.transform.Find("Finish");
            if(finish && finish.TryGetComponent<Volume>(out var volume) && volume.profile)
                volume.profile.TryGet(out filmFocus);
            flightSpeed=film.speed;
            Debug.Log("TIDE_DIRECTOR single player / "+cameraPath);
        }

        static bool CameraFileIssue(Exception ex)=>ex is IOException or InvalidDataException or
            UnauthorizedAccessException or ArgumentException or NotSupportedException;

        Cue CurrentCue()=>freeLens?frame:new Cue{
            set=true,position=Eye.transform.position,angles=Eye.transform.eulerAngles,
            fov=Eye.fieldOfView,hour=Repeat(World.town.hour,24),rain=Weather.Intensity
        };

        void StoreCue()
        {
            var previous=film.shots[shot];
            film.shots[shot]=CurrentCue();
            try
            {
                film.Write(cameraPath);
                if(!HideNotifications && !CleanFrame)Toast(T("director.saved",shot+1));
                Debug.Log("TIDE_DIRECTOR stored "+(shot+1));
            }
            catch(Exception ex) when(CameraFileIssue(ex))
            {
                film.shots[shot]=previous;
                Debug.LogWarning("Director write failed: "+ex.Message);
                DirectorNotice(film.readOnly?"director.invalid":"director.failed");
            }
        }

        void DirectorNotice(string key)
        {
            if(!HideNotifications && !CleanFrame)Toast(T(key));
        }

        bool SameStage(Cue cue)=>cue.set && (cue.position.y>100)==Inside;
        bool CanFly=>Running && ready && focused && !paused && !inventory && !surveying && !furnishing &&
            !Building && !Tides.Naming && !watching && Me.rest!=Resting.Scope;
        bool OperatorInput=>!bay.Trial || DeviceProof;

        void StartLens(Cue cue)
        {
            if(!freeLens && filmFocus)
            {
                defaultFocalLength=filmFocus.focalLength.value;
                defaultDistance=filmFocus.focusDistance.value;
            }
            frame=cue;
            freeLens=true;
            velocity=Vector3.zero;
            run=CameraRun.Still;
            hold=false;
            Cutaway(false);
            if(inspection)inspection.enabled=false;
            Shader.SetGlobalVector(subjectId,Vector4.zero);
            SetMouse();
        }

        // Call from a local proof route after Begin. The caller owns simulation input.
        internal void DirectorJump(Vector3 position,Quaternion rotation,float fov,float hour,float rain,float focusDistance=0)
        {
            var cue=new Cue{set=true,position=position,angles=rotation.eulerAngles,fov=fov,
                hour=hour,rain=rain,focus=focusDistance};
            if(!DirectorEnabled || !Running || !ready || online)
                throw new InvalidOperationException("Camera requires an active solo director session.");
            if(!cue.Valid() || !SameStage(cue))throw new ArgumentOutOfRangeException(nameof(position));
            StartLens(cue);
        }

        void EndLens()
        {
            RestoreSky();
            if(!freeLens)return;
            freeLens=false;
            run=CameraRun.Still;
            hold=false;
            velocity=Vector3.zero;
            if(filmFocus)
            {
                filmFocus.active=false;
                filmFocus.focusDistance.value=defaultDistance;
                filmFocus.focalLength.value=defaultFocalLength;
            }
            guardClick=Max(guardClick,.2f);
            SetMouse();
        }

        internal void DirectorReturn()
        {
            if(!DirectorEnabled)return;
            EndLens();
            slate=false;
            displayMode=layerMask=hiddenPanel=0;
            ReleasePointer();
            guardClick=Max(guardClick,.2f);
        }

        void StopDirector()
        {
            DirectorReturn();
            film=null;
        }

        bool DirectorInput()
        {
            if(!DirectorEnabled || online || !OperatorInput || atSea && titleOnly)return false;
            RestoreSky();
            if(!focused || paused || !ready && Running)
            {
                if(freeLens || slate || displayMode!=0 || layerMask!=0 || pointerTaken)DirectorReturn();
                return false;
            }
            if(freeLens && (!CanFly || !SameStage(frame)))EndLens();
            if(Press(Key.Escape))
            {
                if(slate){slate=false;guardClick=Max(guardClick,.16f);return true;}
                if(freeLens || CleanFrame || displayMode!=0 || layerMask!=0){DirectorReturn();return true;}
                return false;
            }
            if(Press(film.displayKey))
            {
                SetDirectorDisplay(CleanFrame?0:displayMode+1);
                return true;
            }
            if(!Running)
            {
                if(Press(film.recallKey))
                {
                    DirectorReturn();
                    ReplayOpening();
                    return true;
                }
                if(!CleanFrame)return false;
                // Keep pose controls, but never confirm or change a hidden save slot.
                if(!atSea && !leaving && !about && !comfort && !editingIp)
                {
                    DressKeys(Min(Time.unscaledDeltaTime,.1f));
                    if(!confirm)
                        for(int n=0;n<5;n++)if(Press((Key)((int)Key.Digit1+n)))Select(n);
                    var mouse=Mouse.current;
                    if(mouse?.leftButton.isPressed==true)Me.yaw=Repeat(Me.yaw+mouse.delta.ReadValue().x*.36f,360);
                }
                return true;
            }
            if(Press(film.controlsKey))
            {
                slate=!slate;
                guardClick=Max(guardClick,.16f);
                return true;
            }
            if(slate)
            {
                for(int n=0;n<9;n++)
                    if(Press((Key)((int)Key.Digit1+n)))
                    {
                        if(n==7 && displayMode==2)displayMode=0;
                        else layerMask^=1<<n;
                        DisplayChanged();
                    }
                if(Press(Key.Digit0)){layerMask=0;SetDirectorDisplay(0);}
                return true;
            }
            if(!CanFly)
            {
                if(inventory && packTab==3 && Press(film.recallKey))
                {
                    if(CanInspect && State.wardrobe.Owns(packStyle))ReplayLook();
                    else DirectorNotice("director.locked");
                    return true;
                }
                if(Press(film.cameraKey) || Press(film.recallKey) || Press(film.storeKey))
                {
                    DirectorNotice("director.return");
                    return true;
                }
                if(CleanFrame && inventory)
                {
                    if(InStoryLog)return true;
                    if(Press(Key.I))ClosePack();
                    else FittingKeys();
                    if(!inventory)DirectorReturn();
                    return true;
                }
                return CleanFrame && (furnishing || surveying || Tides.Naming);
            }
            if(Press(film.cameraKey))
            {
                if(freeLens)EndLens();
                else StartLens(CurrentCue());
                return true;
            }
            if(Press(film.storeKey)){StoreCue();return true;}
            if(Press(film.recallKey))
            {
                if(Down(Key.LeftShift) || Down(Key.RightShift))
                {
                    if(State.stage>=3 && !Inside && !Me.boat && Me.hp>0 && !UnderThreat() &&
                        !CleanFrame && !CompactHud && !HideObjectives && !HideNotifications)
                    {
                        toastTime=0;
                        receivedAt=State.time;
                        Sound("paper");
                    }
                    else DirectorNotice("director.ticket");
                    return true;
                }
                var saved=film.shots[shot];
                if(SameStage(saved))StartLens(saved);
                else DirectorNotice("director.empty");
                return true;
            }
            if(!freeLens)return false;
            FlyLens(Time.captureDeltaTime>0?Time.captureDeltaTime:Min(Time.unscaledDeltaTime,.1f));
            return true;
        }

        void BeginRail()
        {
            railCount=0;
            foreach(var cue in film.shots)
                if(SameStage(cue))rail[railCount++]=cue;
            if(railCount<2){DirectorNotice("director.rail");return;}
            StartLens(rail[0]);
            travel=0;
            run=CameraRun.Track;
        }

        void FollowRail(float dt)
        {
            travel=Min(railCount-1,travel+dt/film.secondsPerLeg);
            int i=Min(FloorToInt(travel),railCount-2);
            frame=Cue.Between(rail[Max(0,i-1)],rail[i],rail[i+1],rail[Min(railCount-1,i+2)],travel-i);
            if(travel>=railCount-1)StartLens(rail[railCount-1]);
        }

        Vector3 FilmSubject=>motors[Local].transform.position+Vector3.up*.96f;

        void OrbitSubject(float dt)
        {
            orbitAngle=Repeat(orbitAngle+film.degreesPerSecond*dt,360);
            var offset=Quaternion.AngleAxis(orbitAngle,Vector3.up)*orbitOffset;
            Vector3 at=FilmSubject;
            float reach=CameraRoom(at,offset.normalized,offset.magnitude);
            frame.position=at+offset.normalized*Max(.3f,reach);
            frame.angles=Quaternion.LookRotation(-offset).eulerAngles;
            if(frame.focus>0)frame.focus=Max(.3f,reach);
        }

        static int AxisKey(Key positive,Key negative)=>(Down(positive)?1:0)-(Down(negative)?1:0);

        void FlyLens(float dt)
        {
            for(int n=0;n<film.shots.Length;n++)
                if(Press((Key)((int)Key.Digit1+n)))
                {
                    shot=n;
                    if(!CleanFrame && !HideNotifications)Toast(T("director.selected",n+1));
                }
            if(Press(Key.P)){BeginRail();return;}
            if(Press(Key.O))
            {
                if(run==CameraRun.Orbit){StartLens(frame);return;}
                run=CameraRun.Orbit;
                hold=false;
                orbitAngle=0;
                orbitOffset=frame.position-FilmSubject;
                if(orbitOffset.Flat().sqrMagnitude<.25f)orbitOffset=Vector3.back*3+Vector3.up*.5f;
                OrbitSubject(0);
                return;
            }
            if(run!=CameraRun.Still && Press(Key.Space))hold=!hold;
            Vector3 motion=new Vector3(AxisKey(Key.D,Key.A),AxisKey(Key.E,Key.Q),AxisKey(Key.W,Key.S));
            if(run!=CameraRun.Still && motion.sqrMagnitude>0)StartLens(frame);
            if(run==CameraRun.Track)
            {
                if(!hold)FollowRail(dt);
                return;
            }
            var mouse=Mouse.current;
            float wheel=mouse==null?0:Clamp(mouse.scroll.ReadValue().y,-2,2);
            frame.fov=Clamp(frame.fov-wheel*1.8f,5,130);
            if(Press(Key.T))frame.hour=frame.hour<6.5f?6.5f:frame.hour<12?12:frame.hour<17.75f?17.75f:frame.hour<22?22:6.5f;
            if(Press(Key.R))frame.rain=frame.rain>=.5f?0:1;
            if(Press(Key.G))frame.focus=Clamp(Vector3.Dot(FilmSubject-frame.position,frame.Rotation*Vector3.forward),.15f,300);
            int pull=AxisKey(Key.RightBracket,Key.LeftBracket);
            if(pull!=0)frame.focus=Clamp(Max(.5f,frame.focus)*Exp(pull*dt),.15f,300);
            if(Press(Key.Backslash))frame.focus=0;
            if(run==CameraRun.Orbit)
            {
                if(!hold)OrbitSubject(dt);
                return;
            }
            flightSpeed=Clamp(flightSpeed*Exp(AxisKey(Key.Equals,Key.Minus)*dt),.1f,70);
            Vector2 look=mouse==null?Vector2.zero:mouse.delta.ReadValue()*config.sensitivity;
            look+=new Vector2(AxisKey(Key.RightArrow,Key.LeftArrow),AxisKey(Key.UpArrow,Key.DownArrow))*(dt*15);
            if(look.sqrMagnitude>0)
            {
                frame.angles.x=Clamp(DeltaAngle(0,frame.angles.x)-look.y,-89,89);
                frame.angles.y=Repeat(frame.angles.y+look.x,360);
            }
            var wish=frame.Rotation*new Vector3(motion.x,0,motion.z)+Vector3.up*motion.y;
            float boost=Down(Key.LeftShift) || Down(Key.RightShift)?3:1;
            var target=Vector3.ClampMagnitude(wish,1)*(flightSpeed*boost);
            float blend=1-Exp(-film.response*dt);
            // Integrate the same exponential as the velocity so travel is independent of refresh.
            frame.position+=target*dt+(velocity-target)*(blend/film.response);
            velocity=Vector3.Lerp(velocity,target,blend);
            if(velocity.sqrMagnitude<.000001f)velocity=Vector3.zero;
            frame.position.y=Inside?Clamp(frame.position.y,411,460):Clamp(frame.position.y,.1f,95);
            frame.position.x=Clamp(frame.position.x,-160,160);
            frame.position.z=Clamp(frame.position.z,-160,160);
        }

        void DirectorSky()
        {
            if(!freeLens)return;
            var town=World.town;
            originalHour=town.hour;
            originalRain=town.weather;
            previewSky=true;
            town.hour=frame.hour;
            town.weather=frame.rain>.5f?1:0;
        }

        bool DirectorCamera()
        {
            if(!freeLens)return false;
            Eye.transform.SetPositionAndRotation(frame.position,frame.Rotation);
            Eye.fieldOfView=frame.fov;
            return true;
        }

        void RestoreSky()
        {
            if(!previewSky)return;
            previewSky=false;
            World.town.hour=originalHour;
            World.town.weather=originalRain;
        }

        void DirectorFocus()
        {
            if(!previewSky)return;
            RestoreSky();
            if(!freeLens || !filmFocus || bay.lighting.Quality==0 || frame.focus<=0)return;
            filmFocus.active=true;
            // Match a 24 mm sensor height instead of using the town's telephoto tilt-shift lens.
            filmFocus.focalLength.value=Clamp(Camera.FieldOfViewToFocalLength(frame.fov,24),22,58);
            filmFocus.focusDistance.value=frame.focus;
        }
    }
}
