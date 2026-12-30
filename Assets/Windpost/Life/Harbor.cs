using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class Harbor
    {
        readonly World world;
        readonly Transform ship, flag, skiff, oarA, oarB, seat;
        readonly Light lens;
        readonly Walker guest;
        Lot pier;
        Vector2 at, mooring, harbor, inland;
        float phase, progress, wait;
        public enum Stage { Away, Approach, Disembark, Visit, Return, Board, Sail }
        public Stage stage{get;private set;}
        public bool Open=>pier!=null;
        public Vector3 Boat=>skiff.position;

        public Harbor(World world)
        {
            this.world=world;
            var root=Art.Node("Lake patrol",world.root);
            ship=Art.Model("Harbor/Ferry",root);
            flag=Art.Find(ship,"Flag");
            skiff=Art.Model("Harbor/Skiff",root);
            oarA=Art.Find(skiff,"OarL");
            oarB=Art.Find(skiff,"OarR");
            seat=Art.Find(skiff,"Seat");
            lens=Art.Find(skiff,"Lens").gameObject.AddComponent<Light>();
            lens.type=LightType.Point;
            lens.range=4.3f;
            lens.color=new Color(1,.698f,.372f);
            guest=new Walker("Visitor","Keeper",root,world.field,world.town.spawn,.904f,4.1f);
            Refresh();
            var memory=world.town.actors.Find(m=>m.key=="Visitor");
            if(memory!=null && pier!=null && memory.seat==pier.id)
            {
                guest.Restore(world.town.actors);
                stage=(Stage)memory.stage;
                wait=memory.delay;
                progress=memory.distance;
                phase=memory.elapsed;
            }
            world.Changed+=Refresh;
        }

        public ResidentMemory Record()
        {
            var state=guest.Record();
            state.seat=pier==null?0:pier.id;
            state.stage=(int)stage;
            state.delay=wait;
            state.distance=progress;
            state.elapsed=phase;
            return state;
        }

        void Refresh()
        {
            pier=null;
            guest.Visible=false;
            skiff.gameObject.SetActive(false);
            foreach(var o in world.town.map.lots)
            {
                if(o.kind!=Kind.Dock || !world.models.Get(o.id))continue;
                at=o.at+o.Forward*(o.size.y*.5f-.71f);
                mooring=o.at+o.Forward*(o.size.y*.5f+2.09f);
                float distance=0;
                for(float d=0;d<20;d+=.6f)
                {
                    Vector2 sample=mooring+o.Forward*d;
                    if(world.field.Ground(sample)>-.24f || world.field.OnBridge(sample))break;
                    distance=d;
                }
                if(distance<3.5f)continue;
                pier=o;
                harbor=mooring+o.Forward*distance;
                inland=world.field.Nearest(o.at-o.Forward*(o.size.y*.5f+1.22f));
                break;
            }
            stage=Stage.Away;
            progress=0;
            wait=3.8f;
        }

        void Change(Stage next,float pause=0)
        {
            stage=next;
            wait=pause;
            progress=0;
        }

        public void Tick(float dt,float t,float night)
        {
            phase+=dt;
            float orbit=phase*.028f+3.53f;
            var afloat=new Vector3(Sin(orbit)*32.2f,.014f+.063f*Sin(t*1.97f),Cos(orbit)*29.6f);
            if(world.field.Ground(afloat.Flat())>-.58f)afloat+=afloat.normalized*3.1f;
            ship.SetPositionAndRotation(afloat,Quaternion.Euler(Sin(t*1.55f)*1.7f,orbit*Rad2Deg+90,Cos(t*1.95f)*2.19f));
            if(flag)flag.localRotation=Quaternion.Euler(Sin(t*4.5f)*4,7*Sin(t*3.7f),0);
            if(pier==null)return;
            wait-=dt;
            if(stage==Stage.Away && wait<=0 && night<.8f)Change(Stage.Approach);
            bool show=stage!=Stage.Away;
            guest.Visible=show;
            skiff.gameObject.SetActive(show);
            if(!show)return;
            lens.enabled=night>.22f;
            lens.intensity=night*2.21f;
            bool sailing=stage==Stage.Approach || stage==Stage.Sail;
            float span=Vector2.Distance(harbor,mooring);
            progress=Clamp01(progress+dt*(sailing?1.63f/span:.48f));
            float u=SmoothStep(0,1,progress);
            var side=pier.Forward.Side();
            Vector2 center=stage==Stage.Approach?Vector2.Lerp(harbor,mooring,u):
                stage==Stage.Sail?Vector2.Lerp(mooring,harbor,u):mooring;
            if(sailing)center+=side*(Sin(u*PI)*.91f);
            float dir=pier.yaw+(stage==Stage.Sail?0:180);
            if(stage==Stage.Board)dir=pier.yaw+180+u*180;
            skiff.SetPositionAndRotation(center.Up(.021f+.045f*Sin(t*2.56f)),Quaternion.Euler(1.1f*Sin(t*3),dir,2.29f*Sin(t*1.92f)));
            float move=sailing?1:.08f;
            oarA.localRotation=Quaternion.Euler(0,Sin(t*4.11f)*24*move,Cos(t*4.11f)*9*move);
            oarB.localRotation=Quaternion.Euler(0,-Sin(t*4.11f)*24*move,-Cos(t*4.11f)*9*move);
            Vector3 seated=seat.position-Vector3.up*.454f;
            Vector3 landing=world.field.Place(at);
            guest.shadow.plane.gameObject.SetActive(stage==Stage.Visit || stage==Stage.Return);
            if(sailing)
            {
                guest.root.SetPositionAndRotation(seated,Quaternion.Euler(0,dir,0));
                guest.pose.Person(t,dt,0,1);
                if(progress==1)Change(stage==Stage.Sail?Stage.Away:Stage.Disembark,12);
            }
            else if(stage==Stage.Board || stage==Stage.Disembark)
            {
                float a=stage==Stage.Board?1-u:u;
                guest.root.position=Vector3.Lerp(seated,landing,a)+Vector3.up*Sin(PI*a)*.43f;
                guest.root.rotation=Quaternion.Euler(0,stage==Stage.Board?pier.yaw:dir,0);
                guest.pose.Person(t,dt,1,1-a);
                if(progress==1)
                {
                    if(stage==Stage.Board) Change(Stage.Sail);
                    else
                    {
                        guest.at=world.field.Nearest(at);
                        guest.Travel(inland);
                        Change(Stage.Visit,13);
                    }
                }
            }
            else
            {
                if(stage==Stage.Visit && wait<=0)
                {
                    guest.Travel(at);
                    Change(Stage.Return);
                }
                if(stage==Stage.Return && !guest.Moving) Change(Stage.Board);
                guest.Advance(dt,1.38f);
                guest.pose.Person(t,dt,guest.speed,0,0,false,stage==Stage.Visit && !guest.Moving && wait<3);
            }
        }
    }

    public sealed class Ecology
    {
        readonly World world;
        readonly Transform root;
        readonly Pose[] gulls=new Pose[7];
        readonly List<Pose> fish=new List<Pose>();
        readonly List<Transform> boats=new List<Transform>();
        readonly List<Stroke> streams=new List<Stroke>();
        readonly List<Transform> nests=new List<Transform>();
        int nestDay;
        public int FishCount=>fish.Count;
        public int NestCount=>nests.Count;
        public Ecology(World host)
        {
            world=host;
            root=Art.Node("Wildlife",host.root);
            for(int i=0;i<gulls.Length;i++)gulls[i]=Pose.Spawn("Tern",root,i);
            Refresh();
            host.Changed+=Refresh;
        }

        void Nest()
        {
            nestDay=world.town.day;
            foreach(var t in nests)Art.Remove(t);
            nests.Clear();
            for(int j=world.town.map.lots.Count-1;j>=0 && nests.Count<5;j--)
            {
                var o=world.town.map.lots[j];
                if(!o.kind.Tree() || !world.models.Get(o.id) || nestDay-o.born<2)continue;
                var item=Art.Model("Botany/Nest",root);
                item.position=o.at.Up(o.altitude+o.Scale.y*(o.kind==Kind.Fir?2.42f:2.79f))+o.Forward.Up(0)*.399f;
                nests.Add(item);
            }
        }
        void Refresh()
        {
            Nest();
            streams.Clear();
            foreach(var s in world.town.map.strokes)
                if(s.Water)streams.Add(s);
            int count=Min(25,5+streams.Count*6);
            while(fish.Count<count)
            {
                var pose=Pose.Spawn("Trout",root,0);
                pose.root.localScale=Vector3.one*(.77f+(fish.Count%5)*.114f);
                fish.Add(pose);
            }
            for(int j=0;j<fish.Count;j++)fish[j].root.gameObject.SetActive(j<count);
            while(boats.Count<Min(4,streams.Count)) boats.Add(Art.Model("Harbor/PaperBoat",root));
            for(int j=0;j<boats.Count;j++)boats[j].gameObject.SetActive(j<streams.Count);
        }

        static void WaterPath(Stroke s,float flow,float side,out Vector2 p,out Vector2 tangent)
        {
            var path=s.points;
            if(path.Length<3)
            {
                float h=flow*PI*2;
                var unit=new Vector2(Cos(h),Sin(h));
                tangent=new Vector2(-unit.y,unit.x);
                p=path[0]+unit*(s.width*(.23f+.073f*side));
                return;
            }
            float u=Clamp(flow,0,1)*(path.Length-1);
            int idx=Clamp(FloorToInt(u),0,path.Length-2);
            p=Vector2.Lerp(path[idx],path[idx+1],u-idx);
            tangent=(path[Min(idx+3,path.Length-1)]-path[Max(0,idx-2)]).normalized;
            p+=tangent.Side()*side*s.width*.225f;
        }

        public void Tick(float t,float dt,float night)
        {
            if(nestDay!=world.town.day)Nest();
            for(int i=0;i<gulls.Length;i++)
            {
                float a=t*(.147f+i*.0021f)+i*.741f;
                float r=13+.93f*i;
                var pos=new Vector3(r*Cos(a),10.8f+2*Sin(.62f*t+i)+.31f*i,Sin(a)*r*1.27f);
                float landing=0;
                if(i<nests.Count)
                {
                    landing=Field.Smooth(.58f,.89f,Cos(t*.081f+i*2))+night;
                    pos=Vector3.Lerp(pos,nests[i].position+Vector3.up*.102f,landing);
                }
                var bird=gulls[i];
                bird.Detail(10f);
                Vector3 diff=pos-bird.root.position;
                bird.root.position=pos;
                if(diff.sqrMagnitude>.0001f)bird.root.rotation=Quaternion.Slerp(bird.root.rotation,Quaternion.LookRotation(diff),Min(1,dt*9));
                float flap=(3+Sin(t*9.4f+i)*28)*Clamp01(.42f+Cos(t*1.44f+i))*(1-Clamp01(landing));
                bird.Turn("WingL",0,0,-flap-57*Clamp01(landing));
                bird.Turn("WingR",0,0,flap+57*Clamp01(landing));
            }
            for(int i=0;i<fish.Count;i++)
            {
                var f=fish[i];
                f.Detail(9f);
                if(!f.root.gameObject.activeSelf)continue;
                Vector2 p,dir;
                if(i<5 || streams.Count==0)
                {
                    float a=t*.031f+i*.042f;
                    p=new Vector2(32*Cos(a),30*Sin(a));
                    dir=new Vector2(-Sin(a),Cos(a));
                }
                else
                {
                    var s=streams[(i-5)%streams.Count];
                    float move=Repeat(t*Min(.123f,3.4f/s.points.Length)+.083f*i,2);
                    WaterPath(s,PingPong(move,1),Cos(i*37+t*1.7f)*.67f,out p,out dir);
                    if(move>1)dir=-dir;
                }
                f.root.position=p.Up(-.269f+.079f*Sin(t*1.81f+i));
                if(dir.sqrMagnitude>.001f)f.root.rotation=Quaternion.Slerp(f.root.rotation,Quaternion.LookRotation(dir.Up(0)),1-Exp(-dt*9));
                f.Turn("Tail",0,Sin(t*11.7f+i)*17);
                f.Turn("FinL",0,0,Sin(t*6)*14);
                f.Turn("FinR",0,0,-Sin(t*6)*14);
            }
            for(int i=0;i<Min(streams.Count,boats.Count);i++)
            {
                var s=streams[i];
                WaterPath(s,Repeat(.14f+.137f*i+t*Min(.063f,1.77f/s.points.Length),1),.38f*Sin(t*.72f),out var p,out var v);
                var boat=boats[i];
                boat.position=p.Up(.018f+.028f*Sin(t*2.88f));
                if(v.sqrMagnitude>.001f)boat.rotation=Quaternion.LookRotation(v.Up(0))*Quaternion.Euler(2*Cos(t*2),0,7*Sin(t*1.82f));
            }
        }
    }
}
