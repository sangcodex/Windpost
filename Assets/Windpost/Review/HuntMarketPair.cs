using System.Collections;
using UnityEngine;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntMarketPair()
        {
            bool guest=Has("--hunt-guest-market");
            yield return PairOpen("market",guest);
            Freight F()=>VoyageCoast.freight;
            int Total()=>Navigator.fish+Passenger.fish;
            int Invoice()=>Total()*5+3*(Navigator.basket.copper+Passenger.basket.copper)+
                10*(Navigator.basket.lights+Passenger.basket.lights);
            var water=hunt.Tides;
            if(!guest)CrewOrder(Part(Pier,-8,20));
            yield return Until("dock",()=>water.Docked);
            yield return PairWalk(-8,16);
            yield return PairWalk(-8,guest?20.85f:19.54f);
            yield return Until("two dealers",()=>Passenger.pos.z>20 && Navigator.pos.z>19);
            HuntInput Order()
            {
                HuntInput bid=default;
                water.Offer(ref bid);
                return bid;
            }
            hunt.CameraYaw=-37;hunt.CameraPitch=13;
            if(guest)hunt.Driven=Order();
            yield return Until("signal",()=>F().phase==Visit.Coming);
            int wood=hunt.State.wood,ore=Navigator.ore+Passenger.ore;
            if(!guest)hunt.Driven=new HuntInput{net=true};
            yield return Until("deck net",()=>Navigator.fish==1);
            hunt.Driven=new HuntInput{cast=true,yaw=guest?24:0,elevation=-9};
            yield return Until("both cast",()=>Passenger.pole.Active && Navigator.pole.Active);
            yield return Until("strike",()=>Traveler.pole.phase==CastPhase.Bite);
            hunt.Driven=new HuntInput{cast=true};
            yield return Until("tally",()=>Total()==3);
            yield return Until("welcome",()=>F().phase==Visit.Market && !Traveler.pole.Active,24);
            Check(F().receipts==0 && F().remaining==3,"Quay inventory");
            int due=Invoice();
            HuntInput ticket=Order();
            yield return Still("01-order",5);
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("custody",()=>hunt.State.markOwner==1);
            // Both offers refer to the first carbon copy, independent of packet order.
            hunt.Driven=ticket;
            yield return Until("one payment",()=>F().receipts>=1 &&
                (Passenger.notice=="trade.expired" || Navigator.notice=="trade.expired"));
            Check(Total()==2 && hunt.State.wood==wood+due-Invoice() && F().receipts==1,"Double signature");
            int personal=Traveler.fish;
            if(guest)
            {
                yield return Wait(14);
                hunt.Link.Disconnect();
                yield return Until("return to market",()=>hunt.Link.Connected && Passenger.active &&
                    hunt.State.markOwner==0,20);
                Check(Traveler.fish==personal,"Duplicate catch after rejoining");
                int note=Traveler.noticeId;
                hunt.Driven=ticket;
                yield return Until("stale copy",()=>Traveler.noticeId>note && Traveler.notice=="trade.expired");
                Check(F().remaining==2 && Total()==2 && F().receipts==1,"Replayed order");
                hunt.Driven=new HuntInput{mark=true};
            }
            else
            {
                yield return Until("guest stepped away",()=>!Passenger.active);
                Check(hunt.Save(),"Market save");
                hunt.Driven=new HuntInput{mark=true};
                yield return Until("departure stamp",()=>hunt.State.markOwner==0);
            }
            yield return Until("still on quay",()=>hunt.State.markOwner==1,20);
            if(!guest)
            {
                Check(F().remaining==2 && Total()==2 && F().receipts==1,"Receipt replay");
                hunt.Driven=Order();
            }
            yield return Until("second delivery",()=>F().receipts==2);
            if(guest)hunt.Driven=Traveler.fish>0?Order():new HuntInput{mark=true};
            if(!guest && Traveler.fish>0)
            {
                yield return Wait(30);
                hunt.Driven=Order();
            }
            yield return Until("all sold",()=>F().receipts==3);
            yield return Still("02-tied",4);
            Check(Total()==0 && F().remaining==0 && F().visits==1 && hunt.State.wood==wood+due &&
                Navigator.ore+Passenger.ore==ore+1 && hunt.State.Valid(),"Receipt summary");
            Debug.Log($"PAIR_MARKET_OK seat={hunt.Local} signed={F().receipts} wood={hunt.State.wood-wood} ore={Navigator.ore+Passenger.ore-ore} reconnect=1");
            if(!guest)yield return Wait(52);
        }
    }
}
