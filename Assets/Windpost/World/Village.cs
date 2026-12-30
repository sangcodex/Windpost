using System;
using UnityEngine;
using static Windpost.Kind;

namespace Windpost
{
    public static class Village
    {
        static Vector2 P(float x,float z)=>new Vector2(x,z);
        public static Town New(int seed,int layout,bool settled)
        {
            var t=new Town {seed=seed,layout=layout,starter=settled,season=layout==2?3:0};
            var f=new Field(seed,layout);
            if(settled)
            {
                t.focus=P(.8f,0);
                t.heading=-6; t.elevation=30.0f; t.zoom=60.7f;
                t.Add(PostOffice,6.15f,-5.34f,-12);
                t.Add(Cottage,15.3f,4.54f,-42);
                t.Add(Court,-8.23f,-6.42f,19);
                t.Add(Windmill,-15.2f,3.88f,31);
                t.Add(Cottage,7.94f,-16.53f,-6,2);
                t.Mark(Ink.Stream,3.34f,0,P(-3,-31),P(1.87f,-21),P(-.28f,-13),P(-.45f,-7.9f),
                    P(-1.45f,-2.33f),P(-.84f,2.8f),P(1.11f,7.5f),P(.86f,10.6f),P(-2.62f,15.8f),P(-7.26f,21.3f),P(-6,32));
                t.Mark(Ink.Path,2.43f,1,P(4.99f,-1.64f),P(3.48f,.74f),P(1.72f,2),P(-4.32f,5.73f),P(-8,7),P(-12.34f,7.55f),P(-13.46f,6.34f));
                t.Mark(Ink.Path,1.86f,1,P(-5.03f,-3),P(-5.43f,1.63f),P(-6.21f,5.9f),P(-6.43f,9.79f),P(-8.88f,14));
                t.Mark(Ink.Path,1.73f,0,P(-6.2f,1.21f),P(-10.2f,1.6f),P(-11.7f,5.61f),P(-11,7.49f));
                t.Mark(Ink.Path,1.95f,0,P(3.35f,.92f),P(7.94f,2.17f),P(9.89f,5.64f),P(12.12f,7.73f),P(13.54f,6.68f));
                t.Mark(Ink.Path,1.87f,0,P(11.95f,7.34f),P(11.37f,10.8f),P(8,13.56f),P(6.22f,16.25f),P(6.39f,22));
                t.Mark(Ink.Path,1.96f,0,P(-8.35f,-11),P(-4.6f,-13.28f),P(2.87f,-12.44f),P(6.7f,-12.7f),P(7.6f,-14));
                t.Mark(Ink.Path,1.31f,0,P(6.3f,-12.6f),P(12.7f,-10.54f),P(13.41f,-3.11f),P(10.69f,1.39f),P(8.7f,3.27f));
                t.Add(Postbox,2.97f,-.89f,19);
                t.Add(Lamp,2.04f,.17f);
                t.Add(Lamp,7.56f,3.95f);
                t.Add(Lamp,-7.58f,5.3f);
                t.Add(Lamp,-8.9f,-1.2f,12);
                t.Add(Lamp,8.06f,11.24f);
                t.Add(Lamp,13.27f,-7.16f,25);
                t.Add(Lamp,-11.5f,8.88f);
                t.Add(Well,8.83f,.06f,-31);
                t.Add(Waterwheel,-2.28f,-7.11f,87);
                t.Add(Bench,7.19f,5.75f,-23);
                t.Add(Bench,-9.13f,14.77f,6);
                t.Add(Bench,-8.47f,8.56f,17);
                t.Add(Bench,10.93f,-6,93);
                t.Add(Fence,13.63f,-.96f,54);
                t.Add(Fence,14.806f,-2.578f,54);
                t.Add(Fence,-9.32f,3.62f,-8);
                t.Add(Fence,-11.3f,3.342f,-8);
                t.Add(Pot,6.03f,-1.1f);
                t.Add(Pot,-7.72f,4.3f,0,0,1);
            }
            f.Build(t.map);
            if(settled)
            {
                float coast=14;
                while(coast<30 && f.Ground(P(6.4f,coast))>.5f) coast+=.12f;
                t.Add(Dock,6.4f,coast+2.55f);
                var path=t.map.strokes[5];
                int limit=Array.FindIndex(path.points,p=>p.y>coast-.38f);
                if(limit>2)Array.Resize(ref path.points,limit);
                else if(limit==-1) path.points=Stroke.Sample(new[]{P(11.95f,7.34f),P(11.37f,10.8f),P(8,13.56f),P(6.22f,16.25f),P(6.39f,coast-.1f)});
                t.Add(Cherry,11.95f,-1.51f,16,0,0,true);
                t.Add(Cherry,-11.6f,-.33f,-21,0,1,true);
                t.Add(Birch,-4.53f,-8.71f,18,0,1,true);
                t.Add(Willow,4.32f,12.7f,45,0,0,true);
                t.Add(Cherry,14.85f,10.21f,125,0,1,true);
                t.Add(Birch,2.82f,-9.92f,-27,0,1,true);
                t.Add(Cherry,1.92f,-16.77f,45,0,0,true);
                t.Add(Birch,-9.87f,12.6f,54,0,0,true);
                t.Add(Fir,11.72f,-7.73f,23,0,0,true);
                t.Add(Fir,-17.91f,-1.54f,32,0,1,true);
                t.Add(Fir,-15.7f,-3.1f,91,0,1,true);
                t.Add(Hydrangea,10.68f,-1.74f,18,0,0,true);
                t.Add(Hydrangea,1.81f,-2.61f,58,0,0,true);
                t.Add(Lupine,8.48f,4.73f,21,0,0,true);
                t.Add(Bush,9.72f,-1.09f,19,0,0,true);
                t.Add(MossStone,3.16f,5.41f,-13,0,0,true);
                t.Add(MossStone,-3.72f,.94f,47,0,0,true);
                f.Build(t.map);
            }
            var rng=new System.Random(seed+752);
            float Range(float min,float max)=>Mathf.Lerp(min,max,(float)rng.NextDouble());
            for(int i=0;i<(settled?530:145);i++)
            {
                Vector2 p=P(Range(-28,28),Range(-25,24));
                if(f.Ground(p)<.21f || f.OnPath(p) || f.OnBridge(p) || f.Ground(p+Vector2.up*.6f)<.01f) continue;
                if(!settled && p.magnitude<19.5f)continue;
                if(settled && p.magnitude<11.65f && i<285)continue;
                bool tall=i<(settled?215:120) && p.magnitude>(settled?15:21) && !(p.y>6 && Mathf.Abs(p.x)<16);
                if(tall && t.map.lots.Exists(o=>(o.at-p).sqrMagnitude<(o.kind.House()?30:7.6f))) continue;
                Kind kind;
                if(tall)
                    kind=(p.y<-11 || Mathf.Abs(p.x)>18 || layout==2) ? (rng.NextDouble()<.78?Fir:Birch) : (rng.NextDouble()<.37?Cherry:Birch);
                else if(i<290 || f.Ground(p)<.63f)kind=rng.NextDouble()<.5?RockA:MossStone;
                else if(i<350)kind=rng.NextDouble()<.65?Bush:Hydrangea;
                else kind=(Kind)((int)Meadow+rng.Next(3));
                if(!settled && !tall && f.Ground(p)>.91f)continue;
                if(!tall && kind!=Meadow && t.map.lots.Exists(o=>(p-o.at).sqrMagnitude<2.4f))continue;
                if(settled && (kind==RockA || kind==MossStone) && p.y>9 && f.Ground(p)>1.1f && i%3!=0)
                    kind=i%2==0?Daisies:Lupine;
                var candidate=Lot.Make(kind,p,t.serial,-1,Range(0,360));
                candidate.natural=true;
                candidate.size*=Range(.72f,1.14f);
                candidate.variant=rng.Next(3);
                candidate.altitude=f.Ground(p);
                if(f.Validate(candidate,t.map)!="")continue;
                t.map.lots.Add(candidate);
                t.serial++;
            }
            return t;
        }
    }
}
