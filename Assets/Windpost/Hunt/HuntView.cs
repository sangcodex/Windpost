using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        static bool Press(Key key)=>Keyboard.current!=null && Keyboard.current[key].wasPressedThisFrame;
        static bool Down(Key key)=>Keyboard.current!=null && Keyboard.current[key].isPressed;
        float zoom,focus,aiming,launchFloor,airTime,clearancePitch,workPitch=61;
        float combatSide=-1;
        Material actorMaterial;
        readonly RaycastHit[] viewHits=new RaycastHit[24];
        static readonly int subjectId=Shader.PropertyToID("_HuntSubject");
        bool cutaway;
        bool watching;
        float watchYaw,watchPitch,detailZoom,shoulder;
        internal bool Watching=>watching;
        internal bool ViewBuild;
        internal float CameraYaw {get=>yaw;set=>yaw=value;}
        internal float CameraPitch {get=>pitch;set=>pitch=Clamp(value,-24,64);}
        internal void KeepVisible(Transform root)
        {
            var source=Art.Finish("Enamel");
            foreach(var r in root.GetComponentsInChildren<MeshRenderer>(true))
                if(r.sharedMaterial==source)r.sharedMaterial=actorMaterial;
        }

        void FocusMaterial()
        {
            var source=Art.Finish("Enamel");
            actorMaterial=new Material(source){name="Hunt actor"};
            actorMaterial.SetFloat("_Hunter",1);
            KeepVisible(Tides.Vessel);
            for(int j=0;j<2;j++)
            {
                KeepVisible(Bodies[j].root);
                KeepVisible(Combat.Stance(j).Equipment);
            }
        }

        void Cutaway(bool hide)
        {
            if(hide==cutaway)return;
            cutaway=hide;
            Bodies[Local].root.gameObject.SetActive(!hide);
            Combat.Stance(Local).Equipment.gameObject.SetActive(!hide && Me.hp>0 && !Me.boat && !Me.AtRest && !Me.pole.Active);
        }

        float CameraRoom(Vector3 from,Vector3 direction,float distance)
        {
            if(!keep.GateRay(from,from+direction*distance,out float t,out var shift))
                return SightRange(from,direction,distance);
            float before=t*distance;
            float visible=SightRange(from,direction,before);
            if(visible<before)return visible;
            return before+SightRange(from+shift+direction*before,direction,distance-before);
        }

        float SightRange(Vector3 from,Vector3 direction,float distance)
        {
            int count=Physics.SphereCastNonAlloc(from,.19f,direction,viewHits,distance+.14f,
                ~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore);
            for(int i=0;i<count;i++)
            {
                var hit=viewHits[i];
                if(hit.collider.gameObject.layer==12 && hit.point.y>432.683f)continue;
                var size=hit.collider.bounds.size;
                // Narrow posts can pass across the lens in one frame. The sightline
                // shader cuts out their overlap without throwing the camera forward.
                if(!Inside && !Me.boat && size.x<1.41f && size.z<1.41f && size.y>.47f)continue;
                bool approach=from.y>424.16f && from.z>3.641f && from.x< -5.4f || from.y>431.38f;
                if(Inside && (!approach && size.x<.87f && size.z<.87f && size.y>1.7f ||
                    size.y<=1.18f && Min(size.x,size.z)<.241f ||
                    size.y>4.92f && Min(size.x,size.z)<.16f))continue;
                distance=Min(distance,Max(.05f,hit.distance-.13f));
            }
            return distance;
        }
        bool Building=>Tides.Building || ViewBuild;
        void SetMouse()
        {
            bool capture=Running && ready && focused && !paused && !inventory && !surveying && !furnishing && !Building && !bay.Trial;
            var mode=capture?CursorLockMode.Locked:CursorLockMode.None;
            if(Cursor.lockState!=mode)Cursor.lockState=mode;
            bool visible=!capture && !bay.Trial;
            if(Cursor.visible!=visible)Cursor.visible=visible;
        }
        void Keys(float dt)
        {
            if(StoryKeys(dt))return;
            if(Tides.Naming)return;
            var gamepad=Gamepad.current;
            if(Press(Key.Escape) || Running && (gamepad?.startButton.wasPressedThisFrame==true ||
                (paused || !ready || surveying) && gamepad?.buttonEast.wasPressedThisFrame==true))
            {
                if(about)about=false;
                else if(furnishing)
                {
                    if(carried>=0)PutBack();
                    else FinishDecorating();
                }
                else if(surveying)ChartFold();
                else if(comfort)comfort=false;
                else if(inventory)inventory=false;
                else if(confirm)confirm=false;
                else if(checkingGuest)checkingGuest=false;
                else if(!Running)ReplayOpening(true);
                else if(!ready)Exit=true;
                else if(paused || !Tides.CancelPlan())paused=!paused;
                guardClick=.15f;
                SetMouse();return;
            }
            if(!Running)
            {
                if(!about && !editingIp)DressKeys(dt);
                if(!about && !editingIp && Press(Key.B) && (confirm || !book.Exists))freeChoice=!freeChoice;
                if(!about && !editingIp && !confirm)
                {
                    for(int n=0;n<5;n++)if(Press((Key)((int)Key.Digit1+n)))Select(n);
                    if(Press(Key.Enter) || Press(Key.NumpadEnter) || Gamepad.current?.buttonSouth.wasPressedThisFrame==true)RequestDeparture(book.Exists,duoPage,false);
                }
                return;
            }
            if(!ready){SetMouse();return;}
            if(RoomKeys())return;
            if(ChartTools())return;
            if(Press(Key.L) && !paused && !Building){OpenNotes();return;}
            if(Press(Key.I) && !paused)
            {
                if(inventory){inventory=false;guardClick=.19f;SetMouse();}
                else if(ready && !Building)OpenPack(false);
                return;
            }
            if(inventory && !paused){PackKeys();return;}
            if(paused || inventory)return;
            if(Press(Key.F5) && Host)Save(true);
            if(Press(Key.LeftAlt))yaw=Me.yaw;
            if(!Building)PilotLook(dt);
            var m=Mouse.current;
            if(m==null)return;
            if(!Building || m.middleButton.isPressed)
            {
                var d=m.delta.ReadValue()*config.sensitivity;
                if(Me.rest==Resting.Scope)d*=sightFov/51;
                yaw=Repeat(yaw+d.x+180,360)-180;
                if(!Building)pitch=Clamp(pitch-d.y,-24,64);
                else workPitch=Clamp(workPitch-d.y,30,78);
            }
            float wheel=Clamp(m.scroll.ReadValue().y,-3,3);
            if(Me.rest==Resting.Scope)sightFov=Clamp(sightFov-wheel*2,6,34);
            else if(watching)detailZoom=Clamp(detailZoom-wheel*2,-27,18);
            else if(Building)buildRange=Clamp(buildRange-wheel*.95f,9,32);
            else range=Clamp(range-wheel*.38f,2.2f,7.4f);
        }

        HuntInput ReadInput(float dt)
        {
            if(furnishing)return RoomCommand();
            if(surveying)return ChartCommand();
            if(Me.rest==Resting.Scope && restView==Resting.Scope)return PilotLens(LensCommand(),dt);
            var input=new HuntInput{yaw=yaw,elevation=Clamp(14-pitch,-50,38)};
            bool wasBuilding=Building;
            Tides.Read(ref input,dt);
            if(Tides.Naming)return input;
            SetMouse();
            if(wasBuilding && !Building){guardClick=.12f;return default;}
            var move=new Vector2((Down(Key.D)?1:0)-(Down(Key.A)?1:0),(Down(Key.W)?1:0)-(Down(Key.S)?1:0));
            if(Building && !Down(Key.LeftCtrl) && !Down(Key.RightCtrl))
            {
                Tides.PanCamera(move.normalized.Turn(yaw)*(Min(.066f,dt)*buildRange*.64f));
                return input;
            }
            input.move=move.normalized.Turn(yaw);
            if(Building)return input;
            Gamepad pad=Gamepad.current;
            if(pad?.buttonNorth.wasPressedThisFrame==true && !CleanFrame)
            {
                UsingPad=true;
                OpenPack(false);
                return default;
            }
            bool interact=Press(Key.E) || pad?.buttonWest.wasPressedThisFrame==true;
            if(interact && !Me.boat && !Me.AtRest && (Station(Me) is GearPlace.Smith or GearPlace.Wardrobe ||
                Inside && keep.ChestHere(Me) ||
                Me.pos.y<64 && Station(Me)!=GearPlace.Road))
            {
                OpenPack(Station(Me)==GearPlace.Smith);
                return default;
            }
            var m=Mouse.current;
            if(m!=null && m.rightButton.wasPressedThisFrame)UsingPad=false;
            if(m!=null && m.rightButton.isPressed && Inside && move.sqrMagnitude<.01f && Me.speed<.18f)
            {
                float tilt=5;
                if(keep.AtWindow(Me,out _,out var angle) || keep.Detail(Me,out _,out angle,out tilt,out _))
                {
                    if(!watching)
                    {
                        watching=true;watchYaw=yaw;watchPitch=pitch;
                        yaw=angle;pitch=tilt;detailZoom=0;
                    }
                    return new HuntInput{yaw=watchYaw};
                }
            }
            input.attack=m!=null && m.leftButton.wasPressedThisFrame;
            input.held=m!=null && m.leftButton.isPressed;
            input.release=m!=null && m.leftButton.wasReleasedThisFrame;
            input.block=m!=null && m.rightButton.isPressed;
            input.guardTap=m!=null && m.rightButton.wasPressedThisFrame;
            input.skill=Press(Key.Q);
            input.interact=interact;
            input.dodge=Press(Key.LeftShift) || Press(Key.RightShift);
            input.stroll=Down(Key.V);
            input.sprint=Down(Key.LeftCtrl) || Down(Key.RightCtrl);
            input.sheathe=Press(Key.T);
            input.switchWeapon=Press(Key.F);
            input.jump=Press(Key.Space);
            input.cable=Press(Key.X);
            input.echo=Press(Key.G);
            input.tide=Press(Key.R);
            input.mark=Press(Key.M);
            input.heal=Press(Key.C);
            input.share=Press(Key.H);
            input.cast=Press(Key.Z);
            input.net=Press(Key.J);
            if(Press(Key.Y))Tides.Offer(ref input);
            if(pad!=null)PilotCommands(pad,ref input);
            return input;
        }

        void Render(float dt)
        {
            Prompt="";
            float t=Running?State.time:PortraitClock;
            var town=World.town;
            town.hour=Repeat(PortLedger.Clock(State.time),24);
            town.weather=Tides.StormPower>.24f || Repeat(State.time,340)>296?1:0;
            bool sheltered=Inside && (Me.pos.y<431.6f || Me.pos.x< -6.84f) || Roads.InOffice(Me.pos);
            if(atSea){town.hour=OpeningHour;town.weather=seaLight==3?1:0;t=seaTime;}
            else if(!Running)town.hour=7.29f;
            DirectorSky();
            Weather.Update(t,sheltered,Tides.StormPower>.24f);
            for(int i=0;i<2;i++)
            {
                var h=State.players[i];
                var body=Bodies[i];
                var motor=motors[i].transform;
                HuntMotion.Grass(i,h,Running);
                if(motor.gameObject.activeSelf!=h.active)motor.gameObject.SetActive(h.active);
                shadows[i].plane.gameObject.SetActive(h.active && !h.boat && !h.AtRest && h.pos.y>0);
                if(!h.active)continue;
                Combat.Stance(i).Equipment.localPosition=Vector3.zero;
                HunterLivery.Travel(body,VisibleAppearance(i));
                if(!Host || !Running)
                {
                    motor.position=(motor.position-h.pos).sqrMagnitude>4 || !Running?h.pos:
                        Vector3.Lerp(motor.position,h.pos,1-Exp(-dt*27));
                }
                var spot=motor.position;
                bool swim=h.swimming && !h.boat && !h.scrambling;
                body.root.localPosition=Vector3.zero;
                body.root.rotation=Quaternion.Euler(swim?46:0,h.yaw,0);
                body.Person(t,dt,h.speed,h.boat?1:0,0,Running&&!h.ground&&!h.boat&&!swim);
                if(!Running)
                {
                    body.Joint("Body").localPosition=Vector3.up*.58f;
                    if(State.fight.duel[i].cut==Cut.Roll)Motion[i].Prepare(this,i,t,dt);
                }
                else Motion[i].Prepare(this,i,t,paused && !online?0:dt);
                bool onDeck=spot.y>100 || h.ground;
                shadows[i].Follow(spot,World.field,h.yaw,onDeck?0:Max(0,spot.y-World.field.Height(spot.Flat())),onDeck);
            }
            keep.Render(dt);
            port.Render(dt);
            Tides.ApplyRemote();
            Combat.Render(dt);
            port.Pet();
            Roads.Render(dt);
            Tides.Render(dt);
            var other=State.players[1-Local];
            if(Me.AtRest)Prompt=Me.rest==Resting.Seated?keep.TablePrompt(Me):T("rest.rise");
            if(other.active && other.hp<=0 && Vector3.Distance(other.pos,Me.pos)<2.25f)Prompt=T("rescue");
            else if(Combat.CanFinish(Local))Prompt=T("fight.finish");
            if(!DirectorCamera())CameraStep(dt,t);
            keep.ShowDistantHunter();
            bay.lighting.Indoors=sheltered;
            bay.lighting.TiltShift=0;
            bay.lighting.Update(town.hour,town.season,town.weather,t,range,true,Weather.Intensity);
            keep.Windows(bay.lighting.Quality);
            World.models.Update(dt,t,town.hour,bay.lighting.Night);
            bay.sound.Mix(dt,sheltered,paused,town.weather==1);
            DirectorFocus();
        }

        Vector2 deskFrame;
        float readingDrawer;
        Vector3 drawerFocus;
        void CameraStep(float dt,float t)
        {
            if(inspection)inspection.enabled=false;
            Eye.fieldOfView=Running?Building?48:Inside?69:61:39;
            Shader.SetGlobalVector(subjectId,Vector4.zero);
            if(furnishing)
            {
                if(!ready || paused || !focused || !HuntKeep.InRoom(Me))FinishDecorating();
                else {RoomCamera();return;}
            }
            if(!Running)
            {
                if(atSea)OpeningLens();else if(CastingCard)ComposeCard();else Portrait(dt);
                return;
            }
            if(indoors!=Inside)
            {
                indoors=Inside;smoothedHeight=Me.pos.y;
                bool crossing=Inside?Me.pos.z>7.94f && Abs(Me.pos.y-420)<2:Me.pos.z<4.356f;
                if(!crossing || Abs(Me.pos.x)>1.36f)
                {
                    yaw=Me.yaw;pitch=Inside?13.5f:14;zoom=clearancePitch=shoulder=0;
                }
            }
            if(watching)
            {
                if(Inside && !inventory && !surveying && !paused && focused &&
                    Mouse.current!=null && Mouse.current.rightButton.isPressed && Me.speed<.18f)
                {
                    bool pane=keep.AtWindow(Me,out var here,out float face);
                    float lens=64;
                    if(pane || keep.Detail(Me,out here,out face,out _,out lens))
                    {
                        Cutaway(true);
                        float arc=pane?36:72;
                        yaw=face+Clamp(DeltaAngle(face,yaw),-arc,arc);
                        pitch=Clamp(pitch,-24,pane?34:64);
                        Eye.fieldOfView=Clamp(lens+detailZoom,29,81);
                        Eye.transform.SetPositionAndRotation(here,Quaternion.Euler(pitch,yaw,0));
                        Prompt=T(pane?"keep.watch":"keep.detail");
                        return;
                    }
                }
                if(Inside){yaw=watchYaw;pitch=watchPitch;}
                Cutaway(false);
                watching=false;
            }
            if(inventory && !Me.boat && Me.hp>0)
            {
                Cutaway(false);
                OutfitCamera();
                return;
            }
            if(Me.rest==Resting.Scope){SightCamera();return;}
            if(Me.rest==Resting.Pealing){WindCamera();return;}
            if(restView is Resting.Scope or Resting.Pealing)
            {
                yaw=oldYaw;pitch=oldPitch;
                smoothedHeight=Me.pos.y;zoom=0;
            }
            if(Me.AtRest && !Building){RestCamera();return;}
            restView=Resting.None;
            var target=motors[Local].transform.position;
            var d=State.fight.duel[Local];
            bool onFoot=!Inside && !Me.boat && !Me.swimming && !Me.pole.Active && !Building && Me.hp>0;
            bool fighting=onFoot && (d.cut!=Cut.Idle || d.chain>0 || d.grace>0 || UnderThreat());
            bool sight=fighting && HuntMoves.Missile(Me.weapon) && d.cut==Cut.Draw;
            float ease=1-Exp(-dt*11);
            focus=Lerp(focus,fighting?1:0,ease);
            aiming=Lerp(aiming,sight?1:0,ease);
            combatSide=MoveTowards(combatSide,HuntMoves.Missile(Me.weapon)?1:-1,dt*8);
            if(Me.ground || Me.boat || Me.swimming || Me.scrambling || Abs(launchFloor-target.y)>1.65f)
            {
                launchFloor=target.y;airTime=0;
            }
            else airTime+=dt;
            float vertical=target.y<=launchFloor?target.y:
                Lerp(launchFloor,target.y,.26f+.74f*InverseLerp(.45f,.91f,airTime));
            smoothedHeight=Abs(vertical-smoothedHeight)>1.4f?vertical:Lerp(smoothedHeight,vertical,1-Exp(-dt*19));
            target.y=smoothedHeight+(Me.boat?1.32f:1.26f-focus*.121f);
            float angle=Building?workPitch:pitch+focus*6.2f-aiming*7.1f;
            if(onFoot && !sight)angle=Combat.RidgePitch(angle);
            float bearing=yaw;
            float composition=CastCamera(dt,ref target,ref bearing,ref angle);
            CubPortrait(dt,ref target,ref bearing,ref angle);
            StairCamera(dt,ref target,ref bearing,ref angle);
            var desired=onFoot && !fighting?Roads.AtDesk(bearing):Vector2.zero;
            deskFrame=Vector2.Lerp(deskFrame,desired,1-Exp(-dt*6.14f));
            if(!onFoot || fighting)deskFrame=Vector2.zero;
            if(deskFrame.sqrMagnitude>.0001f)
            {
                bearing-=29*deskFrame.x+31*deskFrame.y;
                var across=Quaternion.Euler(0,bearing,0)*Vector3.right;
                float gap=CameraRoom(target,across,.32f*deskFrame.x+.387f*deskFrame.y);
                target+=across*gap;
            }
            float read=Roads.ReadDrawer(yaw,out var page);
            if(read>0)drawerFocus=page;
            readingDrawer=onFoot && !fighting?Lerp(readingDrawer,read,1-Exp(-dt*12)):0;
            if(readingDrawer>.001f)
            {
                var motion=Vector3.Lerp(target,drawerFocus,readingDrawer)-target;
                float space=CameraRoom(target,motion.normalized,motion.magnitude);
                target+=Vector3.ClampMagnitude(motion,space);
                angle=Lerp(angle,38.1f,readingDrawer);
                bearing=LerpAngle(bearing,59,readingDrawer);
            }
            Quaternion view=Quaternion.Euler(angle,bearing,0);
            Vector3 back=view*Vector3.back;
            if(Building)
            {
                Cutaway(false);
                Vector3 shift=Tides.Pan.Up(Tides.AimHeight);
                if(Tides.Building)shift.y-=Max(0,smoothedHeight-2);
                if(Tides.Building && Tides.LivePreview && !Tides.Selecting && Tides.Selected?.Sluice!=true)
                {
                    var p=Tides.WorkPoint;
                    Shader.SetGlobalVector(subjectId,new Vector4(p.x,p.y,p.z,Tides.Printing?4.8f:2.52f));
                }
                Eye.transform.SetPositionAndRotation(target+shift+back*buildRange,view);
                return;
            }
            if(Inside)
            {
                var shift=view*Vector3.right;
                float offset=keep.Detail(Me,out _,out _,out _,out _)?.53f:0;
                shoulder=Lerp(shoulder,offset,ease);
                if(shoulder>.001f)target+=shift*CameraRoom(target,shift,shoulder);
            }
            else if(focus>.01f)
            {
                var shift=view*(combatSide>0?Vector3.right:Vector3.left);
                // Raise the drawn bow's sightline above the helmet and
                // leave room for the locked target beyond the shoulder.
                if(aiming>.01f)target.y+=CameraRoom(target,Vector3.up,aiming*.57f);
                float offset=Abs(combatSide)*(focus*.34f+aiming*.79f);
                if(Physics.SphereCast(target,.19f,shift,out var wall,offset+.07f,~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore))
                    offset=Max(0,wall.distance-.07f);
                // Before a stall forces the near cutaway, try easing the
                // sightline back towards the centre of the lane.
                if(sight && offset>.1f && CameraRoom(target+shift*offset,back,2.2f)<1.94f)
                {
                    for(int j=2;j>=0;j--)
                    {
                        float test=offset*j/3;
                        if(CameraRoom(target+shift*test,back,2.2f)<2.1f)continue;
                        offset=test;
                        break;
                    }
                }
                target+=shift*offset;
            }
            float wish=Inside?Min(3.25f,range):Me.boat?range+1.37f:Max(2.19f,range+.31f*focus-aiming*1.735f);
            if(deskFrame.sqrMagnitude>.0001f)wish=Lerp(wish,Min(wish,2.469f),Max(deskFrame.x,deskFrame.y));
            if(readingDrawer>.001f)wish=Lerp(wish,1.61f,readingDrawer);
            if(turnStep>0)wish=Lerp(wish,2.02f,turnStep);
            if(!Inside && !Me.boat)
            {
                float blend=keep.PorchBlend(Me.pos);
                wish=Lerp(wish,Min(3.25f,range),blend);
                Eye.fieldOfView=Lerp(Eye.fieldOfView,69,blend);
            }
            if(rodView>.001f)wish=Lerp(wish,composition,rodView);
            if(portrait>0)wish=Lerp(wish,Max(1.95f,2.11f+(range-4.65f)*.59f),SmoothStep(0,1,portrait));
            float free=CameraRoom(target,back,wish);
            float lift=0;
            if(Inside && free<2.16f && angle<54)
            {
                float best=free;
                for(float up=angle+6;up<Min(53,angle+25);up+=6)
                {
                    var test=Quaternion.Euler(up,bearing,0)*Vector3.back;
                    float room=CameraRoom(target,test,Min(wish,2.44f));
                    if(room<best+.115f)continue;
                    lift=up-angle;
                    best=room;
                    if(room>=2.24f)break;
                }
            }
            bool leaving=!Inside && Abs(Me.pos.x)<1.76f && Me.pos.z>=3 && Me.pos.z<6.44f && Abs(DeltaAngle(yaw,0))<57;
            if(!leaving && (onFoot || Me.boat) && free<Min(2.6f,wish-.09f) && angle<56 && !sight &&
               (Me.boat || !HuntMoves.Missile(Me.weapon) || pitch>6))
            {
                for(float up=angle+10;up<67;up+=10)
                {
                    var test=Quaternion.Euler(up,bearing,0)*Vector3.back;
                    if(CameraRoom(target,test,wish)<Min(3.26f,wish))continue;
                    lift=up-angle;
                    break;
                }
            }
            clearancePitch=Lerp(clearancePitch,lift,1-Exp(-dt*8.8f));
            if(clearancePitch>.1f)
            {
                view=Quaternion.Euler(Min(70,angle+clearancePitch),bearing,0);
                back=view*Vector3.back;
                free=CameraRoom(target,back,wish);
            }
            // During a roll the normal easing can spend the entire tuck inside the near cutaway.
            // Try an unobstructed, steeper view before hiding both the body and the held blade.
            if(onFoot && d.cut==Cut.Roll && free<1.9f)
            {
                for(int i=0;i<4;i++)
                {
                    float pitchTest=Min(75,Max(35,angle+16)+i*13);
                    var candidate=Quaternion.Euler(pitchTest,bearing,0);
                    float room=CameraRoom(target,candidate*Vector3.back,wish);
                    if(room<=free)continue;
                    free=room;
                    view=candidate;
                    back=view*Vector3.back;
                    clearancePitch=pitchTest-angle;
                    if(free>2.65f)break;
                }
                if(free>=1.91f)zoom=Max(zoom,1.91f);
            }
            wish=free;
            zoom=zoom<=0?wish:Min(wish,Lerp(zoom,wish,1-Exp(-dt*10)));
            Vector3 pos=target+back*zoom+Combat.Kick;
            float sightRadius=Inside || leaving?(cutaway?1.19f:.87f):(cutaway?1.89f:1.53f);
            bool hidden=zoom<sightRadius;
            if(!hidden && (Inside || leaving) && zoom<1.94f)
            {
                float near=InverseLerp(1.94f,.87f,zoom);
                target.y-=.216f*near;
                pos=target+back*zoom;
                Eye.fieldOfView=Lerp(Eye.fieldOfView,82,near);
            }
            Cutaway(hidden);
            if(cutaway)pos=target+back*Min(.19f,zoom)+Vector3.up*.11f;
            if(!Inside)pos.y=Max(pos.y,Tides.Level(pos.Flat())+.25f);
            if(!hidden)
            {
                var subject=motors[Local].transform.position+Vector3.up*.884f;
                Shader.SetGlobalVector(subjectId,new Vector4(subject.x,subject.y,subject.z,Inside?.99f:Me.boat?2.33f:1.033f));
            }
            Crane(ref pos,ref view);
            keep.PassLens(target,ref pos);
            Eye.transform.SetPositionAndRotation(pos,view);
        }

        bool UnderThreat()
        {
            foreach(var e in State.fight.enemies)
                if((e.wind>0 || e.rush>0 || e.entangle>0 && e.track>0) &&
                   (e.pos-Me.pos).sqrMagnitude<37)return true;
            return false;
        }

        public void Late()
        {
            if(Eye.transform.position.y>100){keep.DrawQuay(bay.prefs.quality);return;}
            World.flora.Draw(Eye,bay.prefs.quality,World.town.season);
            World.hills.Draw(Eye);
        }
    }
}
