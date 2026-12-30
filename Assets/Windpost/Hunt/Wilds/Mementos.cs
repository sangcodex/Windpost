using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;
using static Windpost.HuntMoves;

namespace Windpost
{
    internal sealed partial class HuntWilds
    {
        int lastBroken,lastLoot;
        bool aloft;
        float sparks;
        readonly float[] opened=new float[7];

        static void Active(Transform node,bool value)
        {
            if(node && node.gameObject.activeSelf!=value)node.gameObject.SetActive(value);
        }

        public void Apply()
        {
            lastBroken=S.broken;
            lastLoot=S.looted;
            aloft=S.falling>0;
            foreach(var s in sites)
            {
                Active(s.origin,!S.Omitted(s.type));
                Active(s.cover,!S.Gone(s.type));
                opened[(int)s.type]=S.Taken(s.type)?1:0;
                Position(s);
            }
        }

        void Position(Worksite s)
        {
            if(!s.cargo)return;
            var k=s.type;
            if(k==Repair.Driftwood)Active(s.cargo,S.Gone(k) && !S.Taken(k));
            else
            {
                if(k==Repair.Rigging)
                {
                    float drop=Clamp01((.72f-S.falling)/.64f);
                    float bounce=Sin(InverseLerp(.64f,.72f,.72f-S.falling)*PI);
                    float y=2.08f*(1-drop*drop)+.083f*bounce;
                    s.cargo.localPosition=Vector3.up*y;
                    s.cargo.localRotation=Quaternion.Euler(0,7*Sin(drop*PI),4*Sin(drop*PI*2));
                }
                s.lid.localRotation=Quaternion.Euler(-86*SmoothStep(0,1,opened[(int)k]),0,0);
            }
        }

        public void Render(TideGlint fx,float dt)
        {
            var me=g.State.players[g.Local];
            float t=g.State.time;
            sparks-=dt;
            foreach(var s in sites)
            {
                var k=s.type;
                int bit=1<<(int)k;
                Active(s.origin,!S.Omitted(k));
                if(S.Omitted(k))continue;
                bool gone=S.Gone(k);
                Active(s.cover,!gone);
                opened[(int)k]=MoveTowards(opened[(int)k],S.Taken(k)?1:0,dt*2.44f);
                Position(s);
                if((s.At-me.pos).sqrMagnitude>256)continue;
                if((lastBroken&bit)!=(S.broken&bit))
                {
                    fx.Burst(s.At+Vector3.up*(k==Repair.Rigging?3.35f:.79f),s.wood?Tints[5]:new Color(.91f,.84f,.7f),
                        22,1.4f,s.wood?Impact.Splinter:Impact.Sand);
                    g.Sound(gone?k==Repair.Treasury?"chime":k==Repair.Rigging?"bow":"break":"build",.84f);
                }
                if(k==Repair.Rigging && aloft && S.falling<=0)
                {
                    fx.Burst(s.At+Vector3.up*.25f,Tints[5],14,1,Impact.Sand);
                    g.Sound("wood",.66f,.64f);
                }
                if(((lastLoot^S.looted)&bit)!=0)g.Sound("chime",1.2f,.44f);
                if(k==Repair.Chimes)
                {
                    s.detail.localRotation=Quaternion.Euler(0,0,1.1f*Cos(3*t));
                    s.detail.localPosition=V(.032f*Cos(3*t),0,0);
                }
                if(k==Repair.Powder && S.fuse>0)
                {
                    var end=s.origin.TransformPoint(FusePoint(1-S.fuse/1.85f));
                    fx.Glow(end,.26f,Tints[4],1);
                    if(sparks<=0){sparks=.064f;fx.Burst(end,Tints[4],4,.6f);}
                }
                if(gone && !S.Taken(k) && s.cargo && (k!=Repair.Rigging || S.falling<=0))
                {
                    var top=s.Pickup+Vector3.up*(k==Repair.Driftwood?.32f:.83f);
                    float u=Repeat(t*.79f,1);
                    fx.Glow(top+Vector3.up*u*.33f,.116f,Tints[5],Sin(u*PI));
                    fx.Line(top,top+Vector3.up*.24f,.026f,Tints[5],.75f);
                }
            }
            aloft=S.falling>0;
            lastLoot=S.looted;
            lastBroken=S.broken;
            var close=Nearest(me);
            if(close!=null && g.Prompt.Length==0)g.Prompt=g.T(Hint(close.type));
            for(int i=0;i<g.State.players.Length;i++)ShowLine(fx,i);
        }

        public void Draw()
        {
            var h=g.State.players[g.Local];
            if(h.pos.y>6 || h.boat)return;
            float best=66;
            Worksite nearest=null;
            foreach(var s in sites)
            {
                var k=s.type;
                if(S.Omitted(k) || S.Taken(k))continue;
                float d=(s.At-h.pos).sqrMagnitude;
                if(d>=best)continue;
                if(g.Combat.Covered(h.pos+Vector3.up,s.At+Vector3.up*1.26f,s.origin))continue;
                nearest=s;
                best=d;
            }
            if(nearest!=null && best>3)
            {
                var k=nearest.type;
                bool gone=S.Gone(k);
                var point=(gone?nearest.Pickup:nearest.At)+Vector3.up*(gone?1.17f:nearest.lift);
                if(k==Repair.Rigging && S.falling>0)point=nearest.cargo.position+Vector3.up*.99f;
                string label=gone?(k==Repair.Barricade?"wild.broken":"wild.remains"):"wild.site."+(int)k;
                g.Label(point,g.T(label),gone?Tints[5]:Color.white);
            }
            if(h.rope.hooked)g.Label(h.rope.pin+Vector3.up*.44f,g.T("wild.release"),Tints[5]);
        }
    }
}
