using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    /// <summary>Fitted courses wrap the eroded banks directly below heavy buildings.</summary>
    public sealed class Revetments
    {
        readonly Field map;
        readonly Plan town;
        readonly Carving masonry=new Carving();
        readonly int[] blocks={0x988373,0xa49484,0x796b62,0x968778,0x9c8a74,0x816f5c,0x9c8f84};
        readonly int[] caps={0xc6a780,0xc7ae8c,0xb49773,0xcab697,0xaf9677};
        readonly List<Lot> walls;
        readonly System.Random random;
        float J(float a,float b)=>Lerp(a,b,(float)random.NextDouble());

        public Revetments(Field grid,Town state,Transform owner)
        {
            map=grid; town=state.map;
            random=new System.Random(state.seed*187);
            walls=town.lots.FindAll(o=>o.kind.House());
            foreach(var s in town.strokes)
            {
                if(s.ink!=Ink.Stream || s.points.Length<3)continue;
                Bank(s,1);
                Bank(s,-1);
            }
            if(!masonry.Empty)
            {
                var t=Art.Surface(owner,masonry.Mesh("Bank stonework"),Art.Finish("Enamel"));
                t.gameObject.AddComponent<MeshCollider>().sharedMesh=t.GetComponent<MeshFilter>().sharedMesh;
            }
        }

        void Bank(Stroke s,int side)
        {
            var pts=s.points;
            Vector2 previous=Vector2.positiveInfinity;
            int rows=0;
            Vector2 oldNormal=Vector2.zero;
            for(int i=1;i<pts.Length-1;i++)
            {
                Vector2 tangent=(pts[Min(pts.Length-1,i+4)]-pts[Max(0,i-4)]).normalized;
                Vector2 normal=side*tangent.Side();
                Vector2 center=pts[i];
                float lo=0,hi=s.width*.5f+1.75f;
                if(map.Ground(center+normal*hi)<.45f) {rows=0;continue;}
                for(int k=0;k<7;k++)
                {
                    float m=.5f*(lo+hi);
                    if(map.Ground(center+normal*m)<.04f)lo=m;
                    else hi=m;
                }
                var lip=center+normal*(hi+.084f);
                if(map.OnPath(lip) || map.OnBridge(lip)){rows=0;continue;}
                bool built=false;
                foreach(var house in walls)
                    if(house.Distance(lip)<3.15f){built=true;break;}
                if(!built || map.Ground(lip+normal*.71f)<.39f){rows=0;continue;}
                float dist=Vector2.Distance(previous,lip);
                if(rows>0 && dist<.43f)continue;
                int courses=Clamp(RoundToInt(map.Ground(lip+normal*.62f)/.249f)+1,2,6);
                if(rows>0 && dist<1.45f && Vector2.Dot(normal,oldNormal)>.34f)
                {
                    int count=Min(rows,courses);
                    var mid=(lip+previous)*.5f;
                    var axis=(lip-previous).normalized;
                    if(axis.x*normal.y-axis.y*normal.x<0)axis=-axis;
                    for(int j=0;j<count;j++)
                    {
                        var p=mid+normal*(j*.047f+J(-.008f,.017f));
                        if(j%2==1)p+=axis*.041f;
                        float cap=j==count-1?.068f:0;
                        var tint=cap>0?caps[random.Next(caps.Length)]:blocks[random.Next(blocks.Length)];
                        Ashlar(p.Up(-.141f+j*.249f),axis.Up(0),normal.Up(0),dist+.032f,.57f+cap,.248f,tint);
                    }
                    if(i%3==0)
                    {
                        var foot=mid-normal*.22f;
                        masonry.Cobble(foot.Up(.058f),J(.17f,.356f),J(.11f,.237f),i*42,Carving.Color(0x79766c,Carving.Stone));
                    }
                }
                previous=lip;rows=courses;oldNormal=normal;
            }
        }

        void Ashlar(Vector3 origin,Vector3 axis,Vector3 upBank,float length,float depth,float height,int color)
        {
            float w=length*.5f,r=depth*.5f;
            var dye=Carving.Color(color,Carving.Stone);
            float mark=J(.031f,.066f);
            Vector3[] ring={
                -axis*(w-mark)-upBank*r,axis*(w-mark)-upBank*r,
                axis*w-upBank*(r-mark),axis*w+upBank*(r-mark),
                axis*(w-mark)+upBank*r,-axis*(w-mark)+upBank*r,
                -axis*w+upBank*(r-mark),-axis*w-upBank*(r-mark)
            };
            Vector3[] low=new Vector3[8],rim=new Vector3[8],top=new Vector3[8];
            for(int j=0;j<8;j++)
            {
                low[j]=origin+ring[j]*.948f;
                rim[j]=origin+ring[j]*J(.98f,1.02f)+Vector3.up*(height-J(.025f,.047f));
                top[j]=origin+ring[j]*.904f+Vector3.up*(height+J(-.004f,.006f));
            }
            for(int j=0;j<8;j++)
            {
                int next=(j+1)%8;
                masonry.Quad(low[j],rim[j],rim[next],low[next],dye,.845f);
                masonry.Quad(rim[j],top[j],top[next],rim[next],dye);
                masonry.Triangle(origin+Vector3.up*height,top[next],top[j],dye);
            }
        }
    }
}
