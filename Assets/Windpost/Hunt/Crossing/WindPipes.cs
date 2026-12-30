using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;
using static Windpost.Atolls;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        static readonly Color Honey=new Color32(255,191,94,255),Luck=new Color32(79,236,219,255);
        float oldGate,reedAngle,claspAngle;
        bool letterSeen,tuned,wasMoving,wasAshore,heardShell;
        float gateChime;
        internal float VaneDirection=>vane.eulerAngles.y;
        internal float CowlDirection=>cowl.eulerAngles.y;

        void ShowIslets(float dt)
        {
            if(!g.Host)SetTideDoor(Reply.fence);
            ReadLetter();
            for(int j=0;j<Count;j++)islands[j].Detail(j==Eye?22:29);
            var h=Me;
            var p=h.pos.Flat();
            float scale=g.Running && h.pos.y<9?1:0;
            float north=Vector2.SqrMagnitude(p-At[Horn]);
            float west=Vector2.SqrMagnitude(p-At[Post]);
            float south=Vector2.SqrMagnitude(p-At[Eye]);
            float night=Field.Smooth(4.85f,7.07f,Abs(g.World.town.hour-12.37f));
            bool moon=scale>0 && night>.04f;
            hornLight.enabled=moon && north<1225;
            mailLight.enabled=moon && west<484;
            lowLight.enabled=scale>0 && south<529 && (!Reply.lamp || moon);
            if(north<99*99)Breeze(dt,north,night);
            if(west<28*28)SignalRags(west,night);
            if(south<46*46)ThroughTheEye(dt,south,night);
            oldGate=Reply.fence;
            heardShell=Reply.lamp;
            letterSeen=Reply.letter;
            tuned=Reply.piped;
            ShowPearls(dt);
            if(!g.Running)return;
            string tip=IsletHint(h);
            if(tip!=null)g.Prompt=tip;
        }

        void Breeze(float dt,float range,float night)
        {
            Vector2 wind=g.Weather.Wind;
            float head=Atan2(wind.x,wind.y)*Rad2Deg;
            float offset=1.47f*Sin(Now*4.13f)+.577f*Cos(Now*9.88f);
            reedAngle=LerpAngle(reedAngle,head+offset,1-Exp(-dt*6.54f));
            claspAngle=MoveTowardsAngle(claspAngle,reedAngle,dt*21.8f);
            vane.rotation=Quaternion.Euler(0,reedAngle,0);
            cowl.rotation=Quaternion.Euler(0,claspAngle,0);
            if(range>38*38)return;
            float age=Now-Reply.recorded;
            float strength=Reply.piped?Field.Smooth(2.31f,1.055f,age):0;
            hornLight.intensity=(.829f+1.21f*strength)*night;
            var lines=g.Tides.PierLight;
            float pulse=.067f+.021f*Sin(Now*6.132f);
            var source=reed.position+reed.forward*.043f;
            lines.Glow(source,pulse+.144f*strength,Honey,.81f);
            if(range<28 && !tuned && Reply.piped && age<.25f)
                lines.Burst(source,Honey,7,.31f);
            if(strength>.001f)
            {
                ReedRing(lines,source,age*1.98f,.54f*strength);
                if(age>.631f)ReedRing(lines,source,(age-.631f)*1.56f,.683f*strength);
            }
            if(range>22*22 || wind.sqrMagnitude<.15f)return;
            for(int i=0;i<17;i++)
            {
                float u=Repeat(Now*.467f+i*.331f,1);
                float x=Sin(i*15.27f);
                float y=i*.029f-.198f+u*(.36f+Cos(i*1.137f)*.38f);
                var p=cowl.position+Vector3.up*(y+.83f)+(wind*u*3.19f+wind.Side()*x*.429f).Up(0);
                var v=wind.Up(.155f)*(.29f+.28f*Cos(i*35f));
                lines.Line(p,p+v,.014f,Color.white,Sin(u*PI)*.426f);
            }
        }

        void ReedRing(TideGlint lines,Vector3 center,float r,float power)
        {
            var up=reed.up*r;
            var side=reed.right*r;
            var start=center+side;
            for(int k=1;k<=26;k++)
            {
                float t=k*PI/13;
                var point=center+side*Cos(t)+up*Sin(t);
                lines.Line(start,point,.013f,Honey,power);
                start=point;
            }
        }

        void SignalRags(float range,float night)
        {
            var lines=g.Tides.PierLight;
            mailLight.intensity=night*(2.36f+.128f*Cos(Now*4.7f));
            if(range>256)return;
            if(!letterSeen && Reply.letter)lines.Burst(letters.position,Honey,8,.86f,Impact.Sand);
            var target=Reply.letter?scar.position:letters.position+letters.forward*.221f;
            lines.Glow(target,.076f+.033f*Sin(Now*3.81f),Honey,.84f);
        }

        void ThroughTheEye(float dt,float range,float night)
        {
            bool moving=Abs(oldGate-screenHeight)>.0001f;
            if(gateChime>0)gateChime-=dt;
            if(range<144 && moving!=wasMoving && gateChime<=0)
            {
                g.Sound(moving?"forge":"wood",moving?.47f:.623f,.465f);
                gateChime=.49f;
            }
            wasMoving=moving;
            bool landing=InsideArch(Me.pos);
            if(!wasAshore && landing && range<53 && Reply.Open)g.Sound("splash",.68f,.376f);
            wasAshore=landing;
            var lines=g.Tides.PierLight;
            float lift=Reply.Lid(Now);
            var p=amber.position;
            lowLight.intensity=(Reply.lamp?.37f:.87f+lift*.73f)*(.7f+.107f*Sin(4.1f*Now)+night);
            if(range>18*18)return;
            if(!heardShell && Reply.lamp && Now-Reply.lifted<.31f)
            {
                lines.Burst(p,Luck,14,1.4f,Impact.Water);
                g.Sound("chime",1.116f,.91f);
            }
            if(Reply.lamp)return;
            if(lift>.13f)lines.Glow(p+Vector3.up*.126f,.21f*lift,Honey,.87f*lift);
            var lamp=Reply.ebb?Luck:Honey;
            var basePoint=At[Eye].Up(Max(-.227f,g.Tides.Ocean+.063f));
            for(int i=1;i<=7;i++)
            {
                float a=Repeat(i*.142857f+Now*.658f,1);
                var mark=basePoint+V(.113f*Sin(a*PI*2),.021f,a*4.541f-2.381f);
                lines.Glow(mark,.063f,lamp,.412f*Sin(a*PI));
            }
        }
    }
}
