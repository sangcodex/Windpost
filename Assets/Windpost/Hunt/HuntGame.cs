using System;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame : IDisposable
    {
        readonly BayGame bay;
        readonly HuntSettings config;
        readonly HuntArchive book;
        readonly HuntInput[] commands=new HuntInput[2];
        readonly CharacterController[] motors=new CharacterController[2];
        readonly Shadow[] shadows=new Shadow[2];
        internal readonly HuntMotion[] Motion=new HuntMotion[2];
        public readonly Pose[] Bodies=new Pose[2];
        public readonly World World;
        public Transform Root=>World.root;
        public Camera Eye=>bay.lens;
        public HuntState State=new HuntState();
        public bool Host=>Local==0;
        public int Local {get;private set;}
        public string Prompt;
        public HuntTides Tides {get;private set;}
        internal HuntCombat Combat;
        internal readonly HuntWilds Wilds;
        internal GearPlace Station(Hunter h)=>h.pos.y>100?keep.PlaceFor(h):Tides.Station(h);
        HuntKeep keep;
        HuntPort port;
        internal readonly Roadstead Roads;
        internal Squall Weather {get;private set;}
        internal HuntPort Harbour=>port;
        internal HuntKeep Keep=>keep;
        internal HuntLink Link;
        internal HuntInput Driven;
        internal bool Running;
        public bool Exit;
        Hunter Me=>State.players[Local];
        bool Inside=>Me.pos.y>100;
        bool paused,about,confirm,inventory,ready,online,editingIp,focused=true,quitting;
        internal bool DeviceProof;
        internal string ProofIdentity="local-guest";
        int role,seenNotice,seenStage=-1;
        float yaw=180,pitch=14,range=4.65f,buildRange=19,saveClock,toastTime,guardClick;
        float smoothedHeight;
        bool indoors;
        string toast="",ip="127.0.0.1";

        public HuntGame(BayGame parent)
        {
            bay=parent;
            InitializeDirector();
            config=HuntSettings.Load();
            book=new HuntArchive(VoyageFolder(bay));
            LoadComfort();
            PrepareUI();
            ReadTidePreferences();
            bay.world.root.gameObject.SetActive(false);
            World=new World(bay.transform,Quay.Coast(),openSea:true);
            Roads=new Roadstead(this);
            _=new Airborne(World,localRain:true);
            Weather=new Squall(this);
            for(int i=0;i<2;i++)
            {
                var node=Art.Node("Hunter "+i,Root);
                node.gameObject.layer=8;
                var b=motors[i]=node.gameObject.AddComponent<CharacterController>();
                b.enabled=false;b.height=1.51f;b.radius=.247f;b.center=Vector3.up*.769f;
                b.skinWidth=.016f;b.minMoveDistance=0;b.stepOffset=.29f;b.slopeLimit=49;
                Bodies[i]=HunterLivery.Create(node,i);
                shadows[i]=new Shadow(Root,.42f,.31f);
            }
            Tides=new HuntTides(this);
            keep=new HuntKeep(this);
            port=new HuntPort(this);
            Wilds=new HuntWilds(this);
            Combat=new HuntCombat(this);
            // The wardrobe captures only the original body. All outfits share the chore props.
            for(int i=0;i<2;i++)Motion[i]=new HuntMotion(Bodies[i]);
            FocusMaterial();
            Physics.SyncTransforms();
            SelectSlot(bay.Trial || DirectorEnabled || bay.Has("--hunt-preview")?0:Clamp(PlayerPrefs.GetInt("rune.voyage",0),0,HuntArchive.Slots-1));
            Application.wantsToQuit+=TryQuit;
            Debug.Log("HUNT pipeline="+UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline+" trial="+bay.Trial);
        }

        internal void Select(int job,int appearance=-1,int weapon=-1)
        {
            EndPreview();
            role=job;
            var h=State.players[0]=Hunter.Start(role,0,appearance,weapon);
            h.ground=true;h.yaw=189;h.pos=World.field.Place(new Vector2(.1f,15.7f));
            portraitDistance=portraitOffset=0;
            Sound("click",.92f+job*.06f);
        }

        internal void Begin(bool resume,bool network,bool guest)
        {
            if(Running)return;
            if(network && DirectorEnabled){Toast(T("director.solo"));return;}
            if(guest && (!network || resume))return;
            if(guest && !HuntLink.ValidInvitation(Invitation)){Toast(T("voyage.ask"));return;}
            try
            {
                if(!guest)book.Acquire();
                var next=resume?book.Load(World.field.Ground):new HuntState{freeCraft=freeChoice && !guest};
                if(!resume)next.players[guest?1:0]=Hunter.Start(role,guest?1:0,next.wardrobe.Initial(Me.appearance),Me.weapon);
                if(network)Link=new HuntLink(config,!guest,ip,Me,bay.Trial,resume?book.Guest:null,Invitation,ProofIdentity);
                if(!guest && !resume)book.Archive();
                Local=guest?1:0;
                State=next;
                if(!guest)Quay.Refit(World,next);
                keep.SyncChamber(true);
                port.PackChest();
                Physics.SyncTransforms();
                if(!guest && book.NeedsSiteProtection)Wilds.ProtectLegacy();
                Wilds.Apply();
                Combat.Prime();
                if(!guest)State.players[1].active=false;
                online=network;
                ready=!guest;
                if(resume)seenNotice=Me.noticeId;
                smoothedHeight=Me.pos.y;
                yaw=Me.yaw;
                guardClick=.22f;
                for(int i=0;i<2;i++)
                {
                    if(resume)RestoreBody(i);
                    else Warp(i,State.players[i].pos);
                    if(!guest)keep.Recover(i);
                }
                Tides.Dispose();
                Tides=new HuntTides(this);
                KeepVisible(Tides.Vessel);
                Roads.RestoreTideDoor();
                Physics.SyncTransforms();
                if(!guest && resume && State.guestKnown)Tides.ParkGuest();
                if(!guest && (!resume || book.Recovered || book.Upgraded))book.Write(State);
                if(!guest && LocalConfig)
                {
                    PlayerPrefs.SetInt("rune.voyage",book.Slot);
                    PlayerPrefs.Save();
                }
                Running=true;
                confirm=false;
                CloseOpening();
                arriving=!resume && !guest && !freeChoice && Shake>.25f;
                if(book.Recovered)Toast(T("voyage.recovered"));
                else if(book.Upgraded)Toast(T("voyage.upgraded"));
                SetMouse();
                Debug.Log($"HUNT_BEGIN resume={resume} net={network} local={Local} stage={State.stage}");
            }
            catch(Exception ex) when(ex is IOException || ex is UnauthorizedAccessException ||
                ex is System.Net.Sockets.SocketException || ex is FormatException || ex is NotSupportedException ||
                ex is InvalidDataException)
            {
                bool busy=!guest && !book.Locked;
                Running=online=ready=false;Local=0;
                Link?.Dispose();Link=null;
                book.Dispose();
                if(Tides!=null)
                {
                    State=new HuntState();
                    Tides.Dispose();
                    Tides=new HuntTides(this);
                    Warp(0,State.players[0].pos);
                    Warp(1,State.players[1].pos);
                    Select(role);
                }
                Toast(T(busy?"voyage.busy":ex is NotSupportedException?"voyage.newer":"error.open"));
                Debug.LogWarning("Chapter open: "+ex.Message);
            }
        }

        internal void Join(int job,int appearance,int weapon,string ticket)
        {
            bool changed=book.Guest!=ticket || !State.guestKnown;
            book.Guest=ticket;
            if(!State.guestKnown)
            {
                State.players[1]=Hunter.Start(job,1,State.wardrobe.Initial(appearance),weapon);
                State.guestKnown=true;
            }
            else Tides.ParkGuest();
            var other=State.players[1];
            motors[1].gameObject.SetActive(true);
            other.active=true;other.echo=State.stage>=7;
            RestoreBody(1);
            keep.Recover(1);
            if(!changed || Save())Toast(T("joined"));
            Debug.Log($"HUNT_JOIN guest role={other.role} stage={State.stage} suit={other.appearance} weapon={other.weapon}");
        }

        public bool Save(bool acknowledge=false)
        {
            if(!Running || !Host)return false;
            try
            {
                book.Write(State);
                if(acknowledge){Sound("paper");Toast(T("saved"));}
                saveClock=0;
                Debug.Log($"HUNT_SAVE stage={State.stage} wood={State.wood} works={State.tide.works.Count}");
                return true;
            }
            catch(Exception ex) when(ex is IOException || ex is UnauthorizedAccessException || ex is InvalidDataException)
            {
                saveClock=0;Toast(T("error.save"));
                Debug.LogWarning("Chapter save failed: "+ex.Message);
                return false;
            }
        }

        internal void Leave()
        {
            if(!Running || !Host || Save())Exit=true;
        }

        public void Notify(int i,string key)
        {
            var h=State.players[i];
            h.notice=key;
            h.noticeId++;
        }
        bool anchorHint;
        void Toast(string msg,bool atAnchor=false)
        {
            ObserveStory(msg);
            toast=msg;
            toastTime=4.6f;
            anchorHint=atAnchor;
        }
        public void Sound(string key,float pitch=1,float gain=.75f)=>bay.sound.Sound(key,pitch,gain);

        public void Story(int next)
        {
            if(!Host || next!=State.stage+1 || next>10)return;
            State.stage=next;
            State.wardrobe.Discover(next);
            if(next==7)foreach(var h in State.players)h.echo=true;
            Debug.Log("HUNT_STORY "+next);
            saveClock=config.savePeriod-.65f;
        }

        void RestoreBody(int i)
        {
            var h=State.players[i];
            float vertical=h.vertical;
            Warp(i,h.pos);
            h.vertical=vertical;
            State.fight.duel[i].Resume();
        }

        public void Warp(int i,Vector3 pos)
        {
            var h=State.players[i];
            var b=motors[i];
            b.enabled=false;b.transform.position=pos;
            b.enabled=Host && h.active && !h.boat && !h.AtRest;
            h.pos=pos;h.vertical=0;h.scrambling=false;
            b.slopeLimit=49;
        }

        public void Move(int i,Vector3 delta)
        {
            var b=motors[i];
            if(!b.enabled || !b.gameObject.activeInHierarchy)return;
            Vector3 p=b.transform.position;
            float bound=p.y>100?40:Roadstead.Limit;
            delta.x=Clamp(p.x+delta.x,-bound,bound)-p.x;
            delta.z=Clamp(p.z+delta.z,-bound,bound)-p.z;
            if(Combat!=null)Combat.ClearRack(i,p,ref delta);
            b.Move(delta);
            var h=State.players[i];h.pos=b.transform.position;
            if(h.pos.y< -5 || h.pos.y>100 && h.pos.y<405)
                Warp(i,h.pos.y>100?new Vector3(0,420.08f,6):new Vector3(0,1.26f,16));
        }

        void Simulate(float dt)
        {
            State.time+=dt;State.frame++;
            for(int i=0;i<2;i++)
            {
                Hunter h=State.players[i];
                if(!h.active){commands[i]=default;continue;}
                h.hands=Max(0,h.hands-dt);h.cooldown=Max(0,h.cooldown-dt);
                var input=commands[i];
                if(input.stroke.set)
                {
                    keep.RegisterPlan(i,input.stroke);
                    commands[i]=input=default;
                }
                if(input.room.command!=0)
                {
                    keep.Rearrange(i,input.room);
                    commands[i]=input=default;
                }
                if(RestingStep(i,ref input,dt))continue;
                if(input.cast && h.gesture==Chore.Gather)h.hands=0;
                if(input.attack || input.block || input.dodge || input.skill || input.jump ||
                   input.gear.action!=GearAction.None || input.switchWeapon)
                {
                    h.hands=0;
                    if(h.rope.hooked)h.rope=new MoorLine{rest=.71f};
                }
                if(h.hp<=0)
                {
                    commands[i]=default;
                    h.rope=default;h.slide=0;
                    h.revive+=dt;
                    if(h.revive>10 || input.interact && h.revive>1.2f)
                    {
                        h.hp=100;h.revive=0;h.boat=false;
                        Warp(i,new Vector3(i*1.4f,1.26f,16));
                    }
                    continue;
                }
                if(input.gear.action!=GearAction.None)
                {
                    Operate(i,input.gear);
                    commands[i]=input=default;
                }
                if(input.switchWeapon && h.pos.y>100)
                {
                    h.weapon=(h.weapon+1)%HuntMoves.Length.Length;
                    h.Act(Chore.Change);
                    Notify(i,HuntMoves.Labels[h.weapon]);
                }
                if(input.net)Tides.Haul(i);
                else if(input.interact)
                {
                    var mate=State.players[1-i];
                    if(mate.active && mate.hp<=0 && Vector3.Distance(mate.pos,h.pos)<2.25f)
                    {
                        mate.hp=55;mate.revive=0;Notify(1-i,"revived");h.Act(Chore.Gather);
                    }
                    else if(h.boat)Tides.Use(i);
                    else if(Combat.CanFinish(i)){commands[i].execute=input.execute=true;}
                    else if(!keep.Use(i) && !port.Use(i) && !Roads.Use(i,input) && !Wilds.Use(i))Tides.Use(i);
                    if(input.execute || State.fight.duel[i].cut!=Cut.Idle)h.hands=0;
                }
                if(h.boat)
                {
                    if(input.echo)Roads.Pipe(i);
                    if(input.mark){State.marker=h.pos;State.markOwner=i;}
                    h.swimming=h.scrambling=false;
                    h.speed=0;h.rope=default;
                    continue;
                }
                if(h.AtRest){commands[i]=default;continue;}
                if(!Roads.Rune(i,input))port.Tools(i,input);
                float surface=h.pos.y<2?Tides.Level(h.pos.Flat()):-20;
                bool water=surface-h.pos.y>.04f && surface-World.field.Ground(h.pos.Flat())>.08f;
                bool swim=water && surface-h.pos.y>.49f;
                h.swimming=swim;
                if(input.sheathe && State.fight.duel[i].cut==Cut.Idle)h.stowed=!h.stowed;
                if(input.attack || input.block || input.dodge || input.skill || input.switchWeapon)
                    h.stowed=false;
                if(water)h.wet=4;else h.wet=Max(0,h.wet-dt);
                h.ground=motors[i].isGrounded || h.ground && h.vertical<=0 && Abs(h.pos.y-World.field.Height(h.pos.Flat()))<.08f;
                bool spiral=Winding.Track(h.pos,out var arc,.812f);
                float pace=swim?config.swim*(h.gear.pin==Brooch.Fin?1.35f:1):
                    input.stroll?1.72f:input.sprint?6.47f:config.walk;
                if(spiral)
                {
                    h.stowed=true;
                    input.jump=false;
                    pace=input.stroll?1.27f:input.sprint?2.31f:1.846f;
                    input.move=arc.Guide(input.move,State.players[1-i],i,pace,dt);
                }
                if(swim)
                    h.vertical=Clamp((surface-.76f-h.pos.y)*10,-3.5f,4);
                else if(input.jump && h.ground){h.vertical=6.15f;h.ground=false;}
                else if(!h.ground && State.fight.duel[i].cut==Cut.Plunge)
                    h.vertical=MoveTowards(h.vertical,-12,dt*62);
                else h.vertical=h.ground?-3.65f:Max(-18,h.vertical-17*dt);
                float scale=Combat.Mobility(i);
                if(scale>.01f && h.slide<=0)
                {
                    if(input.attack || input.block || input.held || input.skill)h.yaw=input.yaw;
                    else if(input.move.sqrMagnitude>.01f)h.yaw=MoveTowardsAngle(h.yaw,Atan2(input.move.x,input.move.y)*Rad2Deg,dt*760);
                }
                if(!spiral && !swim && !input.stroll && scale<=.92f)pace=config.walk;
                h.speed=pace*scale*input.move.magnitude;
                Vector3 velocity=input.move.normalized.Up(0)*h.speed;
                bool surfing=h.slide>0;
                Vector3 previous=h.pos;
                if(surfing)
                {
                    velocity=Vector2.up.Turn(h.yaw).Up(0)*(12*Min(1,h.slide/Max(.0001f,dt)));
                    h.slide=Max(0,h.slide-dt);
                }
                if(water)velocity+=Tides.Current(h.pos.Flat()).Up(0)*(swim?.76f:.21f);
                Wilds.Tether(i,ref velocity,dt);
                TraverseBeach(i,ref velocity);
                Move(i,(velocity+Vector3.up*h.vertical)*dt);
                keep.Through(i,previous);
                Wilds.Advance(i,previous,dt);
                if(surfing)Combat.Wake(i,previous,h.pos);
                h.ground=motors[i].isGrounded;
            }
            Wilds.Step(dt);
            Combat.Step(dt,commands);
            Tides.Step(dt,commands);
            keep.Step(dt);
            if(State.stage==1 && Combat.Cleared)Story(2);
            if(State.stage==7 && Tides.Managed)Story(8);
            port.Step();
            Roads.Step(dt);
            if((saveClock+=dt)>=config.savePeriod)Save();
        }

        public void Tick(float dt)
        {
            if(Exit)return;
            toastTime-=dt;guardClick-=dt;
            bool scripted=bay.Trial && !DeviceProof;
            bool directing=!scripted && DirectorInput();
            bool navigating=TideFrame(dt,!scripted && focused && !directing);
            if(!scripted && focused && !directing && !navigating)Keys(dt);
            if(Running)
            {
                Link?.Poll(this);
                if(Host && State.players[1].active && Link!=null && !Link.Connected)
                {
                    State.players[1].active=false;
                    motors[1].enabled=false;
                    Tides.ParkGuest();
                    Toast(T("left"));
                    Debug.Log("HUNT_LEFT");
                }
                if(!Host && !Link.Connected)ready=false;
                if(!Host && Link.Connected && !ready)
                {
                    Quay.Refit(World,State);
                    ready=true;yaw=Me.yaw;smoothedHeight=Me.pos.y;seenNotice=Me.noticeId;
                    guardClick=.22f;
                }
                var local=scripted?Driven:directing||navigating||paused||inventory||guardClick>0||!focused||!ready?default:ReadInput(dt);
                if(!scripted && !directing && ready && focused && !paused && pendingOrder.action!=GearAction.None)
                    local=new HuntInput{gear=pendingOrder};
                if(!scripted && !directing)ReadCombatFocus(ref local);
                pendingOrder=default;
                Driven.ClearEdges();
                ArrivalInput(local);
                if(Host && (!paused || online))
                {
                    commands[0]=local;
                    commands[1]=Link?.Take()??default;
                    Simulate(dt);
                }
                Link?.Send(State,local);
                if(Me.noticeId!=seenNotice)
                {
                    seenNotice=Me.noticeId;
                    if(!string.IsNullOrEmpty(Me.notice))Toast(T(Me.notice),Me.notice is "ship.dropped" or "ship.slung");
                }
                if(anchorHint && (!Me.boat || !State.tide.belayed))toastTime=0;
                ObserveAward();
                if(seenStage!=State.stage)
                {
                    seenStage=State.stage;
                    if(seenStage>0)
                    {
                        Sound("chime");
                        if(seenStage==3)
                        {
                            toastTime=0;
                            receivedAt=State.time;
                        }
                        else Toast(StoryNotice(seenStage));
                    }
                }
            }
            Render(dt);
        }

        public void Dispose()
        {
            bay.sound.Ambience=-1;
            StopDirector();
            ReleaseOpening();
            Application.wantsToQuit-=TryQuit;
            if(furnishing)FinishDecorating();
            if(Running && Host && !Exit && !quitting)Save();
            if(chart!=null)chart.Dispose();
            book.Dispose();
            Link?.Dispose();Combat.Dispose();keep.Dispose();Tides.Dispose();
            Weather.Dispose();
            Roads.Dispose();
            HuntMotion.ClearGrass();
            Shader.SetGlobalVector(subjectId,Vector4.zero);
            UnityEngine.Object.Destroy(actorMaterial);
            if(reticle)UnityEngine.Object.Destroy(reticle);
            World.Dispose();
            Cursor.lockState=CursorLockMode.None;
            Cursor.visible=true;
            bay.world.root.gameObject.SetActive(true);
            bay.world.terrain.Bind();
        }
    }
}
