using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Carving;

namespace Windpost
{
    // The missing berth appears as a paper slip first, then as a second light.
    sealed partial class HuntPort
    {
        readonly HuntGame g;
        readonly Pose ferrier,child;
        readonly QuayNames names;
        readonly Transform box;
        readonly Transform[] waves=new Transform[2];
        readonly Vector3 berth=new Vector3(-1.42f,1.2f,15.66f);
        readonly Vector3 post=new Vector3(1.75f,1.2f,10.35f);
        readonly Vector3 stash=new Vector3(-3,1.2f,12);
        readonly Vector3 bell=new Vector3(2.7f,1.2f,16.7f);
        readonly int[] emitted=new int[2];
        readonly float[] step=new float[2];
        HuntState S=>g.State;

        Transform Place(string model,Vector3 at,float yaw=0)
        {
            var t=Art.Model(model,g.Root);
            t.SetPositionAndRotation(at,Quaternion.Euler(0,yaw,0));
            return t;
        }

        public HuntPort(HuntGame game)
        {
            g=game;
            names=new QuayNames(g);
            ferrier=KeepKit.Resident("Chixi",g.Root,berth,75);
            child=KeepKit.Resident("Xiaohe",g.Root,new Vector3(-4,1.2f,12),164);
            box=Place("TrailKit/Strongbox",stash,15);
            KeepKit.Solid(box,new Vector3(0,.36f,0),1.038f,.72f,.706f);
            var fabric=Place("Worksites/Market",new Vector3(-7.625f,1.2f,14.43f),104);
            KeepKit.Solid(fabric,new Vector3(0,.553f,0),1.94f,1.106f,.871f);
            KeepKit.Solid(fabric,new Vector3(0,2.19f,0),2.14f,.21f,1.044f);
            var fish=Place("Worksites/Fish",new Vector3(-5.27f,1.2f,9.79f),44);
            KeepKit.Solid(fish,new Vector3(0,.46f,0),1.86f,.94f,.84f);
            var gantry=Place("Deepwork/Gantry",new Vector3(-7.04f,1.2f,16.852f),180);
            for(int side=-1;side<=1;side+=2)
            {
                KeepKit.Solid(gantry,new Vector3(2.784f*side,2.28f,0),.491f,4.56f,.583f);
                KeepKit.Solid(gantry,new Vector3(2.784f*side,.21f,0),.602f,.42f,1.31f);
                KeepKit.Solid(fabric,new Vector3(.9f*side,1.61f,-.31f),.088f,1.11f,.09f);
                KeepKit.Solid(fish,new Vector3(.802f*side,1.35f,-.259f),.084f,.94f,.083f);
            }
            KeepKit.Solid(gantry,new Vector3(0,4.764f,0),6.17f,.699f,.548f);
            MakeDesk();
            PrepareQuay(fabric,fish);
            PrepareSeal();
            Gulls();
            for(int i=0;i<2;i++)
            {
                var halo=new Carving();
                for(int j=0;j<32;j++)
                    halo.Tube(Vector2.up.Turn(j*11.25f).Up(0),Vector2.up.Turn((j+.82f)*11.25f).Up(0),.015f,Color(0x7cdac8,Glow),5);
                waves[i]=Art.Surface(g.Root,halo.Mesh("Resonance"),Art.Finish("Enamel"),false);
            }
        }
        string Nearby(Hunter h)
        {
            if(h.boat || h.pos.y>4)return null;
            if(S.stage>=2 && Vector3.Distance(h.pos,post)<(S.stage==2?2.38f:1.69f))
                return S.stage==2?"receipt":Log.Pending?"copy":"review";
            if(Vector3.Distance(h.pos,berth)<2.05f)return "ferry";
            if(S.loot==0 && Vector3.Distance(h.pos,stash)<1.92f)return "stash";
            var apprentice=ApprenticeAt(S.time,out _,out _);
            if((h.pos-apprentice).sqrMagnitude<1.82f*1.82f)return "apprentice";
            if((h.pos-names.Rack).sqrMagnitude<1.56f*1.56f)
                return S.keep.under.finds==15 && !S.keep.under.delivered?"leaveLamp":"rack";
            if(Vector3.Distance(h.pos,bell)<1.7f)return "bell";
            if((Shy || Feeding) && !h.boat && (h.pos-shelf).sqrMagnitude<5)return null;
            if(SealNear(h))return Log.friend?"pat":"seal";
            return null;
        }

        public bool Use(int i)
        {
            var h=S.players[i];
            switch(Nearby(h))
            {
                case "seal":case "pat":Share(i);break;
                case "receipt":SignReceipt(i,true);break;
                case "copy":case "review":SignReceipt(i,false);break;
                case "ferry":
                    h.Act(Chore.Reach);
                    Face(h,berth);
                    Log.answered=S.time;
                    if(S.stage==0)g.Story(1);
                    else if(h.fish>0 && S.wood>HuntState.MaxStock-h.basket.Price)g.Notify(i,"gear.full");
                    else if(h.fish>0)
                    {
                        S.wood+=h.basket.Price;
                        var kind=h.basket.Take(ref h.fish,true);
                        g.Notify(i,kind==CatchKind.Dart?"trade":kind==CatchKind.Copper?"rod.copper":"rod.seventh");
                    }
                    else g.Notify(i,S.stage==10?"homecoming":"lamp");
                    break;
                case "stash":
                    if(h.ore>HuntState.MaxStock-2 || S.wood>HuntState.MaxStock-8)
                    {g.Notify(i,"gear.full");return true;}
                    h.Act(Chore.Gather);
                    Face(h,stash);
                    box.gameObject.SetActive(false);
                    S.loot=1;h.ore+=2;S.wood+=8;g.Notify(i,"found");g.Sound("build");
                    break;
                case "leaveLamp":case "rack":
                    Face(h,names.Rack);
                    h.Act(Chore.Letter);
                    if(S.keep.under.finds==15 && !S.keep.under.delivered)g.Keep.ReturnParcel(i,true);
                    else g.Notify(i,S.keep.under.delivered?"lock.burning":S.homeAt>0?"port.seven":"port.space");
                    break;
                case "apprentice":
                    Face(h,ApprenticeAt(S.time,out _,out _));
                    h.Act(Chore.Reach);
                    if(g.Keep.ReturnParcel(i))break;
                    g.Notify(i,S.homeAt>0?"dog.after":g.World.town.weather==1?"port.damp":"names");break;
                case "bell":g.Wilds.Record(i,Voice.Bell);break;
                default:return false;
            }
            return true;
        }

        public void Tools(int i,HuntInput cmd)
        {
            var h=S.players[i];
            if(cmd.share)
            {
                if(h.ore>0 && S.oreBank>=HuntState.MaxStock)g.Notify(i,"gear.full");
                else if(h.ore>0){h.ore--;S.oreBank++;g.Notify(i,"stored");}
                else if(S.oreBank>0){h.ore++;S.oreBank--;g.Notify(i,"taken");}
                else g.Notify(i,"empty");
            }
            if(cmd.mark){S.marker=h.pos;S.markOwner=i;}
            if(cmd.heal && h.hp<100 && h.supplies>0)
            {h.supplies--;h.hp=Min(100,h.hp+42);h.Act(Chore.Bowl);g.Sound("drop");}
            if(cmd.cable && h.rope.hooked){g.Wilds.Hook(i,cmd.yaw);return;}
            if(h.cooldown>0)return;
            if(cmd.echo && g.Wilds.Capture(i,bell))return;
            if(h.pos.y>100)
            {
                if(cmd.echo && h.recorded && h.voice==Voice.Well)g.Wilds.Play(i);
                else if(cmd.echo)g.Notify(i,"lock.hint");
                return;
            }
            if(cmd.cable && !g.Combat.Cable(i,cmd.yaw) && !g.Tides.PullBoat(i) &&
               !g.Wilds.Hook(i,cmd.yaw))g.Notify(i,"aimcable");
            if(cmd.echo)
            {
                if(h.recorded)
                {
                    if(!g.Wilds.Play(i) && !names.Answer(i) &&
                        !(h.voice==Voice.Bell && g.Tides.SoundBell(i,h.pos)))g.Notify(i,"heard");
                }
                else g.Notify(i,"needbell");
                return;
            }
            if(cmd.tide)
            {
                float depth=g.Tides.Level(h.pos.Flat())-g.World.field.Ground(h.pos.Flat());
                if(h.tide)
                {
                    h.tide=false;h.slide=.32f;h.waveMask=0;h.yaw=cmd.yaw;g.Notify(i,"glide");
                    h.runePoint=h.pos;h.effect=2;h.runeId++;h.cooldown=.5f;
                }
                else if(depth>.05f && depth<1.25f && h.pos.y<1)
                {h.tide=true;g.Notify(i,"filled");g.Sound("splash");}
                else g.Notify(i,"shallow");
            }
        }

        internal void PackChest()
        {
            if(box.gameObject.activeSelf!=(S.loot==0))box.gameObject.SetActive(S.loot==0);
        }

        public void Render(float dt)
        {
            var me=S.players[g.Local];
            names.Render();
            var key=Nearby(me);
            if(key!=null)g.Prompt=g.T(key=="ferry" && S.stage==0?"port.greeting":"use."+key);
            float t=S.time;
            PackChest();
            Stamp();
            Residents(dt);
            Seal(dt);
            Birds(dt);
            for(int i=0;i<2;i++)
            {
                var h=S.players[i];
                var wave=waves[i];
                if(emitted[i]!=h.runeId)
                {
                    emitted[i]=h.runeId;
                    g.Wilds.Sound(h);
                }
                wave.gameObject.SetActive(h.active && h.cooldown>0 && (h.effect==1 || h.effect==2));
                wave.position=h.runePoint+Vector3.up*.16f;
                wave.localScale=Vector3.one*Max(.02f,(.67f-h.cooldown)*5);
                if(!h.active || h.boat || h.speed<.2f || !h.swimming)continue;
                if((step[i]-=dt)>0)continue;
                step[i]=.6f;
                Shader.SetGlobalVector("_Disturbance",new Vector4(h.pos.x,h.pos.z,t,1));
                if(i==g.Local)g.Sound("splash",1.23f,.23f);
            }
        }
        public void Draw()
        {
            if(S.players[g.Local].pos.y>100 || g.Tides.Building)return;
            names.Draw();
            if(S.stage==0 || S.stage==10)g.Label(berth+Vector3.up*2,g.T("ferrier"),new Color(1,.87f,.56f));
            if(S.stage==2 || S.stage>=3 && Log.Pending)
                g.Label(post+Vector3.up*1.85f,g.T(S.stage==2?"slip":"port.dupe"),new Color(1,.87f,.56f));
            if(S.stage==3 || S.stage==8)g.Label(new Vector3(0,4,4),g.T("door"),UnityEngine.Color.white);
            if(S.stage==7)g.Label(new Vector3(8,1,24),g.T("mouth"),UnityEngine.Color.cyan);
            if(Vector3.Distance(S.players[g.Local].pos,child.root.position)<4.2f)
                g.Label(child.root.position+Vector3.up*1.86f,g.T("child"),UnityEngine.Color.white);
        }
    }
}
