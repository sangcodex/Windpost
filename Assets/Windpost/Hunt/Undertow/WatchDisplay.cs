using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.NightWatch;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        Transform chimes,bronze;
        Light lampLight,visitorLight;
        int previousChime=-1;
        float ring,ridgeWeight;

        // Optional camera composition. Blend back to the player's unchanged pitch
        // on withdrawal and leave deliberate low and high viewpoints alone.
        internal float RidgePitch(float angle)
        {
            float assist=InverseLerp(-4,16,angle)*InverseLerp(62,35,angle);
            return Lerp(angle,Max(angle,54),ridgeWeight*assist);
        }
        internal Transform VisitorJoint(int k,string joint)=>beasts[k].Marker(joint);

        void ShowWatch(float dt)
        {
            var local=Players[game.Local];
            float near=0;
            if(Watch.open && Able(local))
            {
                if(!Watch.Awake)near=.61f*InverseLerp(10,2,(local.pos.Flat()-Lamp).sqrMagnitude);
                else if(Watch.Playing && Watch.Joined(game.Local) && !Missile(local.weapon))
                {
                    int id=Watch.Singer;
                    float assist=id==8?1:id==7?.44f:0;
                    near=assist*InverseLerp(9,2.4f,(local.pos-Fight.enemies[id].pos).Flat().sqrMagnitude);
                }
            }
            ridgeWeight=Lerp(ridgeWeight,near,1-Exp(-dt*6.7f));
            if(!game.Running || !Watch.open || game.State.stage<7)
            {
                if(chimes && chimes.gameObject.activeSelf)chimes.gameObject.SetActive(false);
                if(visitorLight)visitorLight.enabled=false;
                previousChime=-1;
                return;
            }
            if(!chimes)
            {
                chimes=ReturnLamp.Raise(scene,out bronze);
                lampLight=KeepKit.Lamp(chimes,Vector3.up*1.29f,new Color(1,.67f,.32f),2.84f,4.84f);
                visitorLight=KeepKit.Lamp(scene,default,Tints[0],1.78f,3.68f);
            }
            if(!chimes.gameObject.activeSelf)chimes.gameObject.SetActive(true);
            chimes.position=Plinth;
            var w=Watch;
            var h=Players[game.Local];
            var stamp=w.stamps[game.Local];
            WatchLighting(w);
            int mark=w.Awake?4+w.verse:w.pause>0?1:0;
            if(previousChime!=mark)
            {
                if(previousChime!=-1 && (h.pos-Plinth).sqrMagnitude<169)
                {
                    game.Sound("bell",.86f+.09f*w.verse,.48f);
                    ring=game.State.time+.95f;
                }
                previousChime=mark;
            }
            float strength=Clamp01(ring-game.State.time);
            float angle=5*Sin(game.State.time*1.83f)+37*strength*Sin(strength*13);
            bronze.localRotation=Quaternion.Euler(angle,0,0);
            var lamp=bronze.position-bronze.up*.227f;
            var color=stamp.credit>0?Tints[5]:w.Awake?Tints[0]:new Color(1,.58f,.23f);
            fx.Glow(lamp,.41f+strength*.16f,color,(.53f+.12f*Cos(game.State.time*2))*game.Feedback);
            if(strength>0)fx.Ring(lamp,angle,360,.86f-.67f*strength,.042f,color,.54f*strength,16);
            if(game.Prompt.Length!=0 || !Able(h))return;
            if(!ByLamp(h))
            {
                if(w.Awake && w.Joined(game.Local) && w.leave>0)game.Prompt=game.T("watch.leaving");
                return;
            }
            if(w.Awake)
            {
                if(!w.Joined(game.Local))game.Prompt=game.T("watch.join");
                else if(w.pause>0)game.Prompt=game.T("watch.next",w.verse+1,game.T(Foes[w.Singer].name));
                else if(!h.recorded && Fight.enemies[w.Singer].wind<=0 && Fight.enemies[w.Singer].rush<=0)
                    game.Prompt=game.T("watch.tune");
                return;
            }
            if(stamp.credit>0 && h.ore>HuntState.MaxStock-2)game.Prompt=game.T("watch.full");
            else if(stamp.credit>0)game.Prompt=game.T(stamp.Signed(h.weapon)?
                stamp.tools==(1<<Length.Length)-1?"watch.retake":"watch.swap":"watch.claim",Weapon(game.Local));
            else if(w.pause>0)game.Prompt=game.T("watch.sleep",CeilToInt(w.pause));
            else game.Prompt=game.T(game.Local==0?"watch.open":"watch.host");
        }

        void WatchLighting(NightWatch w)
        {
            // One overhead glow and at most one moving source, both unshadowed.
            float clock=Repeat(PortLedger.Clock(game.State.time),24);
            float dark=SmoothStep(0,1,(Abs(clock-12)-5.37f)*1.38f);
            if(game.World.town.weather==1)dark=Max(.68f,dark);
            var eye=game.Eye.transform.position;
            lampLight.enabled=dark>.02f && (Plinth-eye).sqrMagnitude<237;
            if(lampLight.enabled)lampLight.intensity=dark*(3.13f+.09f*Sin(game.State.time*4.72f));
            int k=w.Playing?w.Singer:9;
            var e=Fight.enemies[k];
            visitorLight.enabled=w.Visible(k) && dark>.02f && (e.pos-eye).sqrMagnitude<195;
            if(!visitorLight.enabled)return;
            var position=WatchPose.Core(k,e);
            visitorLight.transform.position=position+Vector3.up*.29f+Direction(e.yaw)*.44f;
            visitorLight.color=k==9?new Color(.47f,.76f,1):k==7?new Color(1,.55f,.21f):new Color(.32f,.86f,.77f);
            visitorLight.intensity=dark*(e.wind>0?2.81f:1.83f+.11f*Cos(e.track));
        }

        void ShowStamp(int i)
        {
            var h=Players[i];
            var stamp=Watch.stamps[i];
            if(stances[i].Carried || !stamp.Signed(h.weapon) || (h.pos-game.Eye.transform.position).sqrMagnitude>144)return;
            var held=stances[i].Held(h.weapon,false);
            if(!held || !held.gameObject.activeInHierarchy)return;
            var local=held.position+held.up*(h.weapon==Bow?.104f:.18f);
            int count=stamp.weapon==h.weapon?stamp.beats:0;
            for(int b=0;b<3;b++)
            {
                var p=local+held.up*.039f*b;
                var edge=held.right*.028f;
                fx.Line(p-edge,p+edge,.024f,Tints[5],b<count?.98f:.28f);
                if(b<count)fx.Glow(p,.086f,Tints[5],.34f*game.Feedback);
            }
        }

        void StampLabel(Hunter h,Vector3 at)
        {
            var stamp=Watch.stamps[game.Local];
            if(stamp.left<=1.88f || stamp.weapon!=h.weapon || !stamp.Signed(h.weapon))return;
            game.Label(at,game.T(stamp.beats==0?"watch.beat.0":stamp.beats==1?"watch.beat.1":"watch.beat.2"),Tints[5]);
        }

        void WatchLabel(int k,QuayEnemy e,Hunter me)
        {
            var w=Watch;
            if(!w.open || game.State.stage<7 || !Able(me))return;
            if(k==First && (Plinth-me.pos).sqrMagnitude<105 && !ByLamp(me) && (!w.Awake || !w.Joined(game.Local)))
                game.Label(Plinth+Vector3.up*1.52f,game.T(w.stamps[game.Local].credit>0?"watch.ready":"watch.lamp"),Tints[5]);
            if(!w.Visible(k) || (e.pos-me.pos).sqrMagnitude>100)return;
            var spec=Foes[k];
            var point=e.pos+Vector3.up*(spec.kind==Fauna.Warden?2.06f:spec.kind==Fauna.Claw?1.01f:1.73f);
            if(!w.Playing)
            {
                if((e.pos-me.pos).sqrMagnitude<6 && (Plinth-me.pos).sqrMagnitude>3.4f)
                    game.Label(point,game.T(k==7?"watch.seen.7":k==8?"watch.seen.8":"watch.seen.9"),Color.white);
                return;
            }
            string title=game.T(spec.name);
            var tone=Color.white;
            if(e.wind>0 || e.rush>0)
            {
                title=game.T(e.biting?"watch.wet":k==7?"watch.warn.7":k==8?"watch.warn.8":"watch.warn.9");
                tone=new Color(1,.56f,.31f);
            }
            else if(e.hear>0)title=game.T("watch.lure");
            else if(e.stun>0)title=game.T(e.exposed>0 && !Missile(me.weapon)?"fight.arm":"fight.reef");
            else if(e.armor>0)title+="  "+game.T("watch.shell")+CeilToInt(e.armor);
            else title+="  "+game.T("watch.heart");
            game.Label(point,title,tone,e.hp/spec.life);
        }
    }
}
