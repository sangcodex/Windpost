using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        Transform trader,tiller,streamer,signal,ropeRing;
        Pose dealer;
        Light fore,awning;
        int lastBill;
        float greet;
        internal Transform Trader=>trader;

        void OutfitShip()
        {
            trader=Art.Model("Seafolk/SevenTrader",root);
            KeepKit.Solid(trader,new Vector3(0,.27f,0),2.08f,1.38f,4.48f);
            for(int j=-1;j<=1;j+=2)
                KeepKit.Solid(trader,new Vector3(0,.31f,j*2.52f),1.07f,1.25f,.73f);
            tiller=Art.Find(trader,"Tiller");
            streamer=Art.Find(trader,"Pennant");
            signal=Art.Find(trader,"BowLight");
            ropeRing=Art.Find(trader,"Painter");
            fore=KeepKit.Lamp(signal,new Vector3(0,.08f,-.04f),new Color(1,.53f,.21f),1,5.37f);
            awning=KeepKit.Lamp(trader,new Vector3(.29f,2.09f,-.12f),new Color(1,.73f,.39f),1.42f,4.06f);
            var actor=Art.Model("Harborfolk/Ferrant",Art.Find(trader,"Dealer"));
            dealer=new Pose(actor,"Ferrant",2.17f,false);
            dealer.Dress("Harborfolk/Ferrant");
            greet=0;
        }

        void ShowFreight(float dt)
        {
            if(!Trade.Present)
            {
                if(trader && trader.gameObject.activeSelf)trader.gameObject.SetActive(false);
                return;
            }
            if(!trader)OutfitShip();
            if(!trader.gameObject.activeSelf)trader.gameObject.SetActive(true);
            bool market=Trade.phase==Visit.Market;
            float t=game.State.time,level=SeaAt(Trade.at);
            var p=Trade.at.Up(level+.029f*Sin(t*2.17f+.6f));
            float pitch=.64f*Sin(t*1.19f)-Trade.speed*.17f,roll=1.06f*Sin(t*1.45f+2.41f);
            FaceSwell(Trade.at,Trade.heading,ref p,ref pitch,ref roll);
            trader.SetPositionAndRotation(p,Quaternion.Euler(pitch,Trade.heading,roll));
            bool near=(game.Eye.transform.position-p).sqrMagnitude<832;
            var wind=game.Weather.Wind*3.8f-Vector2.up.Turn(Trade.heading)*Trade.speed;
            float flutter=Course(-wind)-Trade.heading+11*Sin(t*3.8f)+3*Sin(t*9);
            streamer.localRotation=Quaternion.Euler(8*Sin(t*4.16f),flutter,6*Sin(t*1.3f));
            float course=!market?Course(Trade.track[Trade.waypoint]-Trade.at):Trade.heading;
            tiller.localRotation=Quaternion.Euler(0,Clamp(DeltaAngle(Trade.heading,course),-38,38),0);
            float hour=game.World.town.hour;
            bool night=hour>=18 || hour<6;
            fore.enabled=awning.enabled=near && night;
            if(night)
            {
                fore.intensity=2.18f+.21f*Sin(7*t);
                awning.intensity=1.84f+.13f*Sin(5.73f*t+1.6f);
                lines.Glow(signal.position,.44f,Muslin,.43f);
            }
            if(!near)return;
            var dock=ById(Trade.dock);
            if(dock==null)return;
            var offset=dock.at-dealer.root.position.Flat();
            float facing=market || (Trade.at-Trade.track[0]).sqrMagnitude<52?Course(offset)-Trade.heading:0;
            float yaw=MoveTowardsAngle(dealer.root.localEulerAngles.y,facing,dt*157);
            dealer.root.localRotation=Quaternion.Euler(0,yaw,0);
            if(lastBill!=Trade.manifest){lastBill=Trade.manifest;greet=market?1.4f:0;}
            greet=Max(greet-dt,0);
            dealer.Person(t,dt,0,wave:!Rough && (greet>0 || market && Repeat(t,12)<1.45f));
            if(market && pieces.TryGetValue(dock.id,out var art))
            {
                var side=(ropeRing.position.Flat()-dock.at).Turn(-dock.yaw).x;
                Painter(art.Cleat(side),ropeRing.position,.204f,Muslin);
            }
            else if(Trade.speed>.13f)Feather(t,level);
        }

        void Feather(float t,float level)
        {
            bool back=Trade.phase==Visit.Leaving && Trade.waypoint==1;
            float strength=Clamp01(Trade.speed*.325f);
            for(int sign=-1;sign<=1;sign+=2)
            {
                Vector3 current=default;
                for(int n=0;n<20;n++)
                {
                    float u=n/19f;
                    float wave=Sin(n*2.11f-t*14.96f);
                    float along=2.66f-7.38f*u;
                    float off=.59f+2.08f*Sqrt(u)*(.64f+.44f*strength)+.082f*wave;
                    Vector3 next=trader.TransformPoint(sign*off,0,back?-along:along);
                    next.y=level+.056f;
                    if(n>0)lines.Froth(current,next,.158f+.09f*u,Spume,(.8f+.14f*wave)*strength*(1-u));
                    current=next;
                }
            }
        }
    }
}
