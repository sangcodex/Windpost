using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Carving;

namespace Windpost
{
    // The ferryman's bell calls the missing street's last regular passenger.
    sealed class QuayNames
    {
        readonly HuntGame game;
        readonly Pose wolf;
        readonly Transform tag;
        readonly Vector3 start=new Vector3(-8.65f,1.22f,13);
        readonly Vector3 end=new Vector3(-4.24f,1.21f,12.87f);
        readonly Vector3 board=new Vector3(-4.95f,1.2f,11.68f);
        internal Vector3 Rack=>board;
        readonly Vector3 slot;
        bool heard;
        const float Duration=3.25f;

        public QuayNames(HuntGame host)
        {
            game=host;
            var rack=new Carving();
            var wood=Color(0x824832,Timber);
            var metal=Color(0xeca853,Brass);
            for(int i=-1;i<=1;i+=2)
            {
                rack.Beam(Vector3.right*(.77f*i),new Vector3(.77f*i,1.22f,0),.086f,.13f,wood);
                rack.Tube(new Vector3(.77f*i,1.13f,0),new Vector3(.77f*i,1.28f,0),.085f,metal);
            }
            rack.Beam(new Vector3(-.83f,1.07f,0),new Vector3(.83f,1.07f,0),.1f,.17f,wood);
            for(int j=0;j<7;j++)
            {
                Vector3 p=new Vector3((j-3)*.212f,.91f,.058f);
                rack.Tube(p,p+Vector3.up*.164f,.012f,metal,5);
                if(j==6){slot=board+p;continue;}
                rack.Beam(p-Vector3.up*.28f,p,.183f,.047f,Color(j%2==0?0x205759:0x783829,Paint));
                for(int k=0;k<=j;k++)
                {
                    var a=p+new Vector3((k%3-1)*.045f,-.085f-.08f*(k/3),.03f);
                    rack.Tube(a,a-Vector3.up*.058f,.009f,metal,5);
                }
            }
            var stand=Art.Surface(game.Root,rack.Mesh("Street plates"),Art.Finish("Enamel"));
            stand.position=board;
            KeepKit.Solid(stand,new Vector3(0,.89f,.026f),1.674f,.591f,.162f);
            for(int side=-1;side<=1;side+=2)
                KeepKit.Solid(stand,new Vector3(.77f*side,.606f,0),.117f,1.21f,.121f);
            var last=new Carving();
            last.Beam(Vector3.down*.28f,Vector3.zero,.183f,.047f,Color(0x22706b,Paint));
            var head=new Vector3(.055f,-.076f,.032f);
            last.Tube(head,head-Vector3.right*.117f,.015f,metal);
            last.Tube(head,head-new Vector3(.091f,.154f,0),.014f,metal);
            tag=Art.Surface(game.Root,last.Mesh("The missing address"),Art.Finish("Enamel"));
            wolf=new Pose(Art.Model("Wilds/FrostWolf",game.Root),"FrostWolf");
            wolf.root.localScale=Vector3.one*.83f;
        }

        public bool Answer(int seat)
        {
            var state=game.State;
            if(state.loot==0 || state.homeAt>0 || (state.players[seat].pos-board).sqrMagnitude>10)return false;
            state.homeAt=state.time;
            state.oreBank=Mathf.Min(HuntState.MaxStock,state.oreBank+2);
            for(int i=0;i<2;i++)if(state.players[i].active)game.Notify(i,"dog.found");
            return true;
        }

        public void Render()
        {
            var s=game.State;
            bool called=s.homeAt>0;
            if(called && !heard)
            {
                heard=true;
                if(s.time-s.homeAt<.5f)game.Sound("howl",1.27f,.36f);
            }
            float t=s.time,age=called?t-s.homeAt:0;
            float u=Clamp01(age/Duration);
            var p=Vector3.Lerp(start,end,u);
            float gait=Sin(u*PI*10)*SmoothStep(0,1,Min(u,1-u)*10);
            wolf.root.position=p+Vector3.up*(.023f*Abs(gait));
            float yaw=called?Lerp(91,136,SmoothStep(0,1,age-Duration)):107;
            wolf.root.rotation=Quaternion.Euler(0,yaw,0);
            wolf.Turn("ForeL",27*gait);wolf.Turn("ForeR",-27*gait);
            wolf.Turn("HindL",-25*gait);wolf.Turn("HindR",25*gait);
            wolf.Turn("WristL",Min(0,gait*26));wolf.Turn("WristR",Min(0,-gait*26));
            wolf.Turn("Tail",0,Sin(t*(called?7:3))*(called?30:8));
            var v=s.players[game.Local].pos-p;
            float look=v.sqrMagnitude<19?Clamp(DeltaAngle(yaw,Atan2(v.x,v.z)*Rad2Deg),-43,43):0;
            wolf.Turn("Head",Sin(3*t)*4-6,look,6*Cos(t*1.3f));
            wolf.Turn("EarR",Repeat(t,4.1f)<.25f?23:0);
            float drop=SmoothStep(0,1,(age-Duration)*1.6f);
            tag.position=Vector3.Lerp(p+wolf.root.forward*.52f+Vector3.up*.47f,slot,drop)+Vector3.up*(2.3f*drop*(1-drop));
            tag.rotation=Quaternion.Euler(Sin(t*7)*(1-drop)*8,Lerp(yaw,0,drop),0);
        }

        public void Draw()
        {
            var s=game.State;
            var h=s.players[game.Local];
            if(s.loot==0 || (h.pos-board).sqrMagnitude>29)return;
            if(s.homeAt>0)game.Label(wolf.root.position+Vector3.up*1.1f,game.T("dog.name"),UnityEngine.Color.white);
            else if(h.recorded && h.voice==Voice.Bell)
                game.Label(board+Vector3.up*1.45f,game.T("dog.play"),UnityEngine.Color.cyan);
        }
    }
}
