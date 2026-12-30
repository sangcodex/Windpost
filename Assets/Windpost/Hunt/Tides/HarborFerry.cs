using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        // Compatibility berths are checked once against the saved world. A visiting
        // player should never move the ferrier into a wall by joining the game.
        static readonly Vector2[] Berths={new(-2.66f,21.62f),new(-2.69f,22.54f),new(-3.37f,21.1f),new(-2.82f,23.54f)};
        static readonly Vector2 RingPost=new(-2.23f,17.11f);
        const float FerryYaw=186;
        Transform ferry,first,second,post,hawser;
        Light bowLamp,backLamp;
        float litAt=-1;
        internal bool FerryPresent=>game.State.port.berth>0 && game.State.port.berth<=Berths.Length;
        internal Vector2 FerryAt=>FerryPresent?Berths[game.State.port.berth-1]:default;
        internal bool TwoLights=>second && second.gameObject.activeInHierarchy;
        internal Transform Ferry=>ferry;

        void PrepareFerry()
        {
            ferry=Art.Model("Seafolk/LanternYawl",root);
            first=Art.Find(ferry,"BowLight");second=Art.Find(ferry,"SternLight");
            hawser=Art.Find(ferry,"Painter");
            bowLamp=KeepKit.Lamp(first,Vector3.up*.087f,new Color(1,.57f,.23f),1.6f,4.6f);
            backLamp=KeepKit.Lamp(second,Vector3.up*.087f,new Color(.26f,.82f,1),1.7f,4.8f);
            KeepKit.Solid(ferry,new Vector3(0,.23f,0),1.268f,.91f,3.14f);
            var mooring=Art.Model("Seafolk/MooringPost",root);
            mooring.SetPositionAndRotation(RingPost.Up(Terrain.Ground(RingPost)-.067f),Quaternion.Euler(0,-12,0));
            post=Art.Find(mooring,"Hitch");
            KeepKit.Solid(mooring,new Vector3(0,.276f,0),.441f,.546f,.36f);
            ferry.gameObject.SetActive(false);
            if(!game.Host)return;
            var ledger=game.State.port;
            if(FerryPresent && BerthFits(FerryAt))return;
            ledger.berth=0;
            for(int j=0;j<Berths.Length;j++)
            {
                if(!BerthFits(Berths[j]))continue;
                ledger.berth=j+1;
                break;
            }
        }

        bool BerthFits(Vector2 at)
        {
            if(Docked && KeelsCross(at,Boat,State.heading))return false;
            if(Trade.Present && Alongside(Trade.at,Trade.heading,at,FerryYaw))return false;
            foreach(var w in State.works)if(KeelTouches(w,at,FerryYaw,false))return false;
            foreach(var h in game.State.players)if(h.active && !h.boat && h.pos.y<1 && HullPoint(h.pos.Flat(),at,.39f))return false;
            return true;
        }

        static bool HullPoint(Vector2 p,Vector2 at,float margin)
        {
            var local=(p-at).Turn(-FerryYaw);
            return Abs(local.x)<.756f+margin && Abs(local.y)<1.931f+margin;
        }

        static bool KeelsCross(Vector2 at,Vector2 other,float yaw)
        {
            if((at-other).sqrMagnitude>24)return false;
            Vector2 bow=Vector2.up.Turn(yaw);
            foreach(var section in Keel)if(HullPoint(other+bow*section.z,at,section.beam))return true;
            return false;
        }

        bool FerryOverlap(Vector2 at,float heading)=>FerryPresent && KeelsCross(FerryAt,at,heading);
        bool NearFerry(Vector2 at,float margin)=>FerryPresent && HullPoint(at,FerryAt,margin);

        bool PortReserved(Wharf w)
        {
            if(w.Distance(RingPost)<.29f || w.Distance(new Vector2(-9.824f,16.852f))<.298f ||
                w.Distance(new Vector2(-4.256f,16.852f))<.298f || w.Distance(new Vector2(3,16.88f))<.88f)return true;
            return FerryPresent && KeelTouches(w,FerryAt,FerryYaw,false);
        }

        void ShowFerry()
        {
            if(ferry.gameObject.activeSelf!=FerryPresent)ferry.gameObject.SetActive(FerryPresent);
            if(!FerryPresent)return;
            float t=game.State.time;
            float depth=FreeDepth(FerryAt,FerryYaw);
            float swell=Clamp01(depth*3.36f);
            float water=Level(FerryAt)-Min(0,depth);
            var pos=FerryAt.Up(water+.027f*Sin(t*2.1f+.75f)*swell);
            float pitch=.94f*Sin(t*1.63f)*swell,roll=2.11f*Sin(t*1.27f+.32f)*swell;
            FaceSwell(FerryAt,FerryYaw,ref pos,ref pitch,ref roll);
            ferry.SetPositionAndRotation(pos,Quaternion.Euler(pitch,FerryYaw,roll));
            Painter(post.position,hawser.position,.21f,Muslin);
            bool near=(game.Eye.transform.position-pos).sqrMagnitude<623;
            float hour=game.World.town.hour;
            float dusk=SmoothStep(0,1,InverseLerp(4.78f,6.6f,Abs(hour-12)));
            bool lit=game.State.stage>=10;
            if(second.gameObject.activeSelf!=lit)second.gameObject.SetActive(lit);
            if(lit && litAt<0)
            {
                litAt=t;
                if(near)lines.Burst(second.position,Spume,13,.68f,Impact.Water);
            }
            bowLamp.enabled=near;
            backLamp.enabled=near && lit;
            if(!near)return;
            bowLamp.intensity=(.43f+1.31f*dusk)*(1+.094f*Sin(t*9.34f));
            backLamp.intensity=(.54f+1.52f*dusk)*(1+.081f*Cos(t*8.972f));
            lines.Glow(first.position,.297f,Muslin,.44f+.15f*dusk);
            if(lit)lines.Glow(second.position,.378f+.23f*Exp(-Max(t-litAt,0)*1.44f),Spume,.58f+.14f*dusk);
            if(dusk<.03f || swell<=0)return;
            Shimmer(first,Muslin);
            if(lit)Shimmer(second,Spume);

            void Shimmer(Transform wick,Color tint)
            {
                var direct=(game.Eye.transform.position-wick.position).Flat().normalized;
                for(int j=0;j<9;j++)
                {
                    float u=.71f+j*.1f;
                    var at=wick.position.Flat()+direct*u;
                    if(HullPoint(at,FerryAt,-.05f) || Level(at)-Terrain.Ground(at)<.07f)continue;
                    float wave=Sin(j*2.78f+t*4.25f);
                    var side=direct.Side()*(.138f+wave*.067f);
                    var p=at+side*(wave+.28f);
                    lines.Froth((p-side).Up(water+.047f),(p+side).Up(water+.047f),.019f,tint,dusk*(.77f-j*.078f));
                }
            }
        }
    }
}
