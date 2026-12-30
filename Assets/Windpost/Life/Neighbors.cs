using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class Walker
    {
        public readonly Transform root;
        public readonly Pose pose;
        public readonly Shadow shadow;
        readonly Field field;
        readonly string key;
        public Vector2 at;
        public Vector2[] path=Array.Empty<Vector2>();
        public int index;
        public float pause, speed;
        public bool Moving=>index<path.Length;
        public Vector3 Place=>field.Place(at);
        public bool Visible {get=>root.gameObject.activeSelf;set=>root.gameObject.SetActive(value);}
        public Walker(string key,string model,Transform parent,Field field,Vector2 initial,float scale,float offset)
        {
            this.key=key;
            this.field=field;
            root=Art.Node(key,parent);
            pose=Pose.Spawn(model,root,offset);
            root.localScale=Vector3.one*scale;
            at=field.Nearest(initial);
            root.position=Place;
            shadow=new Shadow(root,model=="Cat"?.296f:.422f,model=="Cat"?.43f:.324f);
        }
        public void Stop(float time)
        {
            path=Array.Empty<Vector2>();
            index=0;
            pause=time;
        }
        public void Reset()
        {
            Stop(.33f);
            if(!field.CanWalk(at))at=field.Nearest(at);
            Visible=field.CanWalk(at);
            root.position=Place;
        }
        public void Face(Vector2 v,float dt)
        {
            if(v.sqrMagnitude>.0001f)
                root.rotation=Quaternion.Slerp(root.rotation,Quaternion.LookRotation(v.Up(0)),1-Exp(-dt*14));
        }
        public bool Travel(Vector2 goal)
        {
            path=field.Route(at,field.Nearest(goal));
            index=path.Length>1 && Vector2.Distance(at,path[0])<.215f?1:0;
            pause=0;
            return Moving;
        }
        public float Advance(float dt,float pace)
        {
            float travel=dt*pace;
            Vector2 before=at;
            while(Moving && travel>.0001f)
            {
                Vector2 next=path[index];
                if(!field.CanWalk(next)){Stop(.7f); break;}
                float d=Vector2.Distance(at,next);
                at=Vector2.MoveTowards(at,next,travel);
                travel-=d;
                if(d<.001f || travel>=0)index++;
            }
            float movement=Vector2.Distance(before,at);
            speed=movement/Max(dt,.0001f);
            Face(at-before,dt);
            Vector3 v=Place;
            root.position=new Vector3(v.x,Lerp(root.position.y,v.y,1-Exp(-dt*26)),v.z);
            shadow.Follow(v,field,root.eulerAngles.y);
            return movement;
        }
        public ResidentMemory Record()
        {
            return new ResidentMemory {key=key,at=at,route=path,next=index,heading=root.eulerAngles.y,pause=pause};
        }
        public void Restore(List<ResidentMemory> memories)
        {
            var state=memories.Find(s=>s.key==key);
            if(state==null || !field.CanWalk(state.at))return;
            at=state.at;
            path=state.route??Array.Empty<Vector2>();
            index=Clamp(state.next,0,path.Length);
            pause=state.pause;
            root.SetPositionAndRotation(Place,Quaternion.Euler(0,state.heading,0));
            shadow.Follow(root.position,field,state.heading);
        }
    }

    public sealed class Neighbors
    {
        public readonly Walker cat;
        readonly Pose sitting, sleeping;
        readonly List<Walker> people=new List<Walker>();
        readonly List<Lot> homes=new List<Lot>(), benches=new List<Lot>();
        readonly List<Vector2> destinations=new List<Vector2>();
        readonly World world;
        readonly System.Random rng;
        Lot perch;
        float leap, purr, curiosity, track, rest;
        bool wasWalking;
        public Vector3 CatPosition=>cat.Visible?cat.root.position:Vector3.positiveInfinity;
        public float Purr=>purr;
        public int Perch=>perch==null?0:perch.id;

        public Neighbors(World world)
        {
            this.world=world;
            rng=new System.Random(world.town.seed+9118);
            var parent=Art.Node("Neighbors",world.root);
            Vector2 p=world.town.spawn;
            cat=new Walker("Orange","Cat",parent,world.field,p+new Vector2(-.29f,.87f),1.04f,0);
            sitting=Pose.Spawn("CatSit",cat.root);
            sleeping=Pose.Spawn("CatNap",cat.root);
            sitting.root.gameObject.SetActive(false);
            sleeping.root.gameObject.SetActive(false);
            string[] models={"Florist","Baker","Keeper"};
            for(int i=0;i<models.Length;i++)
                people.Add(new Walker(models[i],models[i],parent,world.field,new Vector2(4.1f-5*i,.5f+i*2.45f),.954f+.039f*i,2.513f*i));
            Refresh();
            cat.pause=13;
            cat.Restore(world.town.actors);
            var mem=world.town.actors.Find(a=>a.key=="Orange");
            if(mem!=null && mem.seat>0)
            {
                perch=benches.Find(b=>b.id==mem.seat);
                if(perch!=null)leap=1;
            }
            foreach(var actor in people)actor.Restore(world.town.actors);
            world.Changed+=Refresh;
        }

        float Chance(float lo,float hi)=>lo+(float)rng.NextDouble()*(hi-lo);

        void Refresh()
        {
            homes.Clear();
            benches.Clear();
            destinations.Clear();
            foreach(var o in world.town.map.lots)
            {
                if(!world.models.Get(o.id))continue;
                if(o.kind.House())
                {
                    homes.Add(o);
                    destinations.Add(world.field.Nearest(o.Door));
                }
                else if(o.kind==Kind.Bench)
                {
                    benches.Add(o);
                    destinations.Add(world.field.Nearest(o.at+o.Forward));
                }
                else if(o.kind==Kind.Postbox || o.kind==Kind.Well || o.kind==Kind.Dock)
                    destinations.Add(world.field.Nearest(o.at+o.Forward*1.38f));
            }
            foreach(var stroke in world.town.map.strokes)
                if(stroke.ink==Ink.Path && stroke.points.Length>1)
                {
                    destinations.Add(world.field.Nearest(stroke.points[0]));
                    destinations.Add(world.field.Nearest(stroke.points[stroke.points.Length-1]));
                }
            float hold=cat.pause;
            cat.Reset();
            cat.pause=hold;
            perch=null;
            leap=0;
            for(int i=0;i<people.Count;i++)
            {
                var w=people[i];
                bool was=w.Visible;
                w.Reset();
                w.Visible=i<homes.Count && w.Visible;
                if(!was && w.Visible)
                {
                    w.at=world.field.Nearest(homes[i].Door);
                    w.root.position=w.Place;
                }
                w.pause=Chance(.5f,2.8f);
            }
        }

        public void Record(List<ResidentMemory> list)
        {
            var state=cat.Record();
            state.seat=Perch;
            list.Add(state);
            foreach(var person in people)list.Add(person.Record());
        }

        public void Pet()
        {
            cat.Stop(2.3f);
            curiosity=17;
            purr=2.27f;
            world.town.affinity++;
            perch=null;
            leap=0;
        }

        void Wander(Walker w)
        {
            for(int j=0;j<4;j++)
            {
                Vector2 q=destinations.Count!=0 && Chance(0,1)<.82f
                    ?destinations[rng.Next(destinations.Count)]
                    :w.at+new Vector2(Chance(-6,6),Chance(-5,6));
                if((q-w.at).sqrMagnitude<1.7f)continue;
                if(w.Travel(q))return;
            }
            w.Stop(1.4f);
        }

        public void Tick(Player hero,float t,float dt,float night)
        {
            bool visitor=hero.Walking && !hero.Indoors;
            if(cat.Visible) CatLife(hero,t,dt,visitor,night);
            for(int i=0;i<people.Count;i++)
            {
                var w=people[i];
                if(!w.Visible)continue;
                w.pause-=dt;
                bool wave=visitor && (hero.Flat-w.at).sqrMagnitude<5.1f;
                if(wave)
                {
                    w.Face(hero.Flat-w.at,dt);
                    w.speed=0;
                    w.shadow.Follow(w.Place,world.field);
                }
                else
                {
                    if(!w.Moving && w.pause<=0)
                    {
                        if(night>.6f && Chance(0,1)<.75f)
                        {
                            if(!w.Travel(homes[i].Door)) w.Stop(7.9f);
                        }
                        else Wander(w);
                    }
                    w.Advance(dt,1.11f+i*.093f);
                    if(!w.Moving && w.pause<=0)w.Stop(Chance(2.4f,5.6f)+night*7.4f);
                }
                w.pose.Person(t,dt,w.speed,0,0,false,wave);
            }
        }

        void CatLife(Player hero,float time,float dt,bool visit,float night)
        {
            purr=Max(0,purr-dt);
            track-=dt;
            cat.pause-=dt;
            Vector2 delta=hero.Flat-cat.at;
            if(visit && (!wasWalking || curiosity<-30))curiosity=11f+Min(world.town.affinity,10);
            wasWalking=visit;
            if(visit && delta.magnitude<9)curiosity-=dt;
            bool follow=visit && curiosity>0 && delta.magnitude<8+Min(8,world.town.affinity*1.8f);
            if(perch!=null && leap>.001f)
            {
                leap=MoveTowards(leap,follow || cat.pause<=0?0:1,dt*2.93f);
                Vector3 pos=perch.at.Up(perch.altitude+.526f);
                cat.root.position=Vector3.Lerp(cat.Place,pos,leap)+Vector3.up*(.29f*Sin(leap*PI));
                cat.root.rotation=Quaternion.Slerp(cat.root.rotation,Quaternion.Euler(0,perch.yaw+48,0),dt*6);
                cat.shadow.plane.gameObject.SetActive(false);
                if(leap<=.001f){perch=null;cat.pause=.4f;}
                cat.speed=0;
            }
            else
            {
                cat.shadow.plane.gameObject.SetActive(true);
                if(purr>0 || follow && delta.magnitude<.93f)
                {
                    cat.Stop(.38f);
                    cat.Face(delta,dt);
                    perch=null;
                }
                else if(follow && track<=0)
                {
                    Vector2 target=hero.Flat-delta.normalized*.6f;
                    if(cat.Travel(target) && cat.path.Length>delta.magnitude*5.8f+9)cat.Stop(.61f);
                    track=.48f;
                    perch=null;
                }
                else if(!cat.Moving && cat.pause<=0)
                {
                    if(!follow && benches.Count>0 && rng.NextDouble()<.55+night*.35)
                    {
                        var bench=benches[rng.Next(benches.Count)];
                        Vector2 pos=bench.at+bench.Forward*.91f;
                        if(cat.Travel(pos))perch=bench;
                    }
                    else Wander(cat);
                }
                cat.Advance(dt,follow?2.17f:1.42f);
                if(!cat.Moving && perch!=null)
                {
                    leap=.002f;
                    cat.pause=Chance(10,31);
                }
                else if(!cat.Moving && cat.pause<=0)cat.pause=Chance(2,6);
            }
            if(cat.Moving || purr>0)rest=0;else rest+=dt;
            float pet=Field.Smooth(0,.45f,purr);
            Pose current=leap>.84f?sleeping:(rest>1.18f && !cat.Moving && leap==0?sitting:cat.pose);
            cat.pose.root.gameObject.SetActive(current==cat.pose);
            sitting.root.gameObject.SetActive(current==sitting);
            sleeping.root.gameObject.SetActive(current==sleeping);
            current.Cat(time,dt,cat.speed,pet,current==sleeping);
            if(hero.Pat>.001f && visit)
            {
                var head=current.Joint("Head");
                var touch=head.TransformPoint(new Vector3(.007f,.154f,.076f+.062f*Sin(time*8.8f)));
                hero.person.Stroke(touch,hero.Pat);
            }
        }
    }
}
