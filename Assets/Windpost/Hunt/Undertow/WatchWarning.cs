using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        static Vector3 TraceFoam(HuntGame g,Vector3 position)
        {
            var at=position.Flat();
            return at.Up(Max(g.World.field.Height(at),g.Tides.Level(at))+.054f);
        }

        // Project each edge onto the ridge. Flat discs disappear into this sloping shore.
        static void WatchWarning(int k,QuayEnemy e,HuntGame g,TideGlint fx,WatchPose pose)
        {
            var spec=Foes[k];
            float weight=e.wind>0?1-e.wind/spec.prepare:1;
            float opacity=e.wind>0 || e.rush>0?1:InverseLerp(WatchPose.Rest(k)-.22f,WatchPose.Rest(k),e.recovery);
            float width=.032f+.022f*weight;
            var tone=Color.Lerp(new Color(.96f,.42f,.058f),new Color(1,.135f,.093f),weight);
            var facing=Direction(e.yaw);
            if(spec.kind==Fauna.Veil)
            {
                float radius=ThunderRadius(e);
                var center=TraceFoam(g,e.web);
                var last=center;
                for(int i=0;i<=28;i++)
                {
                    var dir=Direction(360*i/28f+g.State.time*32);
                    var point=TraceFoam(g,center+dir*radius);
                    if(i>0)fx.Line(last,point,width,tone,opacity);
                    if(i%4==0 && i<28)
                        fx.Line(point,TraceFoam(g,center+dir*(radius-.202f)),.039f,Tints[5],opacity);
                    last=point;
                }
                var sting=WatchPose.Place(e,pose.right);
                fx.Glow(sting,.32f,Tints[Staff],(.38f+.42f*weight)*g.Feedback);
                if(e.wind>0)
                {
                    fx.Ring(center,g.State.time*144,265,.247f,.049f,tone,.87f,14);
                    fx.Line(center,center+Vector3.up*(.25f+.45f*weight),.015f,tone,.79f);
                }
                else if(e.rush>0 && pose.swing>.24f)
                {
                    var previous=sting;
                    for(int i=1;i<=9;i++)
                    {
                        var next=Vector3.Lerp(sting,center,i/9f);
                        if(i<9)next+=Direction(68*i+g.State.time*1104)*.15f+Vector3.up*Sin(i*72)*.144f;
                        fx.Line(previous,next,.095f,Tints[Staff],.71f);
                        fx.Line(previous,next,.035f,Tints[5],1);
                        previous=next;
                    }
                    fx.Glow(center,.52f,Tints[Staff],.85f*g.Feedback);
                }
                return;
            }
            var across=Quaternion.Euler(0,90,0)*facing;
            bool pair=spec.kind==Fauna.Claw;
            var hinge=pair?e.pos+facing*Max(.32f,.53f+Pounce*(1-pose.swing)):e.pos+facing*1.19f+across*.19f;
            float length=pair?.39f:.525f;
            var prev=TraceFoam(g,hinge+facing*length);
            for(int j=1;j<=20;j++)
            {
                float a=2*PI*j/20;
                var to=TraceFoam(g,hinge+across*(Sin(a)*(pair?.56f:.47f))+facing*(Cos(a)*length));
                fx.Line(prev,to,width,tone,opacity);
                prev=to;
            }
            var right=WatchPose.Place(e,pose.right);
            if(e.wind>0)
            {
                fx.Glow(right,.18f+.12f*weight,tone,.79f*g.Feedback);
                if(pair)fx.Glow(WatchPose.Place(e,pose.left),.23f,tone,.76f*g.Feedback);
                return;
            }
            if(e.rush<=0)return;
            var first=WatchPose.Read(k,e,Max(.01f,WatchPose.Phase(k,e)-.088f));
            fx.Line(WatchPose.Place(e,first.right),right,.058f,Tints[5],.83f*g.Feedback);
            if(pair)fx.Line(WatchPose.Place(e,first.left),WatchPose.Place(e,pose.left),.056f,Tints[5],.9f*g.Feedback);
            else fx.Line(WatchPose.Place(e,pose.blade),right,.037f,tone,.72f);
        }
    }
}
