using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    sealed partial class HuntMotion
    {
        static readonly int HunterA=Shader.PropertyToID("_QuayHunterA");
        static readonly int HunterB=Shader.PropertyToID("_QuayHunterB");
        readonly Pose pose;
        readonly HuntBoot left,right;
        readonly Transform hips;
        readonly Transform[] tuck;
        readonly float[] cushion={.305f,.169f,.163f,.106f,.106f,.11f,.11f,.09f,.09f};
        readonly Vector3 brow=new Vector3(0,.244f,.006f);
        Vector3 previous;
        float gait,blend,landing,idle,turn,lastYaw,previousSpeed,braking,mantle;
        bool planted,grounded;

        public HuntMotion(Pose body)
        {
            pose=body;
            hips=body.Joint("Body");
            tuck=new[]{body.Joint("Head"),body.Joint("Spine"),hips,body.Joint("KneeR"),body.Joint("KneeL"),
                body.Joint("FootR"),body.Joint("FootL"),body.Joint("ArmR"),body.Joint("ArmL")};
            left=new HuntBoot(body,"L",1);
            right=new HuntBoot(body,"R",-1);
            EquipHands();
            PrepareBedding();
        }

        public static void Grass(int index,Hunter h,bool running)
        {
            Vector3 p=h.pos;
            Shader.SetGlobalVector(index==0?HunterA:HunterB,
                running && h.active && !h.boat && p.y<100?new Vector4(p.x,p.y,p.z,.35f+.65f*Clamp01(h.speed)):Vector4.zero);
        }

        public static void ClearGrass()
        {
            Shader.SetGlobalVector(HunterA,Vector4.zero);
            Shader.SetGlobalVector(HunterB,Vector4.zero);
        }

        public void Prepare(HuntGame game,int i,float time,float dt)
        {
            var h=game.State.players[i];
            var d=game.State.fight.duel[i];
            PrepareHands(h,d);
            TravelPouches(h.AtRest || h.boat);
            if(h.rest!=Resting.Asleep && RestLook>=0)CloseEyes(-1);
            var root=pose.root;
            Vector3 p=root.position;
            // Long cloaks and the petal mantle share the satchel joint. Gather
            // the hem into the belt on the return flight, before the first riser.
            float gather=0;
            bool longCoat=StarfallWardrobe.Look(h.appearance).Role==0 ||
                h.appearance is StarfallWardrobe.MoonRose or StarfallWardrobe.Evelyn;
            if(longCoat && Winding.Track(p,out var stair,.812f))
                gather=InverseLerp(.316f,-.642f,Vector2.Dot(root.forward.Flat(),stair.Tangent));
            if(gather>0 || mantle>0)
            {
                mantle=MoveTowards(mantle,gather,dt*(gather>mantle?11:5));
                bag.localScale=new Vector3(1,1-.255f*mantle,1);
            }
            var delta=p-previous;
            previous=p;
            float yaw=DeltaAngle(lastYaw,h.yaw);
            lastYaw=h.yaw;
            float travel=delta.Flat().magnitude;
            bool warp=delta.sqrMagnitude>1.67f;
            if(warp){gait=blend=previousSpeed=landing=0;grounded=false;TravelReset();}
            bool justLanded=h.ground && !grounded && !warp && delta.y<-.025f;
            grounded=h.ground;
            landing=justLanded?1:MoveTowards(landing,0,dt*4.8f);
            braking=previousSpeed>3 && h.speed<.8f?1:MoveTowards(braking,0,dt*5.5f);
            previousSpeed=h.speed;
            turn=Lerp(turn,Clamp(yaw,-21,21),1-Exp(-16*dt));
            if(h.hp<=0)
            {
                TravelReset();
                float fade=SmoothStep(0,1,h.revive*2.95f);
                root.rotation=Quaternion.Euler(0,h.yaw,0)*Quaternion.Euler(12*fade,0,83*fade);
                root.position=p+Vector3.up*.173f*fade;
                pose.Turn("LegL",-24*fade);pose.Turn("KneeL",49*fade);
                pose.Turn("LegR",-16*fade);pose.Turn("KneeR",28*fade);
                pose.Turn("Head",17*fade,14*fade);
                var eye=pose.Joint("Blink");
                eye.localScale=new Vector3(1,Lerp(1,.05f,fade),1);
                return;
            }
            if(h.boat){TravelReset();Row(time);return;}
            if(h.AtRest)
            {
                TravelReset();
                if(h.rest is Resting.Scope or Resting.Pealing){KeepWatch(h,game.State,time);return;}
                Settle(h,time);
                if(chore && h.gesture==Chore.Bowl)Gesture(h,time);
                return;
            }
            if(h.scrambling){TravelReset();Scramble(time);return;}
            if(h.swimming){TravelReset();Swim(time,h.speed);return;}
            if(d.cut==Cut.Roll){TravelReset();Roll(h,d);return;}
            if(!h.ground)
            {
                TravelReset();
                float flight=InverseLerp(5,-4,h.vertical);
                pose.Turn("LegL",-52+30*flight);
                pose.Turn("KneeL",68-26*flight);
                pose.Turn("LegR",-17+36*flight);
                pose.Turn("KneeR",57-24*flight);
                pose.Turn("Spine",14-11*flight);
                pose.Turn("CoatL",-41+18*flight);
                pose.Turn("Bag",-11+18*flight);
                return;
            }
            bool busy=h.speed>.1f || d.cut!=Cut.Idle || h.hands>0 || Abs(yaw)>.5f || warp || h.slide>0;
            idle=busy?0:idle+dt;
            if(!busy)Rest(game,h,time);
            if((p-game.Eye.transform.position).sqrMagnitude>324)
            {
                TravelReset();
                return;
            }
            float run=InverseLerp(1.7f,5.3f,h.speed);
            float stride=Lerp(1.01f,1.79f,run);
            if(h.speed>5.3f)stride+=.26f;
            float contact=Lerp(.52f,.31f,run);
            bool stairs=HuntBoot.OnFlight(p) || p.y<64 && PlotAnchor.OnFlight(p);
            if(stairs){stride=1.22f;contact=.34f;}
            bool spiral=stairs && Winding.Track(p,out _);
            if(spiral){stride=.738f;contact=.383f;}
            bool moving=!warp && h.speed>.08f && (travel>.0001f || dt==0);
            if(moving)gait=Repeat(gait+Min(.43f,travel/stride),1);
            blend=MoveTowards(blend,moving?1:0,dt*10);
            var dir=moving?delta.Flat().normalized.Up(0):root.forward;
            float bend=Sin(landing*PI)*.113f+braking*.038f;
            float weight=d.cut==Cut.Guard || d.cut==Cut.Draw?1:Swing(d.cut)?Timing(d.cut,h.weapon).Weight(d.age):0;
            if(d.cut==Cut.Step)weight=Timing(Cut.Step,h.weapon).Weight(d.age);
            float motion=blend*(1-weight);
            float skip=Sin(gait*PI*2);
            float lift=Abs(skip)*motion*(.035f+.028f*run);
            hips.localPosition=new Vector3(-.017f*skip*motion,.569f-bend+lift,.014f*braking);
            hips.localRotation=Quaternion.Euler(0,8*skip*motion,turn*-.26f);
            if(d.cut==Cut.Idle)
            {
                if(moving || braking>0)
                {
                    pose.Turn("Spine",3+11*run-11*braking+landing*12,-14*skip*motion,turn*.13f);
                    pose.Turn("Head",-run*6,turn*.82f);
                }
                pose.Turn("Scarf",Sin(time*4)*6+motion*16,-turn*.31f+10*Sin(time*2.3f)+skip*motion*6,Sin(time*7)*5);
                if(spiral)pose.Turn("Scarf",19+Sin(time*4)*2+motion*4,-turn*.14f+5*Sin(time*2.3f),Sin(time*7)*2);
                pose.Turn("Bag",Cos(gait*2*PI)*motion*7+4*landing,-skip*motion*4,3*motion);
                if(mantle>0)bag.localRotation*=Quaternion.Euler(-8.5f*mantle,0,0);
            }
            float brace=weight*(d.cut==Cut.Back?-1:1);
            bool slide=h.slide>0 || d.cut==Cut.Step;
            left.Target(p,dir,gait,contact,stride,motion,run,brace,slide,justLanded,stairs);
            right.Target(p,dir,Repeat(gait+.5f,1),contact,stride,motion,run,brace,slide,false,stairs);
            float ceiling=Min(left.MaxHip(),right.MaxHip());
            float crouch=Min(0,ceiling-hips.position.y);
            if(crouch<0)hips.position+=Vector3.up*Max(stairs?-.254f:-.164f,crouch);
            if(d.cut==Cut.Idle)Gesture(h,time);
            planted=true;
        }

        public void Plant(HuntGame game,int i,TideGlint fx)
        {
            if(game.State.players[i].active)PlayHands(game,i,fx);
            if(!planted)return;
            left.Plant(game,i,fx);
            right.Plant(game,i,fx);
        }

        public int Steps=>left.steps+right.steps;
        public float Gap=>Max(left.gap,right.gap);
        internal int GroundContacts=>(left.OnSupport?1:0)+(right.OnSupport?1:0);
        public float Slip=>Max(left.slip,right.slip);
        public int WetPrints=>left.prints+right.prints;
        public float CounterSwing=>blend*Sin((gait+.048f)*2*PI);

        void TravelReset()
        {
            left.Release();right.Release();
            planted=false;
            idle=0;
        }

        void Roll(Hunter h,Duel d)
        {
            float t=Clamp01(d.age/.474f);
            float tuck=Sin(t*PI);
            float spin=SmoothStep(0,1,t)*360;
            var root=pose.root;
            var roll=Quaternion.Euler(0,h.yaw,0)*Quaternion.Euler(spin,0,tuck*-13);
            float pivot=.706f;
            root.localPosition=Vector3.up*(pivot+.11f*tuck)-roll*Vector3.up*pivot;
            root.rotation=roll;
            hips.localPosition=new Vector3(0,.58f-.097f*tuck,0);
            pose.Turn("Spine",63*tuck,7*tuck);
            pose.Turn("Head",29*tuck);
            pose.Turn("ArmR",-98*tuck,3,-16*tuck);
            pose.Turn("ArmL",-108*tuck,-8,11*tuck);
            pose.Turn("ElbowR",-73*tuck);
            pose.Turn("ElbowL",-89*tuck);
            pose.Turn("LegR",-94*tuck);
            pose.Turn("LegL",-119*tuck);
            pose.Turn("CoatR",-76*tuck);
            pose.Turn("CoatL",-89*tuck);
            pose.Turn("KneeR",121*tuck);
            pose.Turn("KneeL",116*tuck);
            pose.Turn("Scarf",-19*tuck);
            // Keep the coat, head and shoulders just above the support plane.
            float gap=float.PositiveInfinity;
            for(int j=0;j<this.tuck.Length;j++)
            {
                var joint=this.tuck[j];
                var point=j==0?joint.TransformPoint(brow):joint.position;
                gap=Min(gap,point.y-cushion[j]);
            }
            float rise=Clamp(root.parent.position.y-gap,-.25f,.24f);
            root.localPosition+=Vector3.up*(rise*SmoothStep(0,1,tuck*2.5f));
        }

        void Row(float time)
        {
            hips.localPosition=Vector3.up*.559f;
            hips.localRotation=Quaternion.identity;
            pose.Turn("LegL",-78);
            pose.Turn("LegR",-78);
            pose.Turn("KneeL",68);
            pose.Turn("KneeR",68);
            pose.Turn("FootL",10);
            pose.Turn("FootR",10);
            pose.Turn("CoatL",-69);
            pose.Turn("CoatR",-69);
            skirtL.localScale=skirtR.localScale=new Vector3(1,.8f,.9f);
            float lean=6+1.75f*Sin(time*2);
            pose.Turn("Spine",lean);
            pose.Turn("Head",-lean*.58f,11*Sin(time*.62f));
            pose.Turn("ArmR",-23,12,-8);
            pose.Turn("ArmL",-23,-12,8);
            pose.Turn("ElbowR",-53);
            pose.Turn("ElbowL",-53);
        }

        void Scramble(float time)
        {
            float reach=Sin(time*11);
            pose.Turn("Head",-17,reach*5);
            pose.Turn("Spine",25,9*reach);
            pose.Turn("ArmL",-91-31*reach,-9,16);
            pose.Turn("ArmR",-91+31*reach,9,-16);
            pose.Turn("ElbowL",-39+15*reach);
            pose.Turn("ElbowR",-39-15*reach);
            pose.Turn("LegR",-58-41*reach);pose.Turn("LegL",-58+41*reach);
            pose.Turn("KneeR",74+39*reach);pose.Turn("KneeL",74-39*reach);
            pose.Turn("CoatR",-42-31*reach);pose.Turn("CoatL",-42+31*reach);
        }

        void Swim(float time,float speed)
        {
            float reach=Clamp01(speed/2.4f),s=Sin(6*time),c=Cos(6*time);
            pose.Turn("Head",-36,7*s);
            pose.Turn("Spine",6+reach*13,s*12,c*9);
            pose.Turn("ArmL",-91+s*46*reach,0,62+c*32);
            pose.Turn("ArmR",-91-s*46*reach,0,-62+c*32);
            pose.Turn("ElbowL",-25-21*c);
            pose.Turn("ElbowR",-25+21*c);
            pose.Turn("LegR",8+13*s);pose.Turn("LegL",8-13*s);
            pose.Turn("KneeR",24-12*c);pose.Turn("KneeL",24+12*c);
        }

        void Rest(HuntGame game,Hunter h,float time)
        {
            float look=SmoothStep(0,1,(idle-2.1f)*1.37f);
            float follow=Sin(time*.974f)*22*look;
            pose.Turn("Head",2*Sin(time*2.7f)+look*4,follow,Sin(time*1.47f)*2);
            pose.Turn("Spine",1.7f+Sin(time*2.7f)*.9f,follow*.23f);
            if(look<=0)return;
            if(h.pos.y>100 && (h.pos-new Vector3(8,420,4.42f)).sqrMagnitude<5)
            {
                pose.Turn("ArmL",-58*look,4,11);
                pose.Turn("ArmR",-58*look,-3,-11);
                pose.Turn("ElbowL",(-41+4*Sin(time*3))*look);
                pose.Turn("ElbowR",(-42+4*Cos(time*3))*look);
            }
            else if(h.pos.y<100 && h.stowed && game.World.town.weather==1)
            {
                pose.Turn("ArmL",-153*look,-25,21);
                pose.Turn("ElbowL",-45,16,5);
            }
            else if(h.stowed || h.pos.y>100)
            {
                float adjust=Pow(Max(0,Sin(time*.71f)),6)*look;
                pose.Turn("ArmR",-34*adjust,16*adjust,-5);
                pose.Turn("ElbowR",-117*adjust,24*adjust);
            }
        }
    }
}
