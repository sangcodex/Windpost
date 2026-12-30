using UnityEngine;
using static Windpost.KeepKit;
using static Windpost.RoomPlan;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        readonly Transform[] furniture=new Transform[Count];
        static readonly Station[] actions={
            Station.Bed,Station.Writing,Station.Tea,Station.Books,Station.Books,
            Station.Settle,Station.Wardrobe,Station.Chest,Station.Globe,Station.Mirror
        };
        static readonly string[] calls={"bed","writing","tea","chartbook","shipbook","settle",
            "nightcoat","sailchest","globe","mirror"};
        int layout=-1;
        Light nightLight;
        Transform wardrobeL,wardrobeR,seaLid,worldBall,mirrorBox,mirrorPane,secondFlame,drawer,blueBead;
        Vector3 drawerHome;
        float coats,seabox,pocket,secret;

        internal Transform PieceAt(int slot)=>furniture[slot];

        void NightRoom()
        {
            var original=Art.Model("Quarters/NightRoom",inside);
            for(int i=0;i<Count;i++)
            {
                var def=Pieces[i];
                var item=furniture[i]=i<5?Art.Find(original,def.asset):Art.Model(def.asset,inside);
                item.localScale=Vector3.one*def.scale;
                float h=i switch{0=>.613f,1=>.871f,5=>.51f,9=>.85f,_=>def.height};
                var radius=def.half/def.scale;
                Solid(item,V(0,h*.5f,0)/def.scale,radius.x*2,h/def.scale,radius.y*2);
                if(i==0)Solid(item,V(0,.88f,-.993f),1.274f,.571f,.149f);
                if(i==5)Solid(item,V(0,.752f,-.28f),1.80f,.49f,.142f);
                if(i==9)Solid(item,V(0,1.379f,-.21f),.857f,1.08f,.152f);
            }
            nightLight=Lamp(furniture[1],V(-.41f,1.816f,.072f),Warm,4,5.61f);
            Lamp(inside,V(7.10f,6.77f,5.17f),Warm,3.28f,6.84f);
            Lamp(inside,V(6.43f,6.27f,-1.27f),Cool,2.4f,6.02f);
            wardrobeL=Art.Find(furniture[6],"DoorL");
            wardrobeR=Art.Find(furniture[6],"DoorR");
            seaLid=Art.Find(furniture[7],"Lid");
            worldBall=Art.Find(furniture[8],"World");
            SeaScale(furniture[8]);
            mirrorPane=Art.Find(furniture[9],"Mirror");
            mirrorBox=Art.Find(furniture[9],"Lid");
            var flame=Art.Find(furniture[9],"Flame");
            secondFlame=Object.Instantiate(flame,flame.parent);
            secondFlame.localPosition=Art.Find(furniture[9],"Wick").localPosition;
            secondFlame.gameObject.SetActive(false);
            Lamp(furniture[9],V(-.483f,1.36f,.37f),Warm,.94f,2.595f);
            FootBoard(furniture[5],V(0,.033f,0),0,.721f,.385f);
            FootBoard(inside,V(-10.719f,3.953f,.043f),90,.721f,.326f);
            SyncChamber(true);

            var desk=Art.Model("Chambers/KeeperDesk",inside);
            desk.localPosition=V(-5.927f,4,2.7f);
            desk.localRotation=Quaternion.Euler(0,-90,0);
            Solid(desk,V(0,.412f,0),1.8f,.829f,.85f);
            Solid(desk,V(0,1.251f,-.279f),1.81f,.85f,.263f);
            drawer=Art.Find(desk,"Secret");
            drawerHome=drawer.localPosition;
            stations.Add(new Spot(Station.MengDesk,desk.position,"measure",2.18f));
            stations.Add(new Spot(Station.StudySeat,Origin+V(-10.719f,4,.043f),"studyseat",1.62f));
        }

        internal void SyncChamber(bool reset=false)
        {
            var plan=g.State.keep.chamber;
            if(reset)previousOwner=-1;
            if(!reset && layout==plan.revision)return;
            layout=plan.revision;
            for(int i=0;i<Count;i++)
            {
                var p=plan.Get(i);
                furniture[i].SetPositionAndRotation(p.Center.Up(424),Quaternion.Euler(0,p.yaw,0));
            }
            if(reset)seabox=coats=0;
            Physics.SyncTransforms();
        }

        static void FootBoard(Transform parent,Vector3 p,float yaw,float half,float depth)
        {
            var wood=new Carving();
            WharfArt.BootRest(wood,0,half,depth);
            var board=Bake(wood,parent,"Foot rail");
            board.localPosition=p;
            board.localRotation=Quaternion.Euler(0,yaw,0);
        }

        void DiningChair(int side,float z)
        {
            var chair=Art.Model("Hearth/LampChair",inside);
            chair.localPosition=V(8.09f+side*1.226f,0,z);
            chair.localRotation=Quaternion.Euler(0,-90*side,0);
            Solid(chair,V(0,.238f,0),.572f,.479f,.549f);
            Solid(chair,V(0,.824f,-.217f),.575f,.717f,.104f);
            FootBoard(chair,default,0,.269f,.337f);
            stations.Add(new Spot(Station.Chair,chair.position,"chair",1.345f,side));
        }

        void SeaScale(Transform stand)
        {
            var c=new Carving();
            var dye=Carving.Color(0x48bdeb,Carving.Glow);
            var jewel=new Carving();
            for(int side=-1;side<=1;side+=2)
            {
                var at=V(side*.559f,1.061f,0);
                c.Tube(at-V(0,.36f,0),at+V(0,.36f,0),.013f,BrassEdge,8);
                for(int i=-3;i<=3;i++)
                {
                    float length=i==0?.042f:.021f;
                    c.Tube(at+V(0,.116f*i,-length),at+V(0,.116f*i,length),.007f,BrassEdge,7);
                }
                jewel.Tube(at-V(0,.034f,0),at+V(0,.034f,0),.047f,dye,12);
                jewel.Ring(at,.047f,.005f,BrassEdge,false,12);
            }
            Bake(c,stand,"Water gauge");
            blueBead=Bake(jewel,stand,"Two blue floats");
        }

        bool NearPanel(int slot,float limit,out bool obstructed)
        {
            bool inReach=false;
            obstructed=false;
            var p=g.State.keep.chamber.Get(slot);
            foreach(var h in g.State.players)
            {
                if(!h.active || Abs(h.pos.y-424)>.62f)continue;
                var local=p.Local(h.pos.Flat());
                if(local.y<.37f || local.sqrMagnitude>limit*limit)continue;
                inReach=true;
                if(Abs(local.x)<.931f && local.y<1.177f)obstructed=true;
            }
            return inReach;
        }

        void LampRoom(float dt,float t)
        {
            var k=g.State.keep;
            nightLight.intensity=MoveTowards(nightLight.intensity,k.lampOff?0:5.12f+.139f*Sin(9*t),dt*11);
            bool open=NearPanel(6,1.967f,out var blocked) && !blocked;
            coats=MoveTowards(coats,open?1:0,dt*(blocked?9.2f:2.15f));
            float angle=SmoothStep(0,79,coats);
            wardrobeL.localRotation=Quaternion.Euler(0,angle,0);
            wardrobeR.localRotation=Quaternion.Euler(0,-angle,0);
            seabox=MoveTowards(seabox,NearPanel(7,1.47f,out _)?1:0,dt*2.35f);
            seaLid.localRotation=Quaternion.Euler(SmoothStep(0,-64,seabox),0,0);
            worldBall.localRotation=Quaternion.Euler(0,t*4.2f,0);
            blueBead.localPosition=Vector3.up*(.34f*Clamp(g.Tides.Ocean/TideGrid.High,-1,1));
            pocket=MoveTowards(pocket,k.nightBox?1:0,dt*1.873f);
            mirrorBox.localRotation=Quaternion.Euler(SmoothStep(0,-103,pocket),0,0);
            mirrorPane.localRotation=Quaternion.Euler(7*Sin(pocket*PI)-4*pocket,0,0);
            if(secondFlame.gameObject.activeSelf!=k.under.delivered)secondFlame.gameObject.SetActive(k.under.delivered);
            secret=MoveTowards(secret,k.readLog?1:0,dt*1.92f);
            drawer.localPosition=drawerHome+Vector3.forward*SmoothStep(0,.315f,secret);
        }

        Spot RoomNear(Hunter h)
        {
            var plan=g.State.keep.chamber;
            int slot=-1;
            float best=1.544f;
            for(int i=0;i<Count;i++)
            {
                var p=plan.Get(i);
                var local=p.Local(h.pos.Flat());
                if(i>=3 && i!=8 && local.y<-.125f)continue;
                float gap=Footprint.BoxDistance(local,Pieces[i].half);
                if(i==0)gap-=.075f;
                if(best<=gap)continue;
                best=gap;slot=i;
            }
            return slot<0?default:new Spot(actions[slot],plan.Get(slot).Center.Up(424),calls[slot],1.544f,slot);
        }

        internal bool ChestHere(Hunter h)=>Near(h).action==Station.Chest;
    }
}
