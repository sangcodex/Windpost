using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        sealed partial class Beast
        {
            Vector3 shellBind,shellAt;
            Quaternion shellTurn;
            bool covered,visible;
            float fall,previousRush;
            int struck;
            internal Transform Marker(string name)=>rig.Joint(name);

            void ShowVisitor(QuayEnemy e,HuntGame g,TideGlint fx,float dt)
            {
                var w=g.State.fight.watch;
                var spec=Foes[id];
                float distance=(g.Eye.transform.position-e.pos).sqrMagnitude;
                bool active=w.Visible(id) && g.Running && g.State.stage>=7 && distance<625;
                if(root.gameObject.activeSelf!=active)
                {
                    root.gameObject.SetActive(active);
                    shadow.plane.gameObject.SetActive(active);
                }
                if(!active)
                {
                    if(visible && e.hp<=0 && distance<196 && w.pause>0)
                        fx.Burst(WatchPose.Core(id,e),Tints[5],13,.79f,Impact.Break);
                    visible=false;
                    previousWind=previousRush=0;
                    return;
                }
                if(!visible)
                {
                    if(w.Playing && distance<169)fx.Burst(e.pos+Vector3.up*.18f,Tints[0],9,.68f,Impact.Water);
                    fall=0;
                    covered=false;
                    struck=e.hits;
                    visible=true;
                }
                if(distance<225)
                {
                    if(previousWind<=0 && e.wind>0)
                        g.Sound(spec.kind==Fauna.Warden?"guard":spec.kind==Fauna.Claw?"swords":"chime",.74f,.55f);
                    if(previousRush<=0 && e.rush>0)
                        g.Sound(spec.kind==Fauna.Veil?"zap":spec.kind==Fauna.Claw?"guard":"forge",.81f,.52f);
                }
                previousWind=e.wind;
                previousRush=e.rush;
                var pose=WatchPose.Read(id,e);
                root.SetPositionAndRotation(e.pos,Quaternion.Euler(0,e.yaw,0));
                rig.Detail(12);
                shadow.Follow(e.pos,g.World.field,e.yaw);
                body.SetLocalPositionAndRotation(pose.hip,pose.body);
                stride=MoveTowards(stride,lastGait!=e.gait?1:0,dt*11);
                lastGait=e.gait;
                float step=Sin(e.gait)*stride*(1-pose.stun)*(1-pose.brace);
                switch(spec.kind)
                {
                    case Fauna.Warden:
                        rig.Joint("ArmL").localRotation=pose.armL;
                        rig.Joint("ArmR").localRotation=pose.armR;
                        rig.Joint("ForeL").localRotation=pose.foreL;
                        rig.Joint("ForeR").localRotation=pose.foreR;
                        rig.Turn("Head",pose.breath*3-8*pose.stun,
                            Lerp(-9+4*pose.breath,Lerp(-15,15,pose.swing),pose.brace),-pose.stun*16);
                        float l=18*step+Lerp(-10,11,pose.swing)*pose.brace-16*pose.stun;
                        float r=-18*step+Lerp(10,-13,pose.swing)*pose.brace+15*pose.stun;
                        PlaceBoot(g,"LegL","ShinL",-1,l,Max(0,step));
                        PlaceBoot(g,"LegR","ShinR",1,r,Max(0,-step));
                        break;
                    case Fauna.Claw:
                        rig.Joint("ClawL").localRotation=pose.armL;
                        rig.Joint("ClawR").localRotation=pose.armR;
                        rig.Turn("PincerL",Lerp(-7+pose.breath*6,Lerp(-53,7,pose.swing),pose.brace));
                        rig.Turn("PincerR",Lerp(-7-pose.breath*6,Lerp(-48,7,pose.swing),pose.brace));
                        float wet=Clamp01((e.pos.y-g.World.field.Height(e.pos.Flat()))*12);
                        rig.Turn("LegL",8*wet,step*16,-step*8);
                        rig.Turn("LegR",7*wet,-step*16,step*8);
                        float paddle=Lerp(6*pose.breath+5*step,32*Cos(e.track*2.15f),wet);
                        rig.Turn("FinL",paddle,wet*11);rig.Turn("FinR",-paddle,-wet*9);
                        rig.Turn("Tail",22*pose.wind+pose.breath*6-wet*21);
                        break;
                    case Fauna.Veil:
                        float wide=Lerp(1.077f,.847f,pose.bell);
                        rig.Joint("Bell").localScale=new Vector3(wide,Lerp(.763f,1.126f,pose.bell),wide);
                        rig.Joint("TendrilF").localRotation=pose.armR;
                        rig.Turn("TendrilB",Lerp(32,-13,pose.bell));
                        float bend=Lerp(-32,12,pose.bell);
                        rig.Turn("TendrilL",0,0,bend);rig.Turn("TendrilR",0,0,-bend);
                        break;
                }
                if(armor)Plate(e,g,fx,dt,pose);
                if(distance>225)return;
                var core=WatchPose.Place(e,pose.core);
                if(e.hits!=struck && e.pain>0 && g.Feedback>0)
                {
                    struck=e.hits;
                    if(spec.kind==Fauna.Claw && e.armor>0)
                        fx.Burst(WatchPose.Place(e,pose.guard),new Color(.58f,.76f,.79f),
                            RoundToInt(7*g.Feedback),.73f,Impact.Shell);
                    if(spec.kind==Fauna.Veil)
                    {
                        g.Sound("zap",1.27f,.18f);
                        fx.Burst(core,Tints[Staff],RoundToInt(4*g.Feedback),.9f,Impact.Magic);
                    }
                }
                if(e.pain>0 && spec.kind==Fauna.Veil)
                {
                    for(int j=0;j<7;j++)
                    {
                        var flare=core+Direction(j*360/7f+e.track*32)*.31f;
                        fx.Line(core,flare+Vector3.up*.21f,.023f,Tints[Staff],Clamp01(e.pain*3.3f)*g.Feedback);
                    }
                }
                if(e.armor<=0)
                    fx.Glow(core,.216f+.09f*pose.wind,Tints[5],(.52f+.13f*pose.breath)*g.Feedback);
                if(e.hear>0)
                {
                    float pulse=Repeat(e.hear*1.6f,1);
                    var origin=TraceFoam(g,e.lure);
                    fx.Ring(origin,0,360,.13f+.48f*(1-pulse),.047f,Tints[0],.88f*pulse,15);
                    fx.Glow(origin+Vector3.up*.17f,.18f,Tints[0],g.Feedback*.73f);
                }
                if(e.stun>0)fx.Ring(core+Vector3.up*.48f,g.State.time*142,261,.224f,.033f,Tints[5],pose.stun,12);
                if(e.wind>0 || e.rush>0 || e.recovery>WatchPose.Rest(id)-.22f && w.Playing)
                    WatchWarning(id,e,g,fx,pose);
            }

            void PlaceBoot(HuntGame g,string thigh,string shin,int side,float strideAngle,float lift)
            {
                var terrain=g.World.field;
                Vector3 center=root.TransformPoint(side*.192f,0,.047f-.28f*Sin(strideAngle*Deg2Rad));
                var toe=terrain.Height((center+root.forward*.13f).Flat());
                var heel=terrain.Height((center-root.forward*.13f).Flat());
                float floor=Clamp((toe+heel)*.5f-center.y,-.071f,.067f);
                float pitch=Clamp(Atan2(heel-toe,.26f)*Rad2Deg,-17,17);
                var upper=rig.Joint(thigh);
                upper.localPosition=new Vector3(side*.143f,.69f+floor+lift*.027f,-.012f);
                upper.localRotation=Quaternion.Euler(strideAngle,0,0);
                rig.Turn(shin,-strideAngle+lift*11+pitch);
            }

            void Plate(QuayEnemy e,HuntGame g,TideGlint fx,float dt,WatchPose pose)
            {
                bool shield=Foes[id].kind==Fauna.Warden;
                if(e.armor>0)
                {
                    covered=true;
                    if(!armor.gameObject.activeSelf)armor.gameObject.SetActive(true);
                    armor.localScale=Vector3.one;
                    armor.SetLocalPositionAndRotation(shellBind,shield?Quaternion.Euler(11*(1-pose.brace),0,0):Quaternion.identity);
                    return;
                }
                if(covered)
                {
                    covered=false;
                    fall=.55f;
                    shellAt=armor.position;
                    shellTurn=armor.rotation;
                    fx.Burst(shellAt,Tints[5],12,.74f,Impact.Break);
                }
                fall=Max(0,fall-dt);
                if(fall<=0)
                {
                    if(armor.gameObject.activeSelf)armor.gameObject.SetActive(false);
                    return;
                }
                float u=1-fall/.55f;
                Vector3 at=shellAt+(root.right*(shield?-.67f:.49f)+root.forward*.19f)*u;
                float floor=g.World.field.Height(at.Flat())+.17f;
                at.y=Lerp(shellAt.y,floor,u*u)+Sin(u*PI)*.29f;
                armor.SetPositionAndRotation(at,shellTurn*Quaternion.Euler(128*u,0,146*u));
                armor.localScale=Vector3.one*SmoothStep(1,0,InverseLerp(.61f,1,u));
            }
        }
    }
}
