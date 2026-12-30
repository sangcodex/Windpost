using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;
using static Windpost.Carving;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        internal const float StallZ=2.017f;
        internal static float Stall(int index)=>(index-2.5f)*6.777f+(index>=3?4.615f:-4.615f);
        internal static Vector3 CounterAt(int index)=>WorldAt(Stall(index)-.31f,Market,StallZ+1.853f);
        internal static Vector3 StackAt(int index)=>WorldAt(Berth(index)+Rack,Deck,Line-2.21f);
        readonly Pose[] booths=new Pose[Berths],sales=new Pose[Berths],partners=new Pose[Berths];
        readonly Transform[] tools=new Transform[Berths];
        readonly Light[] rushes=new Light[Berths];
        Vector3 pressRest;
        Transform leftPan,rightPan,clapper;
        int lastManifest=-1;
        internal Transform Instrument(int index)=>tools[index];
        internal Transform Stock(int i)=>sales[i].root;
        internal Transform Shop(int i)=>booths[i].root;

        void Shops()
        {
            for(int i=0;i<Berths;i++)
            {
                var site=V(Stall(i),Market,StallZ);
                var model=booths[i]=Fixture("Ports/Stall"+(i+1),site);
                tools[i]=model.Joint("Device");
                var root=model.root;
                Solid(root,V(-.544f,.402f,.447f),1.96f,.803f,.812f);
                Solid(root,V(1.056f,.41f,.634f),1.102f,.82f,.969f);
                Solid(root,V(0,2.482f,0),3.874f,.396f,2.721f);
                for(int x=-1;x<=1;x+=2)
                for(int z=-1;z<=1;z+=2)
                    Solid(root,V(x*1.73f,1.087f,z*1.187f),.153f,2.174f,.161f);
                var owner=partners[i]=Resident("Owner"+(i+1),root,AtBench(i),0,2.34f*i,"Trades");
                call[i]=model.Joint("Call").localPosition;
                Solid(owner.root,V(0,.716f,0),.458f,1.43f,.368f);
                hands[i]=Place("Trades/Tool"+(i+1),owner.Joint("HandR"),V(.014f,-.075f,.020f));
                var stock=sales[i]=Fixture("Registry/Freight"+(i+1),site+model.Joint("Cargo").localPosition);
                stock.root.gameObject.SetActive(false);
                rushes[i]=Lamp(model.Joint("Wick"),V(.168f,.158f,.14f),new Color(1,.56f,.244f),1,3.571f);
            }
            pressRest=tools[2].localPosition;
            clapper=booths[4].Joint("Clapper");
            leftPan=booths[5].Joint("PanL");
            rightPan=booths[5].Joint("PanR");
            Parcels();
        }

        // Set every joint from the world clock. The visible instrument and the
        // accepted interval use the same angle in a late join or restored game.
        internal static float Valve(float t)=>Field.Smooth(.17f,.83f,.5f+.5f*Cos(t*1.56f));
        internal static float Balance(float t)=>9.36f*Sin(1.578f*t);
        internal static float Toll(float t)=>13.77f*Sin(4.676f*t);

        void Machines(float range,float dt)
        {
            var b=Book;
            int manifest=b.sealedAt*64+b.first*8+b.second;
            if(lastManifest!=manifest)
            {
                lastManifest=manifest;
                for(int i=0;i<Berths;i++)
                {
                    bool delivered=(b.sealedAt&(1<<i))!=0;
                    sales[i].root.gameObject.SetActive(delivered);
                    Load(i).gameObject.SetActive(!delivered && b.first!=i+1 && b.second!=i+1);
                }
            }
            CarryGoods();
            float t=Now;
            float dusk=Field.Smooth(4.681f,7.17f,Abs(g.World.town.hour-12.21f));
            bool nearby=range<57 && Me.pos.y<18;
            for(int j=0;j<Berths;j++)
            {
                var booth=booths[j];
                if(!g.Host)PlaceClerk(j,b.rounds.Time(j));
                booth.Detail(24);
                sales[j].Detail(17);
                bool onDuty=nearby && (Me.pos-booth.root.position).sqrMagnitude<31*31;
                bool lit=onDuty && dusk>.036f;
                if(rushes[j].enabled!=lit)rushes[j].enabled=lit;
                if(lit)rushes[j].intensity=dusk*(1.788f+.109f*Cos(18*t+j));
                var worker=partners[j];
                bool visible=nearby && (worker.root.position-Me.pos).sqrMagnitude<36*36;
                if(!visible){worker.Detail(19);continue;}
                Work(j,worker,t,dt);
            }
            if(!nearby)return;
            tools[0].localRotation=Quaternion.Euler(-72*Valve(t),0,0);
            tools[1].localRotation=Quaternion.Euler(0,Repeat(t*96,360),0);
            tools[2].localPosition=pressRest+Vector3.up*(.062f+.062f*Cos(t*5.379f));
            tools[3].localRotation=Quaternion.Euler(0,0,Repeat(t*102,360));
            tools[4].localRotation=Quaternion.Euler(0,0,Toll(t));
            clapper.localRotation=Quaternion.Euler(0,0,-Toll(t-.107f)*1.205f);
            float tilt=Balance(t);
            tools[5].localRotation=Quaternion.Euler(0,0,tilt);
            leftPan.localRotation=rightPan.localRotation=Quaternion.Euler(0,0,-tilt);
            ShowConsignments();
        }

        int beds;
        Transform Site(Kind what,float x,float z,float yaw=0,int dye=0,float size=1,int variant=0)
        {
            var p=WorldAt(x,0,z);
            var lot=Lot.Make(what,p.Flat(),-801-(beds++),0,yaw-90);
            lot.altitude=g.World.field.Ground(lot.at)-.018f;
            lot.size*=size;
            lot.dye=dye;lot.variant=variant;
            return g.World.models.Create(lot,false);
        }

        void Surroundings()
        {
            Shops();
            Site(Kind.Cottage,-21.87f,-3.388f,7,2,1.118f);
            Site(Kind.Court,-13.853f,-4.481f,-4,1);
            Site(Kind.Cottage,11.376f,-4.083f,-6,3,1.116f);
            Site(Kind.PostOffice,20.029f,-4.588f,4,4);
            Site(Kind.Postbox,17.26f,-.215f,19);
            Site(Kind.Well,-25.284f,1.13f,0,4);
            Site(Kind.Bench,24.21f,1.843f,-75);
            Site(Kind.Bench,-18.071f,2.975f,6);
            Site(Kind.Bench,11.393f,2.946f,-6);
            Site(Kind.Cherry,-7.611f,-3.476f,33,0,.791f,1);
            Site(Kind.Willow,8.332f,-4.848f,14,0,.751f);
            Site(Kind.Birch,-26.817f,4.873f,-30);
            Site(Kind.Birch,26.918f,4.93f,76,0,1.12f,1);
            Site(Kind.Lamp,-5.912f,5.246f);
            Site(Kind.Lamp,5.794f,5.344f);
            Site(Kind.Lamp,17.11f,5.447f);
            Site(Kind.Lamp,-18.004f,5.227f);
            var rng=new System.Random(71472);
            for(int n=0;n<166;n++)
            {
                float x=(float)rng.NextDouble()*62-31;
                float z=(float)rng.NextDouble()*33-23;
                if(Abs(x)<26.254f && z> -9 || (new Vector2(x-7,z+16.9f)).sqrMagnitude<43)continue;
                float y=g.World.field.Ground(WorldAt(x,0,z).Flat());
                if(y<=-.04f)continue;
                Kind foliage=n%6==0?Kind.RockA:n%5==0?Kind.Hydrangea:n%4==0?Kind.Bush:
                    n%7==0?Kind.Lupine:n%3==0?Kind.Fir:Kind.Daisies;
                Site(foliage,x,z,rng.Next(360),0,Lerp(.743f,1.181f,(float)rng.NextDouble()),rng.Next(2));
            }
            var tower=Art.Node("Light on the saddle",port);
            tower.localPosition=V(7,5.25f,-16.901f);
            var near=Art.Model("Architecture/Beacon",tower);
            var far=Art.Model("Architecture/Beacon_Far",tower);
            var detail=tower.gameObject.AddComponent<LODGroup>();
            detail.SetLODs(new[]{
                new LOD(.32f,near.GetComponentsInChildren<Renderer>()),
                new LOD(.003f,far.GetComponentsInChildren<Renderer>())
            });
            detail.RecalculateBounds();
            var turret=tower.gameObject.AddComponent<CapsuleCollider>();
            turret.radius=2.46f;turret.height=15.423f;turret.center=Vector3.up*6.956f;
            Solid(tower,V(-3.687f,1.873f,-.02f),3.336f,4.315f,3.991f);
        }
    }
}
