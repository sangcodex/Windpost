using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class Player
    {
        readonly World world;
        readonly CharacterController body;
        readonly Shadow shadow;
        readonly Light carry;
        readonly Transform root;
        Vector3 outside,standing;
        float vertical, contact, step;
        Vector2 velocity;
        Vector3 petPoint;
        public float Pat=>Field.Smooth(0,.42f,Cuddle)*Field.Smooth(2.22f,1.66f,Cuddle);
        public Vector3 PetPoint=>petPoint;
        public readonly Pose person;
        public Vector3 Position=>root.position;
        public Vector2 Flat=>Position.Flat();
        public bool Walking{get;private set;}
        public Room room{get;private set;}
        public bool Indoors=>room!=null;
        public bool Seated{get;private set;}
        public float Cuddle{get;private set;}
        public bool OnGround=>body.isGrounded || contact<.065f;
        public float Motion=>velocity.magnitude;
        public Lot target{get;private set;}
        public Vector2 Spawn=>!Walking ? world.town.spawn : (Indoors ? outside:Seated?standing:Position).Flat();
        public event System.Action<bool> Footfall;

        public Player(World world)
        {
            this.world=world;
            root=Art.Node("Resident",world.root);
            root.gameObject.layer=8;
            body=root.gameObject.AddComponent<CharacterController>();
            body.height=1.51f;
            body.radius=.247f;
            body.center=new Vector3(0,.769f,0);
            body.skinWidth=.016f;
            body.minMoveDistance=0;
            body.slopeLimit=49;
            body.stepOffset=.25f;
            person=Pose.Spawn("Courier",root);
            shadow=new Shadow(world.root,.42f,.31f);
            carry=Art.Node("Firefly lantern",root).gameObject.AddComponent<Light>();
            carry.type=LightType.Point;
            carry.range=5.56f;
            carry.intensity=3.63f;
            carry.color=new Color(1,.65f,.373f);
            carry.transform.localPosition=new Vector3(0,1.28f,.32f);
            body.enabled=false;
            root.gameObject.SetActive(false);
            shadow.plane.gameObject.SetActive(false);
        }

        public void Enter(Vector2 point,float heading)
        {
            Walking=true;
            root.gameObject.SetActive(true);
            shadow.plane.gameObject.SetActive(true);
            Warp(world.field.Place(world.field.Nearest(point),.07f),heading);
        }
        public void Exit()
        {
            if(Indoors)GoOutside();
            if(Seated)Stand();
            world.town.spawn=Flat;
            Walking=false;
            Cuddle=0;
            body.enabled=false;
            root.gameObject.SetActive(false);
            shadow.plane.gameObject.SetActive(false);
        }

        public void Warp(Vector3 p, float heading)
        {
            body.enabled=false;
            root.position=p;
            person.root.rotation=Quaternion.Euler(0,heading,0);
            velocity=Vector2.zero;
            vertical=-1;
            contact=0;
            body.enabled=Walking && !Seated;
        }

        public void GoInside(Lot house)
        {
            if(Indoors || !Walking)return;
            outside=Position;
            room=new Room(world,house);
            Warp(room.Center+new Vector3(0,.063f,2.824f),180);
        }

        public void GoOutside()
        {
            if(!Indoors)return;
            if(Seated)Stand();
            float yaw=room.House.yaw;
            room.Close();
            room=null;
            Warp(outside+Vector3.up*.022f,yaw);
        }

        public void Sit(Vector3 seat,float yaw)
        {
            standing=Position;
            Seated=true;
            Warp(seat-Vector3.up*.515f,yaw);
        }

        public void Stand()
        {
            if(!Seated)return;
            Seated=false;
            Warp(standing,person.root.eulerAngles.y);
        }

        public string Nearby(Vector3 cat)
        {
            target=null;
            if(!Walking)return "";
            if(Seated)return "stand";
            if(Indoors)
            {
                if(room.Seat && Vector3.Distance(Position,room.Seat.position)<1.64f)return "use_bench";
                Vector2 tile=(Position-room.Center).Flat();
                if(Vector2.Distance(tile,new Vector2(-2.59f,3.02f))<1.32f)return "clock_room";
                if(Vector2.Distance(tile,new Vector2(2.64f,-.27f))<1.62f)return "desk_room";
                if(Vector2.Distance(tile,new Vector2(0,-2.74f))<1.61f)return "hearth";
                return "exit_home";
            }
            if(Cuddle>0)return "";
            float catDistance=Vector3.Distance(cat,Position);
            if(catDistance<1.19f)return "pet";
            float best=2.22f;
            foreach(var o in world.town.map.lots)
            {
                if(!o.kind.Useful() || !world.models.Get(o.id))continue;
                float distance=o.kind.House()?Vector2.Distance(o.Door,Flat):Max(0,o.Distance(Flat))+.35f;
                if(distance>=best)continue;
                best=distance;
                target=o;
            }
            if(catDistance<Min(best,1.9f))return "pet";
            if(target==null)return "";
            if(target.kind.House())return "use_house";
            switch(target.kind)
            {
                case Kind.Postbox: return "use_post";
                case Kind.Bench: return "use_bench";
                case Kind.Lamp: return "use_lamp";
                case Kind.Well: return "use_well";
                case Kind.Dock: return "use_dock";
                default: return "";
            }
        }

        public void Pet(Vector3 cat)
        {
            Vector3 direction=(cat-Position).Flat().Up(0);
            if(direction.sqrMagnitude>.001f)person.root.rotation=Quaternion.LookRotation(direction);
            velocity=Vector2.zero;
            petPoint=cat;
            Cuddle=2.24f;
        }

        public void Tick(float t,float dt,Vector2 wish,bool jump,bool run)
        {
            if(!Walking)return;
            if(Indoors)room.Animate(t,world.town.hour);
            carry.enabled=world.town.lamp && !Indoors;
            if(Seated && (wish.sqrMagnitude>.02f || jump))Stand();
            if(Seated)
            {
                person.Person(t,dt,0,1);
                shadow.plane.gameObject.SetActive(false);
                return;
            }
            shadow.plane.gameObject.SetActive(true);
            Cuddle=Max(0,Cuddle-dt);
            float pat=Pat;
            if(Cuddle>0)
            {
                Vector2 reach=(petPoint-Position).Flat();
                float d=reach.magnitude;
                wish=d>.74f?reach.normalized*Clamp01((d-.71f)*3f):Vector2.zero;
            }
            float speed=Indoors?2.43f:run?5.2f:3.08f;
            velocity=Vector2.MoveTowards(velocity,Vector2.ClampMagnitude(wish,1)*speed,dt*21.6f);
            if(wish.sqrMagnitude>.04f)
                person.root.rotation=Quaternion.Slerp(person.root.rotation,Quaternion.LookRotation(wish.Up(0)),1-Exp(-dt*16));
            if(OnGround && vertical<0)vertical=-3.66f;
            if(jump && OnGround && !Indoors && Cuddle==0) {vertical=5.03f;contact=.19f;}
            else vertical=Max(-15,vertical-16.4f*dt);
            var before=Position;
            Vector2 dest=Flat+velocity*dt;
            if(!Indoors && (!Field.Inside(dest) || world.field.Height(dest)<.18f) && Position.y<.44f)
            {
                velocity=Vector2.zero;
                vertical=-.61f;
            }
            body.Move(velocity.Up(vertical)*dt);
            if(body.isGrounded)contact=0;
            else contact+=dt;
            if(!Indoors && Position.y<.085f)
                Warp(world.field.Place(world.field.Nearest(before.Flat()),.035f),person.root.eulerAngles.y);
            float actual=(before-Position).Flat().magnitude;
            if(body.isGrounded && actual>.002f)
            {
                step+=actual;
                if(step>1.08f)
                {
                    Footfall?.Invoke(!Indoors && world.field.OnBridge(Flat));
                    step=0;
                }
            }
            person.Person(t,dt,Min(actual/Max(.001f,dt),speed),0,pat,!OnGround);
            shadow.Follow(Position,world.field,person.root.eulerAngles.y,Indoors?0:Max(0,Position.y-world.field.Height(Flat)),Indoors);
        }
    }
}
