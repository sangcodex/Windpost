using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntTrade()
        {
            Tap("hunt");hunt.Select(2,0,2);
            hunt.Begin(false,false,false);
            yield return Wait(18);
            var water=hunt.Tides;
            var s=hunt.State;
            var h=Traveler;
            Freight F()=>VoyageCoast.freight;
            hunt.CameraYaw=-18;
            yield return WalkTo(-8,16);
            yield return Design(Part(Pier,-8,20));
            yield return Design(Part(Beacon,-14,22));
            yield return WalkTo(-8,19.93f,.68f);
            hunt.CameraPitch=16;
            yield return Still("01-clear",5);
            Check(water.MarketHint()!=null,"Not near pier "+h.pos);
            PlugIn();
            yield return Stroke(Key.Y);Unplug();
            Check(F().phase==Visit.Coming && F().lit && F().track.Length>=3,"Call "+h.notice+" "+water.Boat);
            var berth=F().track[0];
            Debug.Log($"RUNE_COURSE ship={F().at} berth={berth} pocket={F().track[1]} boat={water.Boat}");
            Check(berth.x< -9,"Wrong side");
            yield return Design(Part(Dam,Round(berth.x),29));
            for(int j=0;j<430 && F().stall<1;j++)yield return Wait(1);
            yield return Still("02-blocked",6);
            Check(F().phase==Visit.Coming && F().stall>=1 && F().at.y>32,"Ship ignored jetty "+F().at);
            Check(hunt.Save() && s.Valid(),"Save stopped ship");
            Vector2 stalled=F().at;
            hunt.Leave();yield return Wait(11);
            Tap("hunt");hunt.Begin(true,false,false);
            h=Traveler;s=hunt.State;water=hunt.Tides;
            yield return Wait(13);
            Check((stalled-F().at).sqrMagnitude<.001f && F().stall>1 && F().lit,"Resumed through dam");
            yield return Design(Adjust(s.tide.works[^1],2));
            yield return Design(Adjust(s.tide.works[0],2),"works.obstructed");
            hunt.CameraYaw=-27;hunt.CameraPitch=13;
            for(int j=0;j<94 && F().at.y>26;j++)yield return Wait(1);
            yield return Still("03-coming",2);
            for(int j=0;j<201 && F().phase!=Visit.Market;j++)yield return Wait(1);
            Check(F().phase==Visit.Market && F().stay>95 && F().visits==1,"Berth "+F().at+" "+F().phase);
            Check((water.Trader.position.Flat()-berth).magnitude<.01f,"Painter line");
            yield return Design(Part(Dam,Round(berth.x),Round(berth.y)),"works.obstructed");
            hunt.CameraYaw=-82;hunt.CameraPitch=14;
            yield return Still("04-arrival",15);
            hunt.Driven=new HuntInput{trade=true,bill=F().manifest};
            yield return Wait(3);
            Check(h.notice=="trade.empty","Empty cargo "+h.notice);
            Debug.Log("RUNE_FIXTURE supply one of each species for prices and move clock to night");
            h.fish=3;h.basket=new CatchLot{lights=1,copper=1};
            s.time=285;
            yield return Wait(28);
            int wood=s.wood,ore=h.ore;
            var stale=new HuntInput();
            water.Offer(ref stale);
            yield return Still("05-lights",6);
            PlugIn();
            yield return Stroke(Key.Y);Unplug();
            Check(s.wood==wood+17 && h.gear.Own(Brooch.Fin) && h.fish==2 &&
                h.basket.lights==0 && F().remaining==2,"First order "+h.notice);
            hunt.Driven=stale;
            yield return Wait(3);
            Check(h.notice=="trade.expired" && h.fish==2 && F().receipts==1,"Stale delivery");
            PlugIn();
            yield return Stroke(Key.Y);
            yield return Wait(27);
            yield return Still("06-final",4);
            yield return Stroke(Key.Y);Unplug();
            Check(h.ore==ore+1 && h.fish==0 && s.wood==wood+34 && F().remaining==0 && F().receipts==3 &&
                F().stay<4.63f && hunt.Save(),"Last order "+h.notice);
            yield return Wait(224);
            hunt.CameraYaw=-14;
            yield return Still("07-asturn",2);
            Check(F().phase==Visit.Leaving && F().waypoint>=1,"Has not left");
            for(int j=0;j<561 && F().Present;j++)yield return Wait(1);
            Check(!F().Present && F().cooldown>25 && s.Valid(),"Failed to depart "+F().at+" "+F().waypoint);
            yield return Design(Part(Dam,Round(berth.x),Round(berth.y),90));
            var dock=s.tide.works[0];
            if(water.PlotFreight(dock,out var alt))Check((alt[0]-berth).magnitude>1,"Old berth");
            yield return Design(Adjust(s.tide.works[^1],2));
            yield return Design(Part(Dam,Round(berth.x),34));
            Check(water.PlotFreight(dock,out var detour) && detour.Length>3,"Did not avoid obstacle");
            yield return Design(Adjust(s.tide.works[^1],2));
            yield return AtCoast(8,16,0);
            int passes=0;
            for(int degree=0;degree<360;degree+=15)
            {
                yield return Design(Part(Pier,9,32,degree));
                var quay=s.tide.works[^1];
                if(water.PlotFreight(quay,out var path))
                {
                    passes++;
                    for(int j=1;j<path.Length;j++)
                    {
                        var d=path[j-1]-path[j];
                        float yaw=Atan2(d.x,d.y)*Rad2Deg;
                        int samples=CeilToInt(d.magnitude/.117f);
                        for(int k=0;k<=samples;k++)
                            Check(water.FreightClear(path[j]+d*(k/(float)samples),yaw),"Invalid route "+degree+" node "+j);
                    }
                }
                yield return Design(Adjust(quay,2));
            }
            Check(passes>=21,"Open sea approaches "+passes);
            yield return Design(Part(Dam,6,24));
            yield return Design(Part(Gate,10,24));
            yield return Design(Part(Pier,6,20));
            yield return Wait(18);
            Check(water.Sealed && !water.PlotFreight(s.tide.works[^1],out _),"Trader through sealed cove");
            yield return Design(Adjust(s.tide.works[^2],3));
            yield return Wait(52);
            Check(!water.Sealed && !water.PlotFreight(s.tide.works[^1],out _),"Mast through lintel");
            for(int j=0;j<3;j++)yield return Design(Adjust(s.tide.works[^1],2));
            Debug.Log($"RUNE_CHART angles={passes}/24 low_gate=blocked");
            Debug.Log($"RUNE_TRADE_OK visits={F().visits} receipts={F().receipts} wood={s.wood-wood} ore={h.ore-ore} pause={stalled} detour={detour.Length} cooldown={F().cooldown:F1} reload=1");
        }
    }
}
