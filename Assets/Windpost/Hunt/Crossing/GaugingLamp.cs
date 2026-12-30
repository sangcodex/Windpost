using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        Transform pearlHouse,petal,needle,reedClip;
        Light telltale;
        bool alerted;
        float pollAt,lastChime,nextSounding;
        internal int ShoalSteps {get;private set;}
        internal bool UnderKeel=>ShoalSteps>0;
        internal Transform ClippedWhistle=>reedClip;
        internal Transform DawnShell=>pearlHouse;
        internal Transform Pointer=>needle;
        internal Vector2 TiedTo {get;private set;}

        void HangPipe()
        {
            var c=new Carving();
            var teal=Carving.Color(0x328780,Carving.Brass);
            c.Ring(V(0,.068f,0),.053f,.008f,BrassEdge,true,13);
            for(int i=0;i<2;i++)
            {
                var x=.024f*(2*i-1);
                c.Tube(V(x,.051f,0),V(x,.117f+i*.07f,0),.021f,teal);
                c.Tube(V(x,.105f+i*.07f,0),V(x,.119f+i*.07f,0),.029f,BrassEdge);
                c.Tube(V(x,.057f,0),V(x,.07f,0),.028f,BrassEdge);
            }
            c.Tube(V(0,-.061f,0),V(0,.06f,0),.026f,Tar);
            reedClip=Bake(c,skiff,"Chixi's half of the reed");
            reedClip.localPosition=V(.061f,.554f,-1.572f);
            game.KeepVisible(reedClip);
        }

        void SetShell()
        {
            pearlHouse=Art.Node("Lead line",skiff);
            pearlHouse.localPosition=V(0,.489f,1.712f);
            var rim=new Carving();
            rim.Tube(V(0,-.112f,0),V(0,.043f,0),.046f,Iron);
            rim.Tube(Vector3.zero,V(0,.064f,0),.101f,BrassEdge,16);
            rim.Ring(V(0,.063f,0),.176f,.016f,BrassEdge);
            rim.Tube(V(0,.034f,0),V(0,.061f,0),.163f,Flag,24);
            Bake(rim,pearlHouse,"Shell mount");
            needle=Art.Node("Homeward needle",pearlHouse);
            var head=new Carving();
            head.Beam(V(0,.089f,.144f),V(0,.089f,.225f),.029f,.03f,BrassEdge);
            for(int s=-1;s<=1;s+=2)
                head.Beam(V(.069f*s,.083f,.184f),V(0,.106f,.232f),.023f,.036f,Ember);
            Bake(head,needle,"Pilot's mark");
            var shell=Art.Model("Cays/DawnShell",pearlHouse);
            shell.localPosition=Vector3.up*.071f;
            shell.localScale=Vector3.one*.293f;
            petal=Art.Find(shell,"Lid");
            telltale=Lamp(pearlHouse,Vector3.up*.26f,new Color(.431f,1,.816f),.86f,2.041f);
            game.KeepVisible(pearlHouse);
        }

        internal Vector2 Anchorage(Vector2 from)
        {
            Vector2 at=Roadstead.Approach;
            float best=1000000;
            void Pick(Vector2 point)
            {
                float sq=(from-point).sqrMagnitude;
                if(sq>=best)return;
                at=point;best=sq;
            }
            foreach(var w in State.works)
                if(w.type==Works.Pier || w.Marina)Pick(w.at);
            for(int j=0;j<6;j++)
                Pick(Roadstead.BerthAt(j,from.y>Roadstead.Centre.z+Roadstead.Berth(j)?2.6f:-2.6f).Flat());
            return at;
        }

        int SoundAhead()
        {
            var advance=Vector2.up.Turn(State.heading)*(State.knots<-.08f?-1:1);
            for(int i=1;i<=8;i++)
            {
                var at=Boat+advance*(i*.669f);
                if(!Channel(at,State.heading) || FreeDepth(at,State.heading)<.105f)return i;
            }
            return 0;
        }

        // The pointer gives a bearing. It never moves the boat or pretends
        // to know which gate the crew is going to open.
        internal void BeaconWatch(float dt)
        {
            if(!Docked)return;
            var note=game.State.reply;
            if(note.letter && !reedClip)HangPipe();
            if(!note.lamp)return;
            if(!pearlHouse)SetShell();
            float t=game.State.time;
            var rider=Rider(game.Local);
            bool near=(rider.pos.Flat()-Boat).sqrMagnitude<19*19 && rider.pos.y<12;
            if(t>=pollAt || t<pollAt-1)
            {
                pollAt=t+(near?.116f:.433f);
                TiedTo=Anchorage(Boat);
                var to=TiedTo-Boat;
                needle.localRotation=Quaternion.Euler(0,Atan2(to.x,to.y)*Rad2Deg-State.heading,0);
            }
            if(rider.boat && (t>=nextSounding || t<nextSounding-.5f))
            {
                nextSounding=t+.112f;
                ShoalSteps=SoundAhead();
            }
            if(!rider.boat)ShoalSteps=0;
            bool danger=UnderKeel && !State.belayed;
            if(danger && !alerted && t-lastChime>3.57f)
            {
                game.Sound("chime",1.79f,.407f);
                lastChime=t;
            }
            alerted=danger;
            if(telltale.enabled!=near)telltale.enabled=near;
            if(!near)return;
            var color=danger?new Color(1,.28f,.154f):new Color(.287f,1,.791f);
            telltale.color=color;
            telltale.intensity=danger?1.54f+.752f*Sin(t*14):.99f+.21f*Sin(t*1.86f);
            petal.localRotation=Quaternion.Slerp(petal.localRotation,Quaternion.Euler(danger?-58:-37,0,0),1-Exp(-dt*11));
            if(danger && !Building && string.IsNullOrEmpty(game.Prompt))
                game.Prompt=game.T(ShoalSteps<4?"cays.brake":"cays.draft");
        }
    }

    internal sealed partial class Roadstead
    {
        void ShowPearls(float dt)
        {
            g.Tides.BeaconWatch(dt);
            if(Me.boat && Reply.HasPipe && S.tide.belayed && !Me.recorded && !Me.pole.Active)
                g.Prompt=g.T("cays.borrow");
        }
    }
}
