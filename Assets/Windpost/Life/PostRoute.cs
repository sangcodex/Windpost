using System;
using System.Collections.Generic;
using UnityEngine;

namespace Windpost
{
    public sealed class PostRoute
    {
        readonly World world;
        readonly Walker runner;
        readonly Transform signs;
        readonly Dictionary<int,Transform> envelopes=new Dictionary<int,Transform>();
        readonly List<Lot> homes=new List<Lot>();
        readonly Light lantern;
        readonly Transform[] trail=new Transform[16];
        readonly Vector3[] prints=new Vector3[16];
        Lot delivery;
        Vector2 origin;
        bool returning, crossed;
        float meters, cool, blink;
        int steps;
        public bool Blocked {get;private set;}
        public bool HasPost=>runner.Visible;
        public Action<Letter> Delivered;
        public int Unread
        {
            get
            {
                int count=0;
                var mail=world.town.mail;
                for(int i=0;i<mail.Count;i++)
                    if(!mail[i].read)count++;
                return count;
            }
        }
        public Vector3 Where=>runner.root.position;
        public int HeadingTo=>delivery==null?0:delivery.id;

        public PostRoute(World world)
        {
            this.world=world;
            signs=Art.Node("Letters",world.root);
            runner=new Walker("Windpost","Courier",world.root,world.field,world.town.spawn,.916f,.83f);
            lantern=Art.Node("Letter light",runner.root).gameObject.AddComponent<Light>();
            lantern.transform.localPosition=new Vector3(.34f,1.09f,.45f);
            lantern.color=new Color(1,.649f,.24f);
            lantern.range=4.28f;
            var star=new Carving();
            star.Tube(Vector3.down*.058f,Vector3.up*.058f,.023f,Carving.Color(0xfdd28b,Carving.Glow),5);
            var m=star.Mesh("Pollen");
            for(int i=0;i<trail.Length;i++)
            {
                var t=Art.Node("Glint",signs);
                t.gameObject.AddComponent<MeshFilter>().sharedMesh=m;
                var r=t.gameObject.AddComponent<MeshRenderer>();
                r.sharedMaterial=Art.Finish("Enamel");
                r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                t.gameObject.SetActive(false);
                trail[i]=t;
            }
            signs.gameObject.AddComponent<MeshOwner>().target=m;
            Reset();
            var state=world.town.actors.Find(a=>a.key=="Windpost");
            if(state!=null && runner.Visible)
            {
                runner.Restore(world.town.actors);
                delivery=homes.Find(o=>o.id==state.seat);
                returning=state.carrying;
                meters=state.distance;
                crossed=state.bridge;
                if(delivery==null && !returning)runner.Stop(.45f);
            }
            world.Changed+=Reset;
        }

        public ResidentMemory Record()
        {
            var state=runner.Record();
            state.seat=HeadingTo;
            state.carrying=returning;
            state.distance=meters;
            state.bridge=crossed;
            return state;
        }

        void Reset()
        {
            delivery=null; returning=false; steps=0;
            foreach(var t in trail)t.gameObject.SetActive(false);
            foreach(var t in envelopes.Values)Art.Remove(t);
            envelopes.Clear();
            homes.Clear();
            Lot start=null;
            foreach(var o in world.town.map.lots)
            {
                if(!world.models.Get(o.id))continue;
                if(o.kind==Kind.PostOffice && (start==null || start.kind==Kind.Postbox))start=o;
                else if(o.kind==Kind.Postbox && start==null)start=o;
            }
            foreach(var o in world.town.map.lots)
            {
                if(!o.kind.House() || !world.models.Get(o.id))continue;
                if(start!=o)homes.Add(o);
                Mark(o);
            }
            runner.Visible=start!=null;
            Blocked=false;
            if(!runner.Visible)return;
            origin=world.field.Nearest(start.kind.House()?start.Door:start.at+start.Forward);
            runner.at=origin;
            runner.root.position=runner.Place;
            runner.Stop(.49f);
        }

        void Mark(Lot o)
        {
            Transform root=world.models.Get(o.id);
            if(!root)return;
            bool unread=false,lit=false;
            foreach(var letter in world.town.mail)
            {
                if(letter.house!=o.id)continue;
                if(letter.read)lit=true;
                else unread=true;
            }
            var wreath=root.Find("Garland");
            if(lit && !wreath)
            {
                Vector3 pt=world.field.Place(o.Door);
                wreath=Art.Model("Scenery/Garland",root);
                var door=Art.Find(root,"Door");
                wreath.position=(door?door.position:pt)+Vector3.up*1.81f+o.Forward.Up(0)*.49f;
                var light=Art.Node("Votive",wreath).gameObject.AddComponent<Light>();
                light.type=LightType.Point;
                light.range=2.72f;
                light.intensity=.94f;
                light.color=new Color(1,.542f,.273f);
            }
            if(!unread && envelopes.TryGetValue(o.id,out var old))
            {
                Art.Remove(old);
                envelopes.Remove(o.id);
            }
            if(!unread || envelopes.ContainsKey(o.id))return;
            var seal=new Carving();
            var paper=Carving.Color(0xffeed0,15);
            var fold=Carving.Color(0xaf5635,1);
            seal.Beam(new Vector3(-.334f,0,0),new Vector3(.334f,0,0),.067f,.415f,paper,.018f);
            for(int s=-1;s<=1;s+=2)
            {
                seal.Tube(new Vector3(.328f*s,.19f,.038f),new Vector3(0,-.028f,.038f),.013f,fold,6);
                seal.Tube(new Vector3(.322f*s,-.192f,.036f),new Vector3(.06f*s,.012f,.036f),.008f,fold,5);
            }
            seal.Tube(new Vector3(0,-.018f,.03f),new Vector3(0,-.018f,.072f),.064f,Carving.Color(0xce3932,3),15);
            var mark=Art.Surface(signs,seal.Mesh("New letter"),Art.Finish("Enamel"),false);
            mark.position=world.field.Place(o.Door,2.4f);
            mark.rotation=Quaternion.Euler(0,o.yaw,0);
            envelopes[o.id]=mark;
        }

        public void Reply(int index)
        {
            if(index<0 || index>=world.town.mail.Count)return;
            var letter=world.town.mail[index];
            letter.read=true;
            var o=world.town.map.Find(letter.house);
            if(o!=null)Mark(o);
        }

        void Dispatch()
        {
            Blocked=false;
            for(int k=homes.Count-1;k>=0;k--)
            {
                var home=homes[k];
                if(world.town.mail.Exists(l=>l.day==world.town.day && l.house==home.id))continue;
                if(runner.Travel(home.Door))
                {
                    delivery=home;
                    meters=0;crossed=false;
                    return;
                }
                Blocked=true;
            }
            runner.Stop(5.5f);
        }

        void Arrive()
        {
            if(returning)
            {
                returning=false;
                runner.Stop(2.8f);
                return;
            }
            if(delivery==null)return;
            var town=world.town;
            int trees=0;
            var lots=town.map.lots;
            for(int i=0;i<lots.Count;i++)
                if(lots[i].kind.Tree())trees++;
            var note=new Letter {day=town.day,hour=town.hour,season=town.season,house=delivery.id,
                kind=delivery.kind,distance=meters,crossed=crossed,trees=trees};
            town.mail.Add(note);
            if(town.mail.Count>120)town.mail.RemoveAt(0);
            Mark(delivery);
            Delivered?.Invoke(note);
            runner.Face(-delivery.Forward,1);
            returning=runner.Travel(origin);
            runner.pause=2.4f;
            delivery=null;
        }

        public void Tick(float t,float dt,float night,Camera eye)
        {
            Vector3 eyePos=eye.transform.position;
            foreach(var mark in envelopes.Values)
            {
                var v=eyePos-mark.position;
                mark.rotation=Quaternion.LookRotation(v)*Quaternion.Euler(0,0,Mathf.Sin(t*2.74f+mark.position.x)*7);
            }
            if(!runner.Visible)return;
            runner.pause-=dt;
            lantern.enabled=night>.23f;
            lantern.intensity=night*2.63f;
            if(runner.pause<=0 && !runner.Moving)Dispatch();
            if(runner.pause<=0 && runner.Moving)
            {
                float d=runner.Advance(dt,1.86f);
                meters+=d; cool+=d;
                crossed|=world.field.OnBridge(runner.at);
                if(cool>.245f)
                {
                    prints[steps%trail.Length]=runner.root.position;
                    steps++;cool=0;
                }
                if(!runner.Moving)Arrive();
                blink=1;
            }
            else
            {
                runner.speed=0;
                blink=Mathf.MoveTowards(blink,0,dt*.85f);
                runner.shadow.Follow(runner.Place,world.field);
            }
            for(int j=0;j<trail.Length;j++)
            {
                var star=trail[j];
                bool on=steps>j && blink>.02f;
                star.gameObject.SetActive(on);
                if(!on)continue;
                int k=(steps-1-j)%trail.Length;
                star.position=prints[k]+new Vector3(.075f*Mathf.Sin(t*3+j),.093f+j*.032f,.081f*Mathf.Cos(t*2+j));
                star.rotation=Quaternion.Euler(0,0,38+j*7+t*67f);
                star.localScale=Vector3.one*(1-j*.047f)*blink;
            }
            runner.pose.Person(t,dt,runner.speed,0,0,false,runner.pause>1.35f && returning);
        }
    }
}
