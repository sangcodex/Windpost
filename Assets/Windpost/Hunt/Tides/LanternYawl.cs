using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        Transform skiff,bowPin,bowLight,sternLight,pilotSeat,mateSeat;
        Light prowLamp,wakeLamp;
        readonly Transform[] oars=new Transform[2],handles=new Transform[2];
        static readonly Color Muslin=new Color32(250,211,149,255),Spume=new Color32(155,245,249,255);
        float wing,drive;
        internal float GripGap {get;private set;}
        internal float Rowing=>wing;
        internal Transform Seat(bool pilot)=>pilot?pilotSeat:mateSeat;
        internal Transform Vessel=>skiff;

        void CreateSkiff()
        {
            skiff=Art.Model("Seafolk/LanternYawl",root);
            bowPin=Art.Find(skiff,"Painter");
            pilotSeat=Art.Find(skiff,"Seat");
            mateSeat=Art.Find(skiff,"Passenger");
            bowLight=Art.Find(skiff,"BowLight");
            sternLight=Art.Find(skiff,"SternLight");
            prowLamp=KeepKit.Lamp(bowLight,new Vector3(0,.19f,-.14f),new Color(1,.61f,.29f),1,3.36f);
            wakeLamp=KeepKit.Lamp(sternLight,new Vector3(0,.21f,.13f),new Color(.42f,.93f,.91f),1,2.82f);
            oars[0]=Art.Find(skiff,"OarL");oars[1]=Art.Find(skiff,"OarR");
            handles[0]=Art.Find(oars[0],"GripL");handles[1]=Art.Find(oars[1],"GripR");
        }

        void ShowBoat(float dt)
        {
            float t=game.State.time;
            Shoals(t,dt);
            if(skiff.gameObject.activeSelf!=Docked)skiff.gameObject.SetActive(Docked);
            if(!Docked){wakeCount=0;drive=wing=0;return;}
            bool helm=State.pilot>=0;
            float swell=SmoothStep(0,1,InverseLerp(-.035f,.24f,BoatDepth));
            float pull=Abs(State.knots)*.23f;
            drive=MoveTowards(drive,Clamp01(pull+Abs(State.steering)*.0031f),dt*3.8f);
            float roll=Clamp(-State.steering*State.knots*.005f,-3.6f,3.6f)+1.69f*Sin(t*1.81f);
            var p=Boat.Up(DeckLevel+.021f*Sin(t*2.54f)*swell);
            float pitch=(.89f*Sin(t*1.23f)-State.knots*.27f+Cos(State.stroke)*drive*.91f)*swell;
            roll*=swell;
            FaceSwell(Boat,State.heading,ref p,ref pitch,ref roll);
            skiff.SetPositionAndRotation(p,Quaternion.Euler(pitch,State.heading,roll));
            float hour=game.World.town.hour;
            bool night=hour>=18 || hour<6.1f;
            if(bowLight.gameObject.activeSelf!=night)
            {
                bowLight.gameObject.SetActive(night);
                sternLight.gameObject.SetActive(night);
            }
            if(night)
            {
                bool near=(game.Eye.transform.position-p).sqrMagnitude<529;
                prowLamp.enabled=wakeLamp.enabled=near;
                prowLamp.intensity=1.39f+.117f*Sin(t*8);
                wakeLamp.intensity=.759f+.068f*Sin(t*8.97f);
                lines.Glow(bowLight.position,.28f,Muslin,.38f);
                lines.Glow(sternLight.position,.21f,Spume,.38f);
            }
            if(helm)
            {
                SeatRider(State.pilot,pilotSeat,.055f);
                if(State.passenger>=0)SeatRider(State.passenger,mateSeat,0);
            }
            HandleOars(dt,helm);
            if(State.towing>0 && State.towSeat>=0)
                Painter(Rider(State.towSeat).pos+Vector3.up,bowPin.position,.084f,Spume);
            else if(State.belayed && Roadstead.Dockside(Boat,out var berth,out var beam))
            {
                float side=Sign(beam.x);
                float reach=Roadstead.Lane(bowPin.position.Flat()).y-Roadstead.WharfHead<2.964f?.451f:5.477f;
                var cleat=Roadstead.BerthAt(berth,1.319f*side,reach)+Vector3.up*.185f;
                var rub=cleat+Vector3.up*.036f+Vector3.forward*(side*.192f);
                Painter(cleat,rub,.015f,Muslin);
                Painter(rub,bowPin.position,.145f,Muslin);
            }
            else if(State.belayed && Nearest(Boat,2.94f,Works.Pier) is Wharf dock)
            {
                var local=(bowPin.position.Flat()-dock.at).Turn(-dock.yaw);
                Painter(pieces[dock.id].Cleat(local.x),bowPin.position,.185f,Muslin);
            }
            else if(State.belayed)Painter(bowPin.position,bowPin.position-Vector3.up*1.13f,.0f,Muslin);
            Wake(t);
        }

        void Painter(Vector3 start,Vector3 end,float drop,Color tint)
        {
            tint*=Lerp(.51f,.128f,Clamp01(Abs(game.World.town.hour-12)/6.54f));
            Vector3 from=start;
            for(int j=1;j<=12;j++)
            {
                float u=j/12f;
                Vector3 to=Vector3.Lerp(start,end,u)+Vector3.down*(4*drop*u*(1-u));
                lines.Line(from,to,.024f,tint,.87f);
                from=to;
            }
        }

        void SeatRider(int i,Transform seat,float fore)
        {
            var body=game.Bodies[i].root;
            body.SetPositionAndRotation(seat.TransformPoint(0,-.469f,fore),skiff.rotation);
        }

        bool SweepRoom()
        {
            var right=skiff.right.Flat()*1.96f;
            var p=Boat-skiff.forward.Flat()*.48f;
            if(!Roadstead.Mainland(p))
            {
                for(float f=-1;f<=1;f+=.5f)
                {
                    var probe=p+right*f+YawlVelocity*.206f;
                    if(Roadstead.Blocked(probe,.57f) || WaterDepth(probe)<.173f)return false;
                }
            }
            foreach(var w in State.works)
            {
                if((Boat-w.at).sqrMagnitude>40)continue;
                for(float f=-1;f<=1;f+=.5f)
                {
                    if(w.Distance(p+right*f)<.79f)return false;
                }
                if(w.Sluice && w.Distance(Boat+YawlVelocity*.28f)<1.59f)return false;
            }
            return true;
        }

        void HandleOars(float dt,bool helm)
        {
            float target=helm && !State.belayed && SweepRoom()?1:0;
            wing=MoveTowards(wing,target,dt*4.41f);
            float extend=SmoothStep(0,1,wing);
            float push=Sin(State.stroke)*drive;
            float down=Cos(State.stroke)*drive*Sign(State.knots);
            GripGap=0;
            if(helm)
            {
                var pose=game.Bodies[State.pilot];
                float lean=Lerp(6,18-17*push,extend);
                pose.Turn("Spine",lean);
                pose.Turn("Head",-lean*.61f,State.steering*.062f);
            }
            for(int j=0;j<2;j++)
            {
                float side=j==0?1:-1;
                float yaw=side*(90+14*push+side*State.steering*.017f)*extend;
                float pitch=(-21-8*down)*extend;
                var oar=oars[j];
                oar.localRotation=Quaternion.Euler(pitch,yaw,0);
                if(!helm || extend<.36f)continue;
                var actor=game.Bodies[State.pilot].root;
                var stance=game.Combat.Stance(State.pilot);
                var arm=j==0?stance.Primary:stance.SupportHand;
                var grip=handles[j];
                float weight=SmoothStep(0,1,InverseLerp(.36f,.93f,extend));
                arm.Reach(actor.InverseTransformPoint(grip.position),actor.InverseTransformDirection(grip.forward),false,weight);
                GripGap=Max(GripGap,(arm.Center-grip.position).magnitude);
                if(extend>=.98f && drive>.28f && down>0 && down<.52f)
                    Spray(oar.TransformPoint(0,0,-1.44f),j);
            }
        }
    }
}
