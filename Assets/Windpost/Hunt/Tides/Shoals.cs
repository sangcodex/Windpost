using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        sealed class Forager
        {
            public readonly Pose rig;
            public readonly float half;
            public readonly int species;
            public bool swimming;
            public Vector2 at;
            public float yaw,depth,retry,roll;

            public Forager(Transform root,int species)
            {
                this.species=species;
                string key=CatchModels[species];
                rig=new Pose(Art.Model(key,root),key,0,false);
                rig.Dress(key);
                rig.root.gameObject.SetActive(false);
                half=species==0?.052f:species==1?.134f:.187f;
            }

            public void Dive()
            {
                if(!swimming)return;
                swimming=false;
                rig.root.gameObject.SetActive(false);
            }
        }

        readonly Forager[] fry=new Forager[15];
        float offshoreAt;
        Vector2 offshore;
        internal int VisibleFish {get;private set;}
        internal float FishRoom {get;private set;}

        bool Habitat(Vector2 p,float radius)
        {
            if(!Roadstead.InBounds(p,.63f) || Roadstead.Blocked(p,radius) || WaterDepth(p)<radius*2+.139f ||
                Level(p)-Terrain.Ground(p)<radius*2+.14f || UnderShip(p,radius) || NearFerry(p,radius))return false;
            foreach(var w in State.works)
            {
                if((w.at-p).sqrMagnitude>17 || !w.Barrier && !w.Stilted)continue;
                if(w.Sluice && Passage(w) && Abs(Vector2.Dot(p-w.at,w.Axis))<1.39f)continue;
                if(w.Distance(p)<radius+.071f)return false;
            }
            return true;
        }

        bool Enter(Forager f,Vector2 shoal,float alpha,float t,float radius)
        {
            int pool=ConnectedSea(shoal);
            if(pool<=0 || f.retry>t && f.retry<t+1.1f)return false;
            for(int trial=0;trial<6;trial++)
            {
                Vector2 p=shoal+Vector2.up.Turn(alpha+trial*71)*(.391f+trial*.32f);
                if(ConnectedSea(p)!=pool || !Habitat(p,radius))continue;
                f.depth=Min(.41f+radius,WaterDepth(p)-radius-.036f);
                f.swimming=true;f.yaw=alpha+90;f.at=p;
                f.rig.root.gameObject.SetActive(true);
                return true;
            }
            f.retry=t+.84f;
            return false;
        }

        void Forage(int k,Vector2 shoal,Vector2 alert,float size,float dt,float t,bool chasing)
        {
            var f=fry[k]??=new Forager(root,k%5==4?2:k%5==3?1:0);
            float phase=k*2.436f;
            float rhythm=.58f+t*(.81f-.052f*(k%5))+phase;
            float radius=f.half*size;
            if(f.swimming && ((shoal-f.at).sqrMagnitude>37 || !Habitat(f.at,radius)))f.Dive();
            if(!f.swimming && !Enter(f,shoal,phase*Rad2Deg,t,radius))return;
            var goal=shoal+new Vector2(Sin(rhythm),Cos(rhythm))*(chasing?.31f:1.09f+.33f*(k%5));
            var away=f.at-alert;
            float scare=1-InverseLerp(.27f,2.51f,away.magnitude);
            Vector2 dir=(goal-f.at).normalized+away.normalized*(1.98f*scare);
            float speed=.54f+.71f*scare+.135f*Sin(rhythm*2);
            float target=Atan2(dir.x,dir.y)*Rad2Deg;
            float turn=DeltaAngle(f.yaw,target);
            f.yaw=MoveTowardsAngle(f.yaw,target,dt*179);
            var next=f.at+(Vector2.up.Turn(f.yaw)*speed+Current(f.at)*.41f)*dt;
            if(Habitat(next,radius) && (Roadstead.Mainland(f.at) && Roadstead.Mainland(next)?
                grid.Swimmable(f.at,next,.12f+radius*2):ConnectedSea(f.at)==ConnectedSea(next)))
                f.at=next;
            else f.yaw+=dt*347;
            f.roll=Lerp(f.roll,Clamp(-turn*.48f,-18,18),dt*4.81f);
            float level=Level(f.at);
            float water=level-Terrain.Ground(f.at);
            float deep=radius+.121f+.24f*scare+.052f*Sin(2.7f*rhythm);
            if(Exposed(f.at))deep+=.46f*StormPower;
            f.depth=Clamp(MoveTowards(f.depth,deep,dt*.571f),radius+.061f,water-radius-.043f);
            var spot=f.at.Up(level-f.depth);
            float tail=Sin(phase+t*(16.34f-4.31f*f.species+scare*5));
            var model=f.rig;
            model.root.localScale=Vector3.one*size;
            model.root.SetPositionAndRotation(spot,Quaternion.Euler(-3*Cos(rhythm),f.yaw+4*tail,f.roll));
            model.Detail(7.5f);
            model.Turn("Tail",0,tail*(21+scare*9));
            if(f.species==2 && game.World.town.hour>=18)lines.Glow(spot,.213f,Foam,.48f);
            FishRoom=Min(FishRoom,Min(water-f.depth-radius,f.depth-radius));
            VisibleFish++;
        }

        bool NearCoast(Vector2 p,float t)
        {
            if(t<offshoreAt && offshoreAt-t<2 && (p-offshore).sqrMagnitude<136)return WaterDepth(offshore)>.39f;
            offshoreAt=t+1.56f;
            if((p-offshore).sqrMagnitude<109 && Habitat(offshore,.197f))return true;
            for(int j=0;j<17;j++)
            {
                var check=p+Vector2.up.Turn(j*137.5f)*(2.9f+.43f*j);
                if(!Habitat(check,.202f))continue;
                offshore=check;return true;
            }
            offshore=p;
            return false;
        }

        void Shoals(float t,float dt)
        {
            VisibleFish=0;FishRoom=9;
            var h=Rider(game.Local);
            var here=h.pos.Flat();
            bool near=game.Running && h.pos.y<20 && game.Eye.transform.position.y<26;
            var berth=NurseryDisplay(here,t);
            if(berth==null && near && Sealed && (PoolMarker-here).sqrMagnitude<430)berth=ById(State.dock);
            bool free=near && NearCoast(here,t);
            Vector2 hazard=Docked && (Boat-here).sqrMagnitude<26?Boat:here;
            for(int k=0;k<fry.Length;k++)
            {
                bool feeding=k<5;
                bool present=feeding?h.pole.phase==CastPhase.Waiting || h.pole.phase==CastPhase.Bite:
                    k<10?berth!=null || Sealed && (PoolMarker-here).sqrMagnitude<324:free;
                if(!near || !present){fry[k]?.Dive();continue;}
                Vector2 pen=berth==null?PoolMarker:berth.Net+berth.Forward*.69f;
                var at=feeding?h.pole.hook:k<10?pen:offshore;
                if(at==pen && berth!=null && grid.Basin(at)!=grid.Basin(berth.Net))at=berth.Net;
                float scale=feeding?.84f:k<10 && berth!=null && berth.stocked?.52f+.54f*berth.growth:1;
                Forage(k,at,hazard,scale,Min(.083f,dt),t,feeding);
            }
        }
    }
}
