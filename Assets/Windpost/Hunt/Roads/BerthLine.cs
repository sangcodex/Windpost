using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        const float MaxBoard=2.847f;
        internal const float Rack=-.848f;
        internal static int Closest(float x)=>Clamp(RoundToInt(x/9+2.5f),0,Berths-1);
        internal static Vector3 Sheaf(int i)=>WorldAt(Berth(i)+Rack,1.135f,Line-.986f);
        readonly Pose[] piers=new Pose[Berths],signs=new Pose[Berths],baskets=new Pose[Berths];
        readonly Light[] lamps=new Light[Berths];
        internal Transform Sign(int i)=>signs[i].root;
        internal Transform Load(int i)=>baskets[i].Joint("Load");

        Pose Fixture(string path,Vector3 at,float yaw=0)
        {
            var result=new Pose(Place(path,port,at,yaw),path,0,false);
            result.Dress(path);
            return result;
        }

        void MakePier()
        {
            for(int i=0;i<Berths;i++)
            {
                float x=Berth(i);
                var walkway=piers[i]=Fixture("Registry/LedgerPier",V(x,Deck,WharfHead));
                var support=walkway.root;
                Solid(support,V(0,-.083f,3),3,.166f,6);
                for(int side=-1;side<=1;side+=2)
                for(int end=0;end<2;end++)
                {
                    float z=end==0?.451f:5.477f;
                    Solid(support,V(side*1.212f,-1.71f,z),.312f,4.02f,.521f);
                }
                var sign=signs[i]=Fixture("Registry/BerthSign",V(x-.977f,Deck+.002f,WharfHead+1.18f));
                for(int badge=0;badge<Berths;badge++)
                    sign.Joint("Badge"+(badge+1)).gameObject.SetActive(i==badge);
                Solid(sign.root,V(0,1.092f,0),.49f,2.184f,.437f);
                lamps[i]=Lamp(sign.Joint("Lamp"),Vector3.up*.079f,new Color(1,.673f,.353f),1.83f,4.28f);
                float y=g.World.field.Ground(Sheaf(i).Flat());
                var freight=baskets[i]=Fixture("Registry/Freight"+(i+1),V(x+Rack,y+.025f,Line-.986f),180);
                Solid(freight.root,V(0,.315f,0),1.073f,.633f,.848f);
            }
            // The two middle cuts interrupt the seawall between the slips.
            SaltStair(-9);SaltStair(9);
        }

        void SaltStair(float x)
        {
            var stone=new Carving();
            for(int j=0;j<11;j++)
            {
                float top=Deck-(j+1)*.208f;
                float z=WharfHead+.161f+.324f*j;
                stone.Block(V(x,top-.057f,z),1.814f,.113f,.317f,j%3==1?Slate:Limestone);
                stone.Block(V(x,(top-2.771f)*.5f,z),1.742f,top+2.62f,.326f,Mortar);
                Solid(port,V(x,(top-2.67f)*.5f,z),1.795f,top+2.67f,.324f);
            }
            Bake(stone,port,x<0?"Salt stairs south":"Salt stairs north");
        }

        internal static bool SaltTread(Vector2 p,out float floor)
        {
            floor=0;
            if(p.x<74 || p.x>79)return false;
            var q=Lane(p);
            float reach=q.y-WharfHead;
            if(Abs(Abs(q.x)-9)>.898f || reach<0 || reach>=.324f*11)return false;
            floor=Deck-(1+FloorToInt(reach/.324f))*.208f;
            return true;
        }

        void ShowPiers(float range)
        {
            float night=1-SmoothStep(0,1,InverseLerp(5.72f,3.67f,Abs(g.World.town.hour-12.91f)));
            for(int i=0;i<Berths;i++)
            {
                piers[i].Detail(29);
                signs[i].Detail(16);
                baskets[i].Detail(18);
                bool lit=night>.01f && range<59 && g.Running && Me.pos.y<10;
                if(lamps[i].enabled!=lit)lamps[i].enabled=lit;
                if(lit)lamps[i].intensity=night*(2.171f+.119f*Sin(3.1f*Now+i*1.445f));
            }
        }

        // Hull and swimmer clearance share the same dimensions as the deck.
        internal static bool Wood(Vector2 point,float radius)
        {
            if(!Ahead(point))return false;
            Vector2 p=Lane(point);
            var half=new Vector2(1.5f,3);
            int i=Closest(p.x);
            return Footprint.BoxDistance(p-new Vector2(Berth(i),WharfHead+3),half)<radius;
        }

        internal static bool Blocked(Vector2 point,float radius)
        {
            if(Atolls.Unsafe(point,radius))return true;
            if(!Ahead(point))return false;
            if(Wood(point,radius))return true;
            Vector2 p=Lane(point);
            if(Footprint.BoxDistance(p-new Vector2(0,Line+.115f),new Vector2(27,.255f))<radius)return true;
            return Footprint.BoxDistance(new Vector2(Abs(p.x)-9,p.y-WharfHead-1.775f),
                new Vector2(.914f,1.788f))<radius;
        }

        internal static bool Dockside(Vector2 p,out int berth,out Vector2 offset)
        {
            var lane=Lane(p);
            berth=Closest(lane.x);
            offset=new Vector2(lane.x-Berth(berth),lane.y-WharfHead);
            return Abs(offset.x)<=MaxBoard && offset.y>=1.624f && offset.y<=5.32f;
        }

        internal static Vector3 Landing(int berth,Vector2 d,int attempt)
        {
            float reach=Clamp(d.y,1.939f,4.741f);
            float along=Mathf.Sign(d.x)*.927f;
            if(attempt==1)reach=reach>=3.512f?reach-.826f:reach+.826f;
            if(attempt==2)along*=.144f;
            return BerthAt(berth,along,reach)+Vector3.up*.039f;
        }
    }
}
