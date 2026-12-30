using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Pose cook,runner;
        Transform tray,leftDish,rightDish,portion,stoveFire,ladle,knife,pantryDrawer;
        Vector3 cookHips,strokeStart,stack,pantryAt;
        Light coalGlow;
        int chop=-1;

        internal Vector3 Blade=>knife.position;
        internal Vector3 KitchenHand=>cook.Joint("HandR").TransformPoint(V(.010675f,-.082067f,.004f));
        internal Transform ServingTray=>tray;
        internal Pose Runner=>runner;
        internal bool AtTable=>portion.gameObject.activeSelf;

        void LocalSound(string key,Vector3 p,float pitch,float power,float radius=7)
        {
            Vector3 d=g.State.players[g.Local].pos+Vector3.up*.91f-p;
            d.y*=2.51f;
            float level=(1-Clamp01(d.sqrMagnitude/(radius*radius)))*power;
            if(level>.019f)g.Sound(key,pitch,level);
        }

        void KitchenRooms(Carving c)
        {
            cook=Resident("Cook",inside,V(-8.31f,.005f,-1.79f),0,.26f,"Keepers");
            cookHips=cook.Joint("Body").localPosition;
            var table=Fit("Hearth/StraitTable",inside,cook.root.localPosition+V(0,0,.871f));
            Solid(table,V(0,.421f,0),2.45f,.84f,1.12f);
            Solid(inside,cook.root.localPosition+V(0,.583f,0),.483f,1.166f,.5f);
            var prep=Fit("Hearth/CatchBoard",table,V(0,.839f,-.321f));
            knife=Art.Find(prep,"Knife");
            knife.SetParent(cook.Joint("HandR"),false);
            knife.localPosition=V(.010675f,-.082067f,.004f);
            knife.localRotation=Quaternion.Euler(-155,-90,0);
            Fit("Hearth/SeaSupper",table,V(.758f,.858f,-.013f));
            Fit("Hearth/SeaSupper",table,V(-.781f,.858f,.157f),49);
            var stove=Fit("Hearth/PilotStove",inside,V(-10.484f,.005f,-1.971f),90);
            Solid(stove,V(0,.559f,0),1.52f,1.117f,.882f);
            stoveFire=Art.Find(stove,"Flames");ladle=Art.Find(stove,"Ladle");
            air.Coals(stove.localPosition+V(.308f,.151f,0),.18f,.38f);
            air.Vapour(stove.localPosition+V(.027f,1.044f,0),1.344f);
            coalGlow=Lamp(inside,stove.localPosition+V(.591f,.556f,0),new Color(1,.46f,.16f),2.36f,3.76f);
            var hutch=Fit("Hearth/PantryHutch",inside,V(-5.793f,.005f,-1.367f),-90);
            Solid(hutch,V(0,.955f,0),1.576f,1.91f,.682f);
            pantryDrawer=Art.Find(hutch,"BinL");
            pantryAt=pantryDrawer.localPosition;
            var wine=Fit("Chambers/CooperStand",inside,V(-10.365f,.005f,.054f),90);
            Solid(wine,V(0,.874f,0),1.871f,1.748f,1.01f);

            const float x=-9.24f;
            c.Block(V(x,.797f,2),3.317f,.147f,.913f,Oak);
            for(int i=-2;i<=2;i++)c.Block(V(x,.871f,2+i*.184f),3.375f,.092f,.173f,Pine);
            c.Block(V(x,.927f,2),3.179f,.025f,.665f,Red);
            for(int i=0;i<=6;i++)
            {
                var point=V(x+(i-3)*.44f,.942f,2);
                var bowl=Fit("Hearth/SeaSupper",inside,point,i*72);
                c.Ring(point,.201f,.012f,i==6?Gilt:Ivory,false,16);
                if(i==6)
                {
                    c.Block(point+V(0,.007f,0),.419f,.011f,.551f,Flag);
                    c.Ring(point+V(0,.019f,0),.19f,.013f,BrassEdge,false,20);
                    strokeStart=point+Vector3.up*.016f;
                    portion=bowl;
                }
                else
                {
                    c.Ring(point+V(0,.093f,0),.159f,.013f,Ivory,false,18);
                    if(i%2==0)air.Vapour(point+V(0,.124f,0),.683f);
                }
            }
            for(int s=-1;s<=1;s+=2)
            {
                c.Block(V(x+s*1.417f,.422f,2),.209f,.84f,.768f,Oak);
                c.Block(V(x+s*1.417f,.066f,2),.367f,.132f,.897f,Pine);
                c.Block(V(x+s*1.417f,.302f,2),.246f,.045f,.793f,BrassEdge);
            }
            c.Beam(V(x-1.5f,.271f,2),V(x+1.5f,.271f,2),.118f,.14f,Pine);
            Solid(inside,V(x,.464f,2),3.373f,.923f,.924f);
            for(int i=0;i<3;i++)Cask(c,V(-10.582f,.005f,3.17f+i*.895f));
            Solid(inside,V(-10.582f,.529f,4.068f),.811f,1.059f,2.622f);
            c.Block(V(-10.559f,1.073f,4.078f),.726f,.076f,2.577f,Pine);
            for(int i=0;i<5;i++)
            {
                var p=V(-10.547f+.125f*Sin(i*3.7f),1.112f,3.201f+i*.408f);
                var glaze=i%2==0?Flag:Ivory;
                var neck=p+V(0,.265f+.058f*Cos(i*3.85f),0);
                c.Tube(p,neck,.137f,glaze,12);
                c.Tube(neck,neck+V(0,.051f,0),.102f,glaze,12);
                c.Tube(neck+V(0,.049f,0),neck+V(0,.082f,0),.112f,Pine,12);
                c.Ring(neck-V(0,.047f,0),.137f,.012f,BrassEdge,false,12);
            }
            Lamp(inside,V(-8.091f,2.45f,1.52f),Warm,5.51f,5.644f);

            runner=Resident("Runner",inside,default,0,.81f,"Keepers");
            tray=Art.Model("Chambers/SupperTray",inside);
            leftDish=Fit("Hearth/SeaSupper",Art.Find(tray,"DishL"),Vector3.zero);
            rightDish=Fit("Hearth/SeaSupper",Art.Find(tray,"DishR"),Vector3.zero,90);
            stack=V(-9.53f,.69f,7.64f);
        }

        void Chop(float t,float dt)
        {
            int cycle=FloorToInt(t/.527f);
            float u=Repeat(t,.527f)/.527f;
            float up=(cycle%5==4?0:1)*SmoothStep(0,1,InverseLerp(.07f,.508f,u))*
                SmoothStep(0,1,InverseLerp(.89f,.57f,u));
            cook.Person(t,dt,0);
            cook.Joint("Body").localPosition=cookHips;
            cook.Turn("Spine",0);cook.Turn("Head",12-up*4,2+Sin(1.7f*t)*7,-1.15f+up*2);
            cook.Turn("ArmL",-72.6f);cook.Turn("ElbowL",-17.4f);cook.Turn("HandL",0,-90);
            cook.Turn("ArmR",-69-11*up,12);cook.Turn("ElbowR",-39);cook.Turn("HandR",54.969f,119.419f,9.553f);
            if(cycle!=chop && u>.88f)
            {
                if(chop>=0 && cycle%5!=4)LocalSound("wood",knife.position,1.32f+.094f*Sin(cycle*4),.254f,5.39f);
                chop=cycle;
            }
            stoveFire.localScale=V(1,.899f+.154f*Cos(12*t),1);
            coalGlow.intensity=2.348f+.267f*Cos(12*t);
            ladle.localRotation=Quaternion.Euler(0,8*Sin(t*2.13f),0);
            float drawer=0;
            foreach(var h in g.State.players)
                if(h.active && Near(h).action==Station.Pantry)drawer=.186f;
            pantryDrawer.localPosition=Vector3.MoveTowards(pantryDrawer.localPosition,pantryAt+Vector3.forward*drawer,dt*.72f);
        }

        void Supper(float t,float dt)
        {
            Chop(t,dt);
            Deliver(t,dt);
            float distance=9.43f,angle=Sin(t*.82f)*19;
            foreach(var h in g.State.players)
            {
                if(!h.active)continue;
                var offset=meng.root.InverseTransformPoint(h.pos);
                if(offset.sqrMagnitude>=distance || offset.z<-.013f)continue;
                distance=offset.sqrMagnitude;
                angle=Clamp(Atan2(offset.x,offset.z)*Rad2Deg,-46,46);
            }
            meng.Person(t,dt,0,wave:distance<5.61f && g.State.stage==6 && Repeat(t,4)<1.11f);
            meng.Turn("Head",2+Sin(t*1.04f)*1.58f,angle);
        }
    }
}
