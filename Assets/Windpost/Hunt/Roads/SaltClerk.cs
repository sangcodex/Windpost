using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        internal static readonly Vector3 LedgerPos=V(1.873f,0,-.472f);
        static readonly Vector3 PenStart=LedgerPos+V(0,0,-.706f);
        Pose writer;
        Transform counter,stamp,feather,nib,page;
        Light deskLight;
        Vector3 seal;
        internal Transform Nib=>nib;
        internal Transform Page=>page;
        internal Transform Writer=>writer.root;
        internal Transform Counter=>counter;
        internal Transform InkStamp=>stamp;
        internal bool Standing=>Book.round>65.735f && Book.round<80.34f;
        internal static Vector3 Visitor=>OfficeAt(LedgerPos.x,LedgerPos.z+1.147f);

        void InstallDesk()
        {
            counter=Place("Registry/ClerkDesk",Office,LedgerPos);
            Solid(counter,V(0,.412f,0),1.76f,.824f,.802f);
            Solid(counter,V(.689f,1.012f,.231f),.214f,.42f,.21f);
            deskLight=Lamp(Art.Find(counter,"Wick"),V(-.085f,.167f,.081f),new Color(1,.59f,.304f),1.451f,3.37f);
            page=Art.Find(counter,"Page");
            writer=Resident("TollTaker",Office,PenStart,0,3.184f,"Registry");
            Solid(writer.root,V(0,.757f,0),.49f,1.507f,.338f);
            feather=Place("Registry/Quill",writer.Joint("HandR"),V(.005f,-.074f,.014f));
            nib=Art.Find(feather,"Tip");
            stamp=Art.Find(counter,"Stamp");
            seal=stamp.localPosition;
        }

        // A short walk to the harbour window. Pause in place for a visitor;
        // keep the clock on the authority to avoid walking through a guest.
        static Vector3 WriterPost(float t,out float yaw,out float step)
        {
            float leg=t<73?t:Max(0,81-t)+65;
            float sign=t<73?0:180;
            float walk=Clamp01((leg-66.31f)/1.51f);
            float side=Clamp01((leg-68.36f)/2.417f);
            float stride=SmoothStep(0,1,walk);
            float along=SmoothStep(0,1,side);
            float first=SmoothStep(0,1,InverseLerp(65.763f,66.34f,leg));
            float second=SmoothStep(0,1,InverseLerp(67.79f,68.339f,leg));
            float peek=SmoothStep(0,1,InverseLerp(70.926f,71.879f,leg));
            float inner=SmoothStep(0,1,InverseLerp(65,65.8f,leg))*(1-SmoothStep(0,1,InverseLerp(71,72.44f,leg)));
            yaw=first*90-second*90+peek*44+sign*inner;
            step=Max(walk*(1-walk)*7.586f,side*(1-side)*8.44f);
            return PenStart+V(1.887f*stride,0,3.403f*along);
        }

        void DeskRound(float dt)
        {
            Book.paused=true;
            if(Book.met && Now-Book.looked<2.291f && (Book.round<64.3f || Greeting))return;
            float next=Repeat(Book.round+dt,81);
            var goal=WriterPost(next,out _,out _);
            if(goal!=writer.root.localPosition)
            {
                var at=Office.TransformPoint(goal);
                foreach(var hunter in S.players)
                    if(hunter.active && (hunter.pos-at).sqrMagnitude<.355f)return;
                writer.root.localPosition=goal;
            }
            Book.paused=false;
            Book.round=next;
        }

        internal float PenLift {get;private set;}
        void ShowClerk(float dt,bool near)
        {
            var b=Book;
            float elapsed=Now-b.printer;
            float imprint=b.stamps>0?Max(0,1-Abs(elapsed-.314f)/.185f):0;
            stamp.localPosition=seal-Vector3.up*(.055f*SmoothStep(0,1,imprint));
            if(deskLight.enabled!=near)deskLight.enabled=near;
            var point=WriterPost(b.round,out float heading,out float pace);
            writer.root.localPosition=point;
            writer.root.localRotation=Quaternion.Euler(0,heading,0);
            if(!near)
            {
                writer.Detail(19);
                return;
            }
            float age=Now-b.looked;
            float listen=b.met?Field.Smooth(2.37f,1.955f,age):0;
            float p=Repeat(Now,2.62f)/2.62f;
            float yaw=4+12*(p<.79f?p/.79f:InverseLerp(1,.79f,p))+.254f*Sin(p*PI*28);
            float away=Field.Smooth(64.866f,65.741f,b.round)*(1-Field.Smooth(80.34f,80.989f,b.round));
            float lift=7.82f*Max(listen,Max(Sin(PI*InverseLerp(.79f,1,p))*(p>.79f?1:0),Clamp01(away*8)));
            PenLift=lift;
            writer.Person(Now,dt,b.paused?0:pace);
            if(away>=.999f)
            {
                float respond=Greeting?listen*Field.Smooth(.02f,.284f,age):0;
                writer.Turn("Head",4-7*respond,17*Sin(Now*1.543f));
                if(respond>.001f)
                {
                    writer.Turn("ArmL",-35*respond,0,2+51*respond);
                    writer.Turn("ElbowL",-6-38*respond,18*respond,respond*(56+15*Sin(7.12f*age)));
                }
                return;
            }
            var body=writer.Joint("Body");
            body.localPosition=Vector3.Lerp(V(0,.58f,0),body.localPosition,away);
            body.localRotation=Quaternion.Slerp(Quaternion.identity,body.localRotation,away);
            void Write(string name,float x,float y=0,float z=0)
            {
                var joint=writer.Joint(name);
                joint.localRotation=Quaternion.Slerp(Quaternion.Euler(x,y,z),joint.localRotation,away);
            }
            Write("Spine",0);
            Write("Head",13-22*listen,-11+14*listen,-4+2*listen);
            Write("ArmL",-65,-8);
            Write("ElbowL",-6);
            Write("HandL",0,90);
            Write("ArmR",-52-lift,Clamp(yaw,4,16));
            Write("ElbowR",-38+lift);
            Write("HandR",0);
        }
    }
}
