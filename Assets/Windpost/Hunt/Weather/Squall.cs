using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // The incoming ray and its impact share a quad. No rigid bodies, colliders,
    // per-drop objects or scene-wide weather grid are needed.
    internal sealed class Squall : IDisposable
    {
        const int Count=2560,Vertices=Count*4;
        static readonly int TradeWind=Shader.PropertyToID("_HuntWind");
        readonly HuntGame game;
        readonly System.Random rng=new System.Random(927);
        readonly int solids=~((1<<4)|(1<<8));
        readonly Vector3[] impact=new Vector3[Vertices],normals=new Vector3[Vertices];
        readonly Vector4[] life=new Vector4[Vertices];
        readonly Vector2[] drift=new Vector2[Vertices];
        readonly Mesh mesh;
        readonly Material ink;
        readonly Transform root;
        int cursor;
        float issued,ending,last=-1;
        public float Intensity {get;private set;}
        public float Moisture {get;private set;}
        public Vector2 Wind {get;private set;}
        public int Stone {get;private set;}
        public int Soil {get;private set;}
        public int Boards {get;private set;}
        public int Tidal {get;private set;}
        public int Spawned=>Stone+Soil+Boards+Tidal;
        public bool Visible=>root.gameObject.activeSelf;
        public bool Roof {get;private set;}
        bool aloft;

        public Squall(HuntGame host)
        {
            game=host;
            mesh=new Mesh{name="Spindrift"};
            mesh.MarkDynamic();
            var corners=new Vector2[Vertices];
            var triangles=new int[Count*6];
            for(int k=0;k<Count;k++)
            {
                int i=k*4,j=k*6;
                corners[i]=new Vector2(-1,-1);corners[i+1]=new Vector2(-1,1);
                corners[i+2]=new Vector2(1,-1);corners[i+3]=new Vector2(1,1);
                triangles[j]=i;triangles[j+1]=i+1;triangles[j+2]=i+2;
                triangles[j+3]=i+2;triangles[j+4]=i+1;triangles[j+5]=i+3;
            }
            mesh.vertices=impact;mesh.uv=corners;mesh.normals=normals;mesh.SetUVs(1,life);mesh.uv3=drift;
            mesh.triangles=triangles;
            mesh.bounds=new Bounds(Vector3.up*9,new Vector3(310,76,310));
            ink=new Material(Resources.Load<Shader>("Squall"));
            root=Art.Surface(host.Root,mesh,ink,false);
            root.gameObject.layer=8;
            root.gameObject.SetActive(false);
        }

        public void Update(float t,bool inside,bool storm=false)
        {
            float cycle=Repeat(t,340);
            float fall=Min(InverseLerp(292,301,cycle),InverseLerp(340,331,cycle));
            float band=Field.Smooth(.038f,.481f,game.Tides.StormPower);
            Intensity=Max(band,SmoothStep(0,1,fall));
            float damp=cycle<79 && t>79?1-SmoothStep(0,1,cycle/79):SmoothStep(0,1,InverseLerp(292,314,cycle));
            var watch=game.State.tide.storm;
            float stain=watch.serial>0 && !watch.Active && !watch.Diverted?
                InverseLerp(StormWatch.Rest-58*StormWatch.Hz,StormWatch.Rest,watch.rest):0;
            Moisture=Max(damp,Max(Clamp01(band*1.38f),stain));
            if(game.DirectorRain>=0 || game.OpeningRain)
            {
                Intensity=game.OpeningRain?.78f:game.DirectorRain;
                Moisture=Intensity;
            }
            float a=.51f*Sin(t*.041f)+.31f*Sin(t*.087f)-.68f+.55f*Sin(t*.015f);
            float gust=Max(.37f,.88f+.19f*Sin(t*.83f)+.14f*Cos(t*1.67f))*(1+.63f*Intensity);
            Wind=Vector2.Lerp(new Vector2(Cos(a),Sin(a))*gust,new Vector2(-.36f,-.933f)*1.49f*gust,band);
            Shader.SetGlobalVector(TradeWind,new Vector4(Wind.x,Wind.y,inside?0:Moisture,1));
            var pilot=game.State.players[game.Local];
            bool deck=!inside && pilot.pos.y>100 && pilot.rest!=Resting.Scope;
            bool drench=!inside && Intensity>.008f && (game.Running || game.OpeningRain);
            float dt=Clamp(t-last,0,.084f);
            if(last>t || t-last>1.52f || inside || aloft!=deck)
            {
                if(Visible)
                {
                    Array.Clear(life,0,life.Length);
                    mesh.SetUVs(1,life);
                }
                ending=issued=0;
            }
            if(aloft!=deck)
            {
                aloft=deck;
                mesh.bounds=new Bounds(Vector3.up*(aloft?432:9),new Vector3(310,76,310));
            }
            last=t;
            bool on=!inside && (drench || t<ending);
            if(Visible!=on)root.gameObject.SetActive(on);
            if(!drench){Roof=false;return;}
            Vector3 shoulder=pilot.rest==Resting.Scope?game.Keep.ScopeQuay:pilot.pos+Vector3.up*1.3f;
            if(game.DirectorFlying || game.OpeningRain)shoulder=game.Eye.transform.position;
            Roof=Physics.Raycast(shoulder,Vector3.up,22,solids,QueryTriggerInteraction.Ignore);
            issued+=dt*Intensity*(storm?2050:1680);
            int count=FloorToInt(issued);
            if(count<=0)return;
            issued-=count;
            var forward=game.Eye.transform.forward.Flat().normalized;
            var focus=shoulder.Flat()+forward*3;
            for(int k=0;k<count;k++)Sample(focus,t-k*dt/count);
            ending=t+1.51f;
            mesh.SetVertices(impact,0,Vertices,UnityEngine.Rendering.MeshUpdateFlags.DontRecalculateBounds);
            mesh.SetNormals(normals);
            mesh.SetUVs(1,life);
            mesh.SetUVs(2,drift);
        }

        float Random()=>(float)rng.NextDouble();

        void Sample(Vector2 at,float t)
        {
            float phase=Random()*PI*2;
            float r=2+14*Pow(Random(),.72f);
            Vector2 center=at+new Vector2(Cos(phase),Sin(phase))*r;
            var field=game.World.field;
            float bed=aloft?428.694f:field.Ground(center);
            float water=aloft?-24:game.Tides.Level(center);
            float floor=Max(bed,water);
            float choice=Random();
            var velocity=(Wind*((3.2f+.94f*choice))).Up(-16.2f-4.16f*choice);
            float span=Clamp(((aloft?445:19)-floor)/-velocity.y,.19f,1.125f);
            var point=center.Up(floor);
            var normal=Vector3.up;
            float kind;
            Vector3 start=point-velocity*span;
            if(Physics.Raycast(start,velocity,out var hit,span*velocity.magnitude+.038f,solids&~(1<<12),QueryTriggerInteraction.Ignore)
                && hit.point.y>floor+.029f)
            {
                point=hit.point;
                normal=hit.normal;
                var w=hit.collider.GetComponentInParent<PlotAnchor>()?.Art?.source;
                if(aloft || w!=null && (w.Marina || w.type==Works.OakFloor || w.type==Works.Drawbridge ||
                   w.type==Works.CausewayBeam || w.type==Works.Walk || w.type==Works.Gable))
                {kind=2;Boards++;}
                else {kind=1;Stone++;}
                span=hit.distance/velocity.magnitude;
            }
            else if(water>bed+.017f){kind=3;Tidal++;}
            else if(field.OnPath(center)){kind=1;Stone++;}
            else {kind=0;Soil++;}
            Vector4 timing=new Vector4(t+span,kind,choice,span);
            for(int j=0;j<4;j++)
            {
                int index=cursor*4+j;
                impact[index]=point;
                normals[index]=normal;
                life[index]=timing;
                drift[index]=velocity.Flat();
            }
            cursor=(cursor+1)%Count;
        }

        public void Dispose()
        {
            Shader.SetGlobalVector(TradeWind,Vector4.zero);
            UnityEngine.Object.Destroy(ink);
        }
    }
}
