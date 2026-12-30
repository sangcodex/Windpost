using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Windpost
{
    public enum Page { Title, New, Load, Choose, Play, Pause, Time, Settings, Help, Mail, Gallery }

    public sealed partial class BayGame : MonoBehaviour
    {
        HuntGame hunt;
        public Camera lens;
        public Light sun;
        public Page page{get;private set;}
        public Preferences prefs{get;private set;}
        public World world{get;private set;}
        public Town State=>world.town;
        public Player hero{get;private set;}
        public Brush brush{get;private set;}
        public ViewRig view{get;private set;}
        public Neighbors life{get;private set;}
        public PostRoute post{get;private set;}
        public Harbor harbor{get;private set;}
        public Ecology nature{get;private set;}
        public Airborne effects{get;private set;}
        public Exhibit gallery{get;private set;}
        public Daylight lighting{get;private set;}
        public Library files{get;private set;}
        public LakeAudio sound{get;private set;}
        public Paper ui{get;private set;}
        public bool Hidden;
        public bool SceneOnly;
        public int Slot{get;private set;}
        public int Recent{get;private set;}
        public int Confirm{get;private set;}
        public int Layout;
        public bool VillageStart=true;
        public string Prompt{get;private set;}="";
        public string Toast{get;private set;}="";
        public int Entry{get;private set;}
        public int Chosen{get;private set;}=1;
        public float Elapsed{get;private set;}
        public bool Trial{get;private set;}
        public bool Driven{get;set;}
        public Vector2 DrivenWish;
        public Town[] Slots=new Town[4];
        static readonly float[] PresetHours={6.71f,14.95f,18.19f,21.2f};
        Page previous;
        float noteTimer, saving, letterTimer, flash;
        bool finishing, rotating, panning, ready, shooting;
        string[] args;
        public bool Has(string flag)=>Array.IndexOf(args,flag)>=0;

        internal bool PreferenceTrial=>Trial && Has("--tide-proof") && Has("--tide-settings");
        void Awake()
        {
            args=Environment.GetCommandLineArgs();
            Trial=Has("--windpost-test");
            Driven=Trial;
            files=new Library(Trial,PreferenceTrial);
            prefs=Trial && !PreferenceTrial?new Preferences():files.LoadPreferences();
            if(Application.platform==RuntimePlatform.WebGLPlayer)prefs.quality=Mathf.Min(1,prefs.quality);
            ui=new Paper(this);
            sound=new LakeAudio(transform,prefs);
            lighting=new Daylight(transform,lens,sun,prefs.quality);
            gallery=new Exhibit(transform,lens);
            Recent=files.Latest();
            Debug.Log("WINDPOST Unity "+Application.unityVersion+" "+SystemInfo.graphicsDeviceName+" store="+Application.persistentDataPath);
        }

        IEnumerator Start()
        {
            yield return null;
            Make(Village.New(116,0,true),0);
            Show(Page.Title);
            if((!Trial || Has("--tide-proof")) && Application.platform!=RuntimePlatform.WebGLPlayer && !Has("--windpost-town"))
            {
                hunt=new HuntGame(this);
                hunt.ReplayOpening();
                hunt.Tick(0);
            }
            ready=true;
            if(Trial)BeginProof();
        }

        public void Make(Town state,int slot)
        {
            if(gallery.Active)gallery.Close();
            if(world!=null)
            {
                brush.Dispose();
                world.Dispose();
            }
            var timer=System.Diagnostics.Stopwatch.StartNew();
            Slot=slot;
            world=new World(transform,state);
            hero=new Player(world);
            life=new Neighbors(world);
            post=new PostRoute(world);
            harbor=new Harbor(world);
            nature=new Ecology(world);
            effects=new Airborne(world);
            brush=new Brush(world);
            view=new ViewRig(lens,world,hero);
            hero.Footfall+=wood=>sound.Sound(wood?"wood":"gravel",UnityEngine.Random.Range(.88f,1.16f),wood?.34f:.42f);
            post.Delivered+=letter=>{
                if(page!=Page.Play || Slot==0 || letterTimer>0)return;
                sound.Sound("bell",1.13f);
                Say("delivered");
                letterTimer=3;
            };
            Elapsed=0; saving=0; letterTimer=0;
            Hidden=false; Prompt=""; noteTimer=0;
            if(slot==0)
            {
                State.focus=new Vector2(6.91f,1.45f);
                State.zoom=60.7f;
                State.heading=-12;
                State.elevation=24.8f;
                view=new ViewRig(lens,world,hero);
            }
            lighting.Indoors=false;
            lighting.Fog=prefs.fog;
            lighting.Update(state.hour,state.season,state.weather,0,view.Distance,false);
            world.models.Update(0,0,state.hour,lighting.Night);
            Debug.Log($"WORLD new={slot} items={state.map.lots.Count} spans={world.field.spans.Count} startup_ms={timer.ElapsedMilliseconds}");
        }

        public void Show(Page next)
        {
            if(page==Page.Gallery && next!=Page.Gallery)
            {
                gallery.Close();
                world.root.gameObject.SetActive(true);
                view.Update(0);
            }
            if(page==Page.Play || page==Page.Title || page==Page.Pause)previous=page;
            page=next;
            rotating=panning=false;
            brush.Cancel();
            if(page==Page.New || page==Page.Load)
            {
                for(int i=0;i<4;i++)Slots[i]=files.Open(i+1);
                Confirm=0;
            }
            if(page==Page.Mail)Entry=Mathf.Max(0,State.mail.Count-1);
            if(page==Page.Gallery)
            {
                world.root.gameObject.SetActive(false);
                gallery.Show();
            }
            if(page!=Page.Play)Hidden=false;
            if(page!=Page.Gallery)
            {
                lighting.Indoors=hero.Indoors;
                lighting.Update(State.hour,State.season,State.weather,Elapsed,view.Distance,hero.Walking);
            }
            ui.Reset();
            SetPointer();
        }

        public void Say(string key,float seconds=2.63f)
        {
            Toast=ui.Text(key);
            noteTimer=seconds;
        }

        public void ChangeTime(float hour,int season)
        {
            State.hour=Mathf.Repeat(hour,24);
            State.season=season;
            lighting.Update(State.hour,State.season,State.weather,Elapsed,view.Distance,hero.Walking);
            world.models.Update(0,Elapsed,State.hour,lighting.Night);
        }

        public void NewTown(int slot,int layout,bool settled,int seed=0)
        {
            int code=seed!=0?seed:settled && layout==0?116:UnityEngine.Random.Range(17,45000);
            Make(Village.New(code,layout,settled),slot);
            Show(Page.Play);
            Save(false);
        }

        public bool Open(int slot)
        {
            var archive=files.Open(slot);
            if(archive==null)return false;
            Make(archive,slot);
            Show(Page.Play);
            Recent=slot;
            return true;
        }

        public void Pack()
        {
            State.spawn=hero.Spawn;
            State.actors.Clear();
            life.Record(State.actors);
            State.actors.Add(post.Record());
            State.actors.Add(harbor.Record());
        }

        public bool Save(bool manual=true)
        {
            if(world==null || Slot==0)return false;
            Pack();
            saving=0;
            if(!files.Save(Slot,State)){Say("failed");return false;}
            Recent=Slot;
            if(manual)
            {
                Say(ui.Format("saved",Slot));
                sound.Sound("paper");
            }
            return true;
        }

        public void Back()
        {
            switch(page)
            {
                case Page.Title: return;
                case Page.Pause: Show(Page.Play);return;
                case Page.Choose: Show(Page.New);return;
                case Page.Play:
                    if(view.Photo) Act("photo");
                    else if(Hidden) Hidden=false;
                    else if(brush.drawing)brush.Cancel();
                    else if(brush.tool!=Tool.Survey)brush.Choose(Tool.Survey);
                    else Show(Page.Pause);
                    return;
                default:Show(previous);return;
            }
        }

        public void Act(string id)
        {
            if(string.IsNullOrEmpty(id))return;
            int split=id.IndexOf('/');
            string key=split<0?id:id.Substring(0,split);
            int val=0;
            if(split>0)int.TryParse(id.Substring(split+1),out val);
            switch(key)
            {
                case "hunt":
                    hunt??=new HuntGame(this);
                    if(!Trial)hunt.ReplayOpening(true);
                    break;
                case "continue": Open(Recent);break;
                case "new": Show(Page.New);break;
                case "load": Show(Page.Load);break;
                case "slot":
                    if(val<1 || val>Slots.Length)break;
                    if(page==Page.Load && Slots[val-1]!=null){Open(val);break;}
                    if(page==Page.New && Slots[val-1]!=null && Confirm!=val)
                    {
                        Confirm=val;
                        Say("replace");
                        break;
                    }
                    Chosen=val;noteTimer=0;
                    Show(Page.Choose); break;
                case "layout": Layout=Mathf.Clamp(val,0,2);break;
                case "preset": VillageStart=!VillageStart;break;
                case "create": NewTown(Chosen,Layout,VillageStart);break;
                case "tool":brush.Choose((Tool)val);break;
                case "item":brush.Select((Kind)val);break;
                case "ink":brush.Line((Ink)val);break;
                case "road":brush.Line(Ink.Path,val);break;
                case "angle":brush.Rotate();break;
                case "pigment":brush.Pigment();break;
                case "wider":brush.Adjust(.42f);break;
                case "narrower":brush.Adjust(-.42f);break;
                case "undo":case "redo":
                    if(brush.Undo(key=="redo"))sound.Sound("paper",1.26f);
                    break;
                case "hidden":brush.Cancel();Hidden=!Hidden;break;
                case "back":Back();break;
                case "pause":Show(Page.Pause);break;
                case "resume":Show(Page.Play);break;
                case "settings":Show(Page.Settings);break;
                case "help":Show(Page.Help);break;
                case "gallery":Show(Page.Gallery);break;
                case "model":gallery.Show(val);break;
                case "after":gallery.Show(gallery.Index+1);break;
                case "before":gallery.Show(gallery.Index-1);break;
                case "clay":gallery.ToggleClay();break;
                case "home":
                    if(Save(false))
                    {
                        Make(Village.New(116,0,true),0);
                        Show(Page.Title);
                    }
                    break;
                case "save":Save();break;
                case "quit":
                    if(Slot>0)Save(false);
                    Application.Quit();break;
                case "time":Show(Page.Time);break;
                case "season":ChangeTime(State.hour,Mathf.Clamp(val,0,3));Show(Page.Play);break;
                case "hour":ChangeTime(PresetHours[Mathf.Clamp(val,0,PresetHours.Length-1)],State.season);Show(Page.Play);break;
                case "weather":State.weather=1-State.weather;Show(Page.Play);break;
                case "mail":Show(Page.Mail);sound.Sound("paper",.9f);break;
                case "read":
                    if(State.mail.Count==0)break;
                    if(!State.mail[Entry].read)
                    {
                        post.Reply(Entry);
                        sound.Sound("bell",1.34f);
                        Say("garland");
                    }
                    break;
                case "next":case "previous":
                    Entry=(Entry+State.mail.Count+(key=="next"?1:-1))%Mathf.Max(1,State.mail.Count);
                    sound.Sound("paper",1.08f);
                    break;
                case "switch":
                    if(view.Photo)view.ToggleCamera();
                    brush.Choose(Tool.Survey);
                    view.SwitchView();
                    rotating=panning=false;
                    SetPointer();
                    sound.Sound("paper",.78f);
                    break;
                case "photo":
                    if(hero.Indoors)break;
                    brush.Cancel();
                    view.ToggleCamera();
                    Hidden=false;
                    SetPointer();
                    break;
                case "interact":Interact();break;
                case "capture":if(!shooting)StartCoroutine(Capture());break;
                case "music": case "sound": case "quality":case "clock":case "fog":case "focus":Adjust(key,val);break;
            }
        }

        void Adjust(string key,int d)
        {
            switch(key)
            {
                case "music":prefs.music=Mathf.Clamp01(prefs.music+.1f*d);break;
                case "sound":prefs.sounds=Mathf.Clamp01(prefs.sounds+.1f*d);break;
                case "quality":
                    int n=Application.platform==RuntimePlatform.WebGLPlayer?2:3;
                    prefs.quality=(prefs.quality+n+d)%n;
                    lighting.SetQuality(prefs.quality);break;
                case "clock":prefs.pace=(prefs.pace+3+d)%3;break;
                case "fog":prefs.fog=!prefs.fog;break;
                case "focus":prefs.focus=!prefs.focus;break;
            }
            files.Remember(prefs);
        }

        public void Interact()
        {
            Prompt=hero.Nearby(life.CatPosition);
            var o=hero.target;
            switch(Prompt)
            {
                case "pet":
                    hero.Pet(life.CatPosition);
                    life.Pet();
                    sound.Sound("cat",UnityEngine.Random.Range(.95f,1.08f));
                    Say(ui.Format("affinity",State.affinity));
                    break;
                case "use_house":
                    hero.GoInside(o);
                    view.SetLook(0,5.8f);
                    sound.Sound("build",.62f);
                    flash=.28f;
                    break;
                case "exit_home":
                    float a=hero.room.House.yaw;
                    hero.GoOutside();
                    view.SetLook(a+180,12);
                    flash=.28f;
                    break;
                case "use_bench":
                    if(hero.Indoors)hero.Sit(hero.room.Seat.position,90);
                    else
                    {
                        hero.Sit(o.at.Up(o.altitude+.51f),o.yaw);
                        view.SetLook(o.yaw+27,12);
                    }
                    sound.Sound("paper",.84f);
                    break;
                case "stand":hero.Stand();break;
                case "hearth":hero.room.Stoke();sound.Sound("build",.51f);break;
                case "clock_room":Act("time");break;
                case "desk_room":Act("mail");break;
                case "use_well":sound.Sound("splash");Say("well_water");break;
                case "use_post":Act("mail");break;
                case "use_lamp":
                    State.lamp=!State.lamp;Say(State.lamp?"light_on":"light_off");
                    sound.Sound("bell",.9f);break;
                case "use_dock":
                    State.hour=18.18f;
                    sound.Sound("splash");break;
            }
        }

        public void Committed(bool done)
        {
            if(!string.IsNullOrEmpty(brush.note))Say(brush.note);
            if(!done)return;
            sound.Sound(brush.tool==Tool.Water?"splash":brush.tool==Tool.Erase?"paper":"build",UnityEngine.Random.Range(.91f,1.135f));
            Shader.SetGlobalVector("_Disturbance",new Vector4(brush.cursor.x,brush.cursor.y,Elapsed,1));
            var spot=brush.cursor.Up(Mathf.Max(0,world.field.Height(brush.cursor))+.28f);
            Shader.SetGlobalVector("_BayBrush",new Vector4(spot.x,spot.y,spot.z,Elapsed));
            if(brush.note=="bridge")sound.Sound("bell",1.18f,.71f);
        }

        void Update()
        {
            if(!ready || finishing)return;
            if(hunt!=null)
            {
                hunt.Tick(Mathf.Min(.077f,Time.deltaTime));
                if(hunt.Exit)
                {
                    bool returnToTitle=hunt.Running && !Trial;
                    hunt.Dispose();hunt=null;Show(Page.Title);
                    if(returnToTitle)
                    {
                        hunt=new HuntGame(this);
                        hunt.ReplayOpening(true);
                        hunt.Tick(0);
                    }
                }
                return;
            }
            float dt=Mathf.Min(.077f,Time.deltaTime);
            if(!Driven)InputTick(dt);
            if(noteTimer>0){noteTimer-=dt;if(noteTimer<=0)Toast="";}
            flash=Mathf.Max(0,flash-dt);
            bool active=page==Page.Play || page==Page.Title;
            sound.Mix(dt,hero.Indoors,!active,State.weather==1 && State.season!=3);
            if(page==Page.Gallery)
            {
                gallery.Tick(Time.unscaledTime,dt);
                lighting.Indoors=false;
                lighting.TiltShift=0;
                lighting.Update(10.52f,0,0,Time.unscaledTime,11,true);
                return;
            }
            if(!active)return;
            Elapsed+=dt;
            if(page==Page.Title)
            {
                State.heading=-12+10*Mathf.Sin(.081f*Elapsed);
                State.elevation=25.15f+.82f*Mathf.Sin(.069f*Elapsed);
            }
            else
            {
                int hour=(int)State.hour;
                State.hour+=dt*(prefs.pace==0?0:prefs.pace==1?.032f:.32f);
                if(State.hour>=24){State.hour-=24;State.day++;}
                if((int)State.hour!=hour && (int)State.hour%6==0 && State.map.lots.Exists(o=>o.kind==Kind.PostOffice))
                    sound.Sound("chime",1,.62f);
                saving+=dt;
                if(saving>45 && !brush.drawing)Save(false);
                if(!view.Photo)
                {
                    var walk=Driven?DrivenWish:MoveAxis();
                    hero.Tick(Elapsed,dt,Driven?walk:view.Forward.Side()*walk.x+view.Forward*walk.y,
                        !Driven && Press(Key.Space),!Driven && Shift);
                    Prompt=hero.Nearby(life.CatPosition);
                }
            }
            view.Update(dt);
            lighting.Fog=prefs.fog;
            lighting.TiltShift=prefs.focus && !view.Photo?1:0;
            lighting.Indoors=hero.Indoors;
            lighting.Update(State.hour,State.season,State.weather,Elapsed,view.Distance,hero.Walking);
            world.models.Update(dt,Elapsed,State.hour,lighting.Night);
            life.Tick(hero,Elapsed,dt,lighting.Night);
            post.Tick(Elapsed,dt,lighting.Night,lens);
            var before=harbor.stage;
            harbor.Tick(dt,Elapsed,lighting.Night);
            if(before==Harbor.Stage.Disembark && harbor.stage==Harbor.Stage.Visit && page==Page.Play)Say("arrived");
            nature.Tick(Elapsed,dt,lighting.Night);
            effects.FloatHeart(life.CatPosition,life.Purr);
            letterTimer-=dt;
        }

        void LateUpdate()
        {
            if(hunt!=null){hunt.Late();return;}
            if(!ready || page==Page.Gallery || hero.Indoors)return;
            world.flora.Draw(lens,prefs.quality,State.season);
            world.hills.Draw(lens);
        }

        void OnGUI()
        {
            if(hunt!=null){hunt.Draw();return;}
            if(!ready && (!Trial || Has("--tide-proof")) && Event.current.type==EventType.Repaint)
            {
                GUI.DrawTexture(new Rect(0,0,Screen.width,Screen.height),Texture2D.whiteTexture,
                    ScaleMode.StretchToFill,true,0,new Color32(9,21,36,255),0,0);
                return;
            }
            if(ui!=null && Event.current.type==EventType.Repaint)ui.Draw(ready,noteTimer>0?Toast:"",flash);
        }

        IEnumerator Capture()
        {
            shooting=true;
            bool old=Hidden;
            Hidden=true;brush.Hide();
            bool saved=false;
            try
            {
                yield return new WaitForEndOfFrame();
                var image=ScreenCapture.CaptureScreenshotAsTexture();
                string name="Windpost-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".png";
                byte[] bytes=image.EncodeToPNG();
                Destroy(image);
#if UNITY_WEBGL && !UNITY_EDITOR
                SavePostcard(bytes,bytes.Length,name);
                saved=true;
#else
                try
                {
                    string folder=Environment.GetFolderPath(Environment.SpecialFolder.MyPictures);
                    if(!Directory.Exists(folder))folder=Application.persistentDataPath;
                    File.WriteAllBytes(Path.Combine(folder,name),bytes);
                    saved=true;
                }
                catch(Exception)
                {
                    try
                    {
                        File.WriteAllBytes(Path.Combine(Application.persistentDataPath,name),bytes);
                        saved=true;
                    }
                    catch(Exception e){Debug.LogError("Windpost capture: "+e.Message);}
                }
#endif
            }
            finally
            {
                shooting=false;
                Hidden=old;
            }
            Say(saved?"photo_saved":"failed");
        }

#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern void SavePostcard(byte[] data,int length,string name);
#endif
        void OnApplicationFocus(bool focus)
        {
            if(!ready || Trial)return;
            if(hunt!=null){hunt.Focus(focus);return;}
            if(!focus)
            {
                rotating=panning=false;
                if(Slot>0 && !brush.drawing)Save(false);
            }
            else SetPointer();
        }

        void OnApplicationQuit()
        {
            finishing=true;
            if(ready && !Trial && Slot>0)Save(false);
        }
        void OnDestroy()
        {
            hunt?.Dispose();
            if(lighting!=null)lighting.Dispose();
            brush?.Dispose();
            world?.Dispose();
            ui?.Dispose();
        }

        partial void BeginProof();
    }
}
