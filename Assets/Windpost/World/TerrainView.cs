using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static Windpost.Field;
using static Windpost.Carving;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class TerrainView
    {
        const int ChunkSize=56;
        const int ChunkCount=(N-1)/ChunkSize;
        static readonly int[] ChunkIndices=Indices(ChunkSize);
        readonly Field field;
        readonly Texture2D mask;
        readonly Color32[] pixels=new Color32[Count];
        readonly Tile[] tiles=new Tile[ChunkCount*ChunkCount];
        readonly Transform root;
        Transform roads;

        sealed class Tile
        {
            public readonly Vector3[] p=new Vector3[(ChunkSize+1)*(ChunkSize+1)];
            public readonly Vector3[] n=new Vector3[(ChunkSize+1)*(ChunkSize+1)];
            public Mesh mesh;
            public GameObject host;
            public MeshCollider collider;
            public bool ready;
        }

        public TerrainView(Field map,Transform owner)
        {
            field=map;
            root=Art.Node("Ground and crossings",owner);
            mask=new Texture2D(N,N,TextureFormat.RGBA32,false,true)
                {name="Height, footpaths and contact",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};
            Shader.SetGlobalTexture("_LandMap",mask);
            Shader.SetGlobalFloat("_FieldSpan",Step*N);
            for(int i=0;i<tiles.Length;i++)
            {
                var tile=tiles[i]=new Tile();
                tile.mesh=new Mesh {name=$"Meadow {i%ChunkCount},{i/ChunkCount}"};
                tile.mesh.MarkDynamic();
                Transform o=Art.Surface(root,tile.mesh,Art.Finish("Meadow"));
                tile.host=o.gameObject;
            }
            var lake=Art.Surface(root,Grid(208,362,"Lake and streams"),Art.Finish("Lake"),false);
            lake.gameObject.layer=4;
        }

        public void Bind()=>Shader.SetGlobalTexture("_LandMap",mask);

        public void Dispose()
        {
            if(Application.isPlaying)UnityEngine.Object.Destroy(mask);
            else UnityEngine.Object.DestroyImmediate(mask);
        }

        static int[] Indices(int res)
        {
            int row=res+1;
            var ids=new int[res*res*6];
            int n=0;
            for(int z=0;z<res;z++)
            for(int x=0;x<res;x++)
            {
                int i=z*row+x;
                ids[n++]=i; ids[n++]=i+row; ids[n++]=i+1;
                ids[n++]=i+1; ids[n++]=i+row; ids[n++]=i+row+1;
            }
            return ids;
        }

        static Mesh Grid(int res,float span,string name)
        {
            var p=new Vector3[(res+1)*(res+1)];
            for(int i=0;i<p.Length;i++)
                p[i]=new Vector3(i%(res+1)-res*.5f,0,i/(res+1)-res*.5f)*(span/res);
            var m=new Mesh {name=name,vertices=p,triangles=Indices(res)};
            m.bounds=new Bounds(Vector3.zero,new Vector3(span,3,span));
            return m;
        }

        public void Update(Town town,bool paths=true)
        {
            for(int i=0;i<Count;i++)
            {
                int r=Clamp(RoundToInt((field.bed[i]+4f)*(255f/16f)),0,255);
                pixels[i]=new Color32((byte)r,(byte)(field.paths[i]*255),(byte)(field.contact[i]*255),(byte)(field.finishes[i]*255));
            }
            mask.SetPixels32(pixels);
            mask.Apply(false);
            if(!paths)return;
            for(int c=0;c<tiles.Length;c++)
            {
                var tile=tiles[c];
                bool changed=!tile.ready;
                int start=c%ChunkCount*ChunkSize+c/ChunkCount*ChunkSize*N;
                for(int j=0;j<tile.p.Length;j++)
                {
                    int k=start+j%(ChunkSize+1)+(j/(ChunkSize+1))*N;
                    float y=field.bed[k];
                    Vector3 n=new Vector3(field.bed[Max(0,k-1)]-field.bed[Min(k+1,Count-1)],Step*2,
                        field.bed[Max(0,k-N)]-field.bed[Min(Count-1,k+N)]).normalized;
                    if(!changed && (Abs(tile.p[j].y-y)>.0001f || tile.n[j]!=n))changed=true;
                    tile.p[j]=Pos(k).Up(y);
                    tile.n[j]=n;
                }
                if(!changed)continue;
                tile.mesh.vertices=tile.p;
                tile.mesh.normals=tile.n;
                if(!tile.ready)tile.mesh.triangles=ChunkIndices;
                tile.mesh.RecalculateBounds();
                if(!tile.collider)
                {
                    tile.collider=tile.host.AddComponent<MeshCollider>();
                    tile.collider.cookingOptions=MeshColliderCookingOptions.UseFastMidphase;
                }
                tile.collider.sharedMesh=null;
                tile.collider.sharedMesh=tile.mesh;
                tile.ready=true;
            }
            if(roads)Art.Remove(roads);
            roads=Art.Node("Trails",root);
            var pebbles=new Carving();
            foreach(var road in town.map.strokes)
            {
                if(road.ink!=Ink.Path)continue;
                var rng=new System.Random(road.id+177);
                for(int i=1;i<road.points.Length;i++)
                {
                    var p=road.points[i];
                    var side=(p-road.points[i-1]).normalized.Side();
                    float sign=i%2==0?1:-1;
                    float edge=road.width*(.415f+(float)rng.NextDouble()*.078f);
                    p+=side*(edge*sign);
                    if(field.Ground(p)<.48f || field.OnBridge(p))continue;
                    float r=.05f+(float)rng.NextDouble()*.111f;
                    if(i%5==1 && road.style==1)continue;
                    pebbles.Cobble(field.Place(p,-.013f),r,r*1.55f,SignedAngle(side),Color(i%3==1?0xb49778:i%3==2?0xd7bf99:0xab8b6c,Stone));
                }
            }
            if(!pebbles.Empty)Art.Surface(roads,pebbles.Mesh("Trail edging"),Art.Finish("Enamel"),false);
            foreach(var span in field.spans) MakeBridge(span);
            new Revetments(field,town,roads);
        }

        static float SignedAngle(Vector2 side)=>Atan2(-side.y,side.x)*Rad2Deg;

        static void Pair(Carving wood,Vector3 start,Vector3 end,float width,int tint)
        {
            wood.Beam(start,end,width,width*.88f,Color(tint,Timber),.016f);
        }

        void MakeBridge(Crossing span)
        {
            var frame=Art.Node("Bridge "+span.road.id,roads);
            var wood=new Carving();
            var floor=new Carving();
            var rng=new System.Random(1008+span.road.id);
            var line=span.line;
            float half=span.half;
            var sides=new Vector3[line.Length];
            int panelCount=Max(2,RoundToInt((line.Length-1)/5f));
            int support=-1;
            for(int i=0;i<line.Length;i++)
            {
                Vector3 p=line[i];
                var tangent=(line[Min(i+1,line.Length-1)]-line[Max(i-1,0)]).Flat().normalized;
                Vector3 side=(sides[i]=tangent.Side().Up(0));
                if(i>0)
                {
                    Vector3 previous=line[i-1], facing=sides[i-1];
                    var right=(side+facing).normalized;
                    var mid=(p+previous)*.5f-Vector3.up*.064f;
                    float w=Vector3.Distance(p,previous);
                    float skew=Min(.135f,(side-facing).magnitude*half*.7f);
                    var shade=Color(new[]{0xad7146,0xc18758,0xbc8258,0xb97a50,0xd69a64}[rng.Next(5)],Timber);
                    float fringe=(float)rng.NextDouble()*.046f;
                    wood.Beam(mid-right*(half+.137f+fringe),mid+right*(half+.151f),w-.009f+skew,.131f,shade,.012f);
                    floor.Quad(previous-facing*half,p-side*half,p+side*half,previous+facing*half,shade);
                    for(int u=-1;u<=1;u+=2)
                    {
                        Vector3 q0=previous+facing*half*u, q=p+side*half*u;
                        floor.Quad(q0,q,q+Vector3.up*.91f,q0+Vector3.up*.91f,shade);
                        floor.Quad(q,q0,q0+Vector3.up*.91f,q+Vector3.up*.91f,shade);
                        Pair(wood,q0-Vector3.up*.228f,q-Vector3.up*.228f,.232f,0x683e29);
                        Pair(wood,q0+Vector3.up*.818f,q+Vector3.up*.818f,.129f,0x966240);
                        Pair(wood,q0+Vector3.up*.402f,q+Vector3.up*.402f,.081f,0x855333);
                        Vector3 nail=mid+right*((half-.107f)*u)+Vector3.up*.064f;
                        wood.Tube(nail,nail+Vector3.up*.013f,.017f,Color(0x534035,9),6);
                    }
                }
                int panel=RoundToInt(i*panelCount/(line.Length-1f));
                if(RoundToInt((float)panel*(line.Length-1)/panelCount)!=i || support==i)continue;
                int prev=support;
                support=i;
                for(int u=-1;u<=1;u+=2)
                {
                    Vector3 q=p+side*u*half;
                    var post=Art.Model("Scenery/BridgePost",frame);
                    post.localPosition=q;
                    post.localRotation=Quaternion.LookRotation(side*u);
                    float baseHeight=field.Ground(q.Flat())-.37f;
                    wood.Beam(q-Vector3.up*.091f,new Vector3(q.x,baseHeight,q.z),.178f,.193f,Color(0x58382b,Timber));
                    if(prev>=0)
                    {
                        Vector3 start=line[prev]+sides[prev]*(u*half);
                        Pair(wood,start+Vector3.up*.25f,q-Vector3.up*.232f,.079f,0x785136);
                        Pair(wood,start-Vector3.up*.22f,q+Vector3.up*.261f,.079f,0x79563a);
                        Vector3 beam=(start+q)*.5f-Vector3.up*.252f;
                        wood.Beam(start-Vector3.up*.772f,beam,.104f,.112f,Color(0x573221,Timber));
                        wood.Beam(q-Vector3.up*.777f,beam,.104f,.112f,Color(0x603b28,Timber));
                        if(panel%2==1)
                        {
                            for(int j=0;j<5;j++)
                            {
                                float t=(j+1)/6f;
                                Vector3 knot=Vector3.Lerp(start,q,t)+Vector3.up*(.783f-Sin(t*PI)*.113f);
                                Vector3 knot0=Vector3.Lerp(start,q,t-1/6f)+Vector3.up*(.783f-Sin((t-1/6f)*PI)*.113f);
                                wood.Tube(knot0,knot,.007f,Color(0x48382d,9),5);
                                if(j==4)wood.Tube(knot,q+Vector3.up*.783f,.007f,Color(0x48382d,9),5);
                                if(j%2==0)
                                {
                                    wood.Tube(knot,knot-Vector3.up*.045f,.018f,Color(0xc18741,Brass));
                                    wood.Tube(knot-Vector3.up*.04f,knot-Vector3.up*.117f,.035f,Color(0xffc35e,Glow));
                                }
                            }
                        }
                    }
                }
            }
            var top=Art.Surface(frame,wood.Mesh("Oak and brass"),Art.Finish("Enamel"));
            var collision=floor.Mesh("Deck and rails");
            var col=top.gameObject.AddComponent<MeshCollider>();
            col.sharedMesh=collision;
            var hold=frame.gameObject.AddComponent<MeshOwner>();
            hold.target=collision;
        }
    }
}
