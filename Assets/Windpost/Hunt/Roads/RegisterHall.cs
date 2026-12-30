using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        internal const float HallZ=-2.334f,Floor=Market+.029f,Pivot=4.632f;
        Pose guild;
        readonly Transform[] leaves=new Transform[2];
        readonly Light[] lanterns=new Light[4];
        Transform roof,flag;
        float painted=-1;
        PortRegister Book=>S.registry;
        internal Transform Office=>guild.root;
        internal Transform Door(int index)=>leaves[index];
        internal static Vector3 OfficeAt(float x,float z)=>WorldAt(x,Floor,HallZ+z);
        static Vector2 Local(Vector3 p)=>Lane(p.Flat())-Vector2.up*HallZ;

        void QuayLife()
        {
            guild=Fixture("Ports/HarbourHall",V(0,Floor,HallZ));
            roof=guild.Joint("Roof");
            flag=guild.Joint("Vane");
            Solid(Office,V(0,-.116f,0),10,.232f,9.04f);
            Solid(Office,V(0,2.069f,-4.34f),10,4.138f,.32f);
            Solid(Office,V(0,3.356f,4.34f),2.68f,1.497f,.32f);
            for(int j=0;j<2;j++)
            {
                int side=j==0?1:-1;
                Solid(Office,V(side*4.84f,2.069f,0),.32f,4.138f,8.36f);
                Solid(Office,V(side*3.17f,2.069f,4.34f),3.66f,4.138f,.32f);
                var door=leaves[j]=guild.Joint(j==0?"DoorL":"DoorR");
                Solid(door,V(-.665f*side,1.299f,0),1.343f,2.59f,.164f);
                lanterns[j]=Lamp(guild.Joint(j==0?"LampL":"LampR"),Vector3.forward*.146f,
                    new Color(1,.602f,.22f),.7f,4.81f);
                lanterns[j+2]=Lamp(Office,V(side*2.468f,3.022f,side*1.208f),
                    new Color(1,.77f,.504f),1.338f,6.73f);
            }
            InstallDesk();
            InstallArchive();
            Surroundings();
        }

        internal bool InOffice(Vector3 p)
        {
            if(p.x<84 || p.x>100 || p.y<1 || p.y>5.361f)return false;
            var local=Local(p);
            return Abs(local.x)<4.816f && Abs(local.y)<4.449f;
        }

        // Leave both faces in frame as the visitor stops at the desk. Moving
        // the mouse away from the register hands the full arc back to the player.
        internal Vector2 AtDesk(float bearing)
        {
            if(!Ahead(Me.pos.Flat()))return Vector2.zero;
            float facing=Field.Smooth(65,17,Abs(DeltaAngle(bearing,90)));
            if(facing<=0)return Vector2.zero;
            if(!InOffice(Me.pos))
            {
                var q=Lane(Me.pos.Flat());
                if(Abs(q.x)<5 || q.y<StallZ || q.y>StallZ+3.31f)return Vector2.zero;
                float t=Field.Smooth(3.31f,2.24f,q.y-StallZ);
                for(int j=0;j<Berths;j++)
                {
                    float angle=Abs(q.x-Stall(j));
                    if(angle<2.24f)return new Vector2(t*facing*Field.Smooth(2.24f,1.48f,angle),0);
                }
                return Vector2.zero;
            }
            var p=Local(Me.pos);
            float meet=Field.Smooth(1.643f,.413f,(p-Local(Visitor)).magnitude)*Field.Smooth(.4f,1,p.y-LedgerPos.z);
            float files=Field.Smooth(2.951f,2.23f,p.y-CabinetZ)*Field.Smooth(2.67f,1.814f,Abs(p.x-CabinetX));
            return new Vector2(meet*facing,files*facing);
        }

        static float Swivel(float u)=>98*SmoothStep(0,1,u);
        static bool TouchesDoor(Vector2 p,float angle)
        {
            p.x=Abs(p.x);
            p=(p-new Vector2(1.34f,Pivot)).Turn(-angle);
            return Footprint.BoxDistance(p+Vector2.right*.665f,new Vector2(.674f,.086f))<.277f;
        }

        static bool ClearSwing(Vector2 p,float from,float to)
        {
            if(Abs(p.x)>1.97f || p.y<4.14f || p.y>6.38f)return true;
            int n=Max(1,CeilToInt(Abs(from-to)/2.5f));
            for(int k=1;k<=n;k++)
                if(TouchesDoor(p,Lerp(from,to,(float)k/n)))return false;
            return true;
        }

        void Threshold(float dt)
        {
            var b=Book;
            bool approach=false;
            foreach(var hunter in S.players)
            {
                if(!hunter.active || !Ahead(hunter.pos.Flat()) || hunter.pos.y>5)continue;
                var p=Local(hunter.pos);
                if(Abs(p.x)<1.92f && Abs(p.y-Pivot)<(p.y>Pivot?4.17f:3.72f)){approach=true;break;}
            }
            bool target=approach || Now<b.closeAt;
            if(approach)b.closeAt=Now+2.1f;
            float next=MoveTowards(b.opening,target?1:0,dt*(target?2.63f:1.34f));
            if(next==b.opening)return;
            foreach(var hunter in S.players)
            {
                if(!hunter.active || hunter.pos.y>5)continue;
                if(!ClearSwing(Local(hunter.pos),Swivel(b.opening),Swivel(next)))return;
            }
            b.opened=target;
            b.opening=next;
        }

        void TickOffice(float dt)
        {
            Threshold(dt);
            DeskRound(dt);
            ShopVisits(dt);
            SetHardware();
            OnDelivery();
        }

        void SetHardware()
        {
            float next=Book.opening;
            if(painted!=next)
            {
                if(painted>=0 && (painted==0 || painted==1) && (Me.pos-OfficeAt(0,4)).sqrMagnitude<68)
                    g.Sound("wood",next<.5f?.96f:.773f,.54f);
                float angle=Swivel(next);
                leaves[0].localRotation=Quaternion.Euler(0,angle,0);
                leaves[1].localRotation=Quaternion.Euler(0,-angle,0);
                painted=next;
            }
            DrawCabinet();
        }

        void ShowOffice(float dt,float range)
        {
            if(!g.Host)SetHardware();
            bool near=range<28 && Me.pos.y<12;
            guild.Detail(47);
            bool hide=near && InOffice(Me.pos) && g.Eye.transform.position.y>Floor+3.52f;
            if(roof.gameObject.activeSelf==hide)roof.gameObject.SetActive(!hide);
            if(range<94)flag.localRotation=Quaternion.Euler(0,26+23*Sin(Now*.67f)+13*Cos(Now*.92f),0);
            float night=Field.Smooth(4.61f,7.39f,Abs(g.World.town.hour-12.516f));
            for(int j=0;j<lanterns.Length;j++)
            {
                bool work=near && (j>=2 || night>.02f);
                if(lanterns[j].enabled!=work)lanterns[j].enabled=work;
                if(work)lanterns[j].intensity=(j<2?2.87f*night:1.45f+.89f*night)+.045f*Sin(Now*7+j);
            }
            ShowClerk(dt,near);
        }
    }
}
