using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    // All warnings, bowstrings, flashes and blade strips share one depth-tested mesh.
    sealed partial class TideGlint
    {
        readonly List<Vector3> points=new List<Vector3>(4096);
        readonly List<Color32> colors=new List<Color32>(4096);
        readonly List<Vector2> aperture=new List<Vector2>(4096);
        readonly List<int> ids=new List<int>(6144);
        readonly Mesh mesh;
        readonly Material ink;
        readonly Transform eye;
        readonly Dust[] shards=new Dust[108];
        int cursor;
        bool empty=true;
        struct Dust
        {
            public Vector3 pos, velocity;
            public Color tone;
            public float life, width;
            public bool dust;
        }

        public TideGlint(Transform parent,Transform eye)
        {
            this.eye=eye;
            ink=new Material(Resources.Load<Shader>("TideGlint"));
            mesh=new Mesh {name="Tidal light"};
            mesh.MarkDynamic();
            Art.Surface(parent,mesh,ink,false);
        }

        public void Dispose()
        {
            Object.Destroy(ink);
        }

        public void Render(float dt)
        {
            Footprints(dt);
            for(int j=0;j<shards.Length;j++)
            {
                ref var s=ref shards[j];
                if(s.life<=0)continue;
                s.velocity.y-=dt*(s.dust?2.4f:8f);
                s.pos+=dt*s.velocity;
                s.life-=dt;
                float weight=Clamp01(s.life/.22f);
                if(s.dust)
                {
                    float radius=s.width*(2.4f-weight);
                    var right=eye.right*radius;
                    var up=eye.up*radius*.71f;
                    Strip(s.pos-right,s.pos+up,s.pos+right,s.pos-up,s.tone,weight*.53f,weight*.19f);
                    continue;
                }
                Line(s.pos,s.pos-s.velocity*(.053f*weight),s.width*weight,s.tone,weight);
            }
            if(!empty || points.Count>0)mesh.Clear();
            empty=points.Count==0;
            if(!empty)
            {
                mesh.SetVertices(points);mesh.SetColors(colors);mesh.SetUVs(0,aperture);mesh.SetTriangles(ids,0);
                points.Clear();colors.Clear();ids.Clear();aperture.Clear();
            }
        }
        public void Burst(Vector3 center,Color tint,int n,float strength,Impact kind=Impact.Steel)
        {
            for(int j=0;j<n;j++)
            {
                ref var s=ref shards[cursor];
                cursor=(cursor+1)%shards.Length;
                s.pos=center;
                s.velocity=(Direction(j*137.5f+cursor*19f)*(.56f+j%4*.53f)+Vector3.up*(.38f+j%5*.72f))*strength;
                s.life=.22f+.036f*(cursor%5);
                s.width=.023f+.007f*(cursor%4);
                s.dust=kind==Impact.Sand;
                if(s.dust){s.velocity.y*=.58f;s.life+=.16f;}
                if(kind==Impact.Water){s.velocity.y+=.87f;s.life+=.11f;}
                if(kind==Impact.Splinter)s.width*=1.58f;
                s.tone=j%4==0?UnityEngine.Color.white:tint;
            }
        }

        void Strip(Vector3 a,Vector3 b,Vector3 c,Vector3 d,Color tint,float near,float far,bool soft=false)
        {
            int j=points.Count;
            points.Add(a); points.Add(b); points.Add(c); points.Add(d);
            aperture.Add(soft?new Vector2(-1,-1):Vector2.zero);
            aperture.Add(soft?new Vector2(-1, 1):Vector2.zero);
            aperture.Add(soft?new Vector2( 1, 1):Vector2.zero);
            aperture.Add(soft?new Vector2( 1,-1):Vector2.zero);
            tint.a=near;colors.Add(tint);colors.Add(tint);
            tint.a=far;colors.Add(tint);colors.Add(tint);
            ids.Add(j);ids.Add(j+1);ids.Add(j+2);ids.Add(j);ids.Add(j+2);ids.Add(j+3);
        }

        public void Line(Vector3 a,Vector3 b,float width,Color tint,float alpha=1)
        {
            var side=Vector3.Cross(b-a,eye.position-a).normalized*(width*.5f);
            Strip(a-side,b-side,b+side,a+side,tint,alpha,alpha);
        }

        public void Glow(Vector3 p,float radius,Color tint,float intensity)
        {
            var x=eye.right*radius;
            var y=eye.up*radius;
            Strip(p-x-y,p-x+y,p+x+y,p+x-y,tint,intensity,intensity,true);
        }

        public void Ring(Vector3 at,float yaw,float angle,float radius,float width,Color tint,float alpha,int count=32)
        {
            float inside=Max(.001f,radius-width);
            var prev=Direction(yaw-angle*.5f);
            for(int j=1;j<=count;j++)
            {
                var next=Direction(yaw+angle*(j/(float)count-.5f));
                Strip(at+prev*radius,at+next*radius,at+next*inside,at+prev*inside,tint,alpha,alpha*.43f);
                prev=next;
            }
        }

        public void Danger(QuayEnemy e,EnemyProfile spec)
        {
            var center=e.pos+Vector3.up*.056f;
            var tint=new Color(1,.103f,.033f);
            float weight=1-e.wind/spec.prepare;
            float reach=e.biting?2:spec.reach;
            Ring(center,e.yaw,120,reach,reach,tint,.17f+.16f*weight);
            Ring(center,e.yaw,120,reach,.073f,tint,.84f);
            Ring(center,e.yaw,120,reach*weight,.046f,Color.white,.91f);
            for(int side=-1;side<=1;side+=2)Line(center,center+Direction(e.yaw+side*60)*reach,.047f,tint,.78f);
        }

    }
}
