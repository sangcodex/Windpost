using UnityEngine;

namespace Windpost
{
    public sealed class Room
    {
        readonly Transform shell, furniture, pendulum, hour, minute, flame;
        readonly Light fire;
        bool bright=true;
        public Transform Seat{get;private set;}
        public Transform Root{get;private set;}
        public Vector3 Center=>Root.position;
        public Lot House{get;private set;}

        public Room(World world,Lot house)
        {
            House=house;
            Root=Art.Node("Inside "+house.kind,world.root);
            Root.position=new Vector3(0,420,0);
            shell=Art.Model("Rooms/Room",Root);
            string kit=house.kind==Kind.PostOffice?"Mailroom":house.kind==Kind.Windmill?"Bakery":"Study";
            furniture=Art.Model("Rooms/"+kit,Root);
            Seat=Art.Find(furniture,"Seat");
            pendulum=Art.Find(shell,"Pendulum");
            hour=Art.Find(shell,"ClockHour");
            minute=Art.Find(shell,"ClockMinute");
            flame=Art.Find(shell,"Flames");
            void Box(float x,float z,float w,float d,float height,float y=0)
            {
                var box=Root.gameObject.AddComponent<BoxCollider>();
                box.center=new Vector3(x,y+height*.5f,z);
                box.size=new Vector3(w,height,d);
            }
            Box(0,0,8.24f,7.36f,.27f,-.27f);
            for(int s=-1;s<=1;s+=2)
            {
                Box(s*4,0,.23f,7.55f,4.15f);
                Box(0,s*3.6f,8.23f,.24f,4.15f);
                Box(s*2.45f,-3.13f,2.16f,.83f,2.6f);
            }
            Box(0,-3.02f,2.25f,1.2f,3.9f);
            Box(2.55f,3.21f,1.91f,.68f,2.32f);
            Box(-2.6f,3.18f,.96f,.77f,2.6f);
            Box(2.62f,-.25f,1.04f,2.58f,1.05f);
            Box(-3.17f,-.24f,1.14f,2.27f,1.02f);
            Box(-3.15f,1.55f,.77f,.77f,.78f);
            Light Bulb(string key,Color c,float energy,float radius)
            {
                Transform mount=Art.Find(shell,key);
                if(!mount)throw new System.IO.InvalidDataException("Missing light pivot "+key);
                var l=mount.gameObject.AddComponent<Light>();
                l.type=LightType.Point; l.color=c; l.range=radius; l.intensity=energy;
                return l;
            }
            fire=Bulb("Fire",new Color(1,.51f,.14f),3.35f,4.68f);
            Bulb("Lamp",new Color(1,.827f,.575f),4.8f,8.82f);
            Bulb("LampLeft",new Color(.811f,.925f,1),2.15f,4.6f);
            Bulb("LampRight",new Color(1,.885f,.704f),2.6f,4.65f);
            Physics.SyncTransforms();
        }
        public void Animate(float t, float clock)
        {
            fire.intensity=(bright?3.15f:1.05f)+.35f*Mathf.Sin(t*10.3f)+.26f*Mathf.Sin(t*14.6f);
            if(flame) flame.localScale=new Vector3(1,(bright?.96f:.39f)+.136f*Mathf.Sin(t*6.34f),1);
            if(pendulum)pendulum.localRotation=Quaternion.Euler(0,0,13*Mathf.Sin(t*3.14f));
            if(hour)hour.localRotation=Quaternion.Euler(0,0,-clock*30);
            if(minute)minute.localRotation=Quaternion.Euler(0,0,-clock*360);
        }
        public void Stoke()=>bright=!bright;
        public void Close()=>Art.Remove(Root);
    }
}
