using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        void CrewOrder(WorksInput order)=>hunt.Driven=new HuntInput{works=order};
        Hunter Navigator=>hunt.State.players[0];
        Hunter Passenger=>hunt.State.players[1];
        TideState VoyageCoast=>hunt.State.tide;

        IEnumerator HuntHousingPair()
        {
            bool guest=Has("--hunt-guest-housing");
            yield return PairOpen("housing",guest);
            if(!guest)CrewOrder(new WorksInput{command=16,target=3});
            yield return Until("published master",()=>VoyageCoast.drawing==1);
            Check(VoyageCoast.pattern.Count==9,"Wrong master drawing");
            CrewOrder(new WorksInput{command=15,target=0,basis=1});
            yield return Until("page conflict",()=>Navigator.noticeId>=2 && Passenger.noticeId>=1);
            Check(VoyageCoast.folio.pages[0].version==1 && VoyageCoast.folio.pages[0].items.Length==9,"Shared page overwritten");
            var at=new Vector2(-7,19);
            CrewOrder(new WorksInput{command=8,at=at,yaw=180,basis=1});
            yield return Until("one residence",()=>Navigator.noticeId>=3 && Passenger.noticeId>=2);
            Check(VoyageCoast.works.Count==9 && hunt.State.wood==55 && VoyageCoast.revision==1 &&
                (Navigator.notice=="works.overlap" || Passenger.notice=="works.overlap"),
                "Repeated order "+Navigator.notice+" / "+Passenger.notice);
            Debug.Log($"PAIR_HOUSE seat={hunt.Local} author={VoyageCoast.folio.pages[0].author} race={Navigator.notice}/{Passenger.notice} wood={hunt.State.wood}");
            if(Traveler.notice=="works.overlap")CrewOrder(new WorksInput{command=4});
            yield return Until("refuse undo",()=>Navigator.notice=="works.noundo" || Passenger.notice=="works.noundo");
            if(!guest)
            {
                yield return Wait(11);
                CrewOrder(new WorksInput{command=16,basis=1,target=5});
            }
            yield return Until("second master",()=>VoyageCoast.drawing==2);
            if(guest)CrewOrder(new WorksInput{command=8,at=new Vector2(-15,27),basis=1});
            yield return Until("stale print",()=>Passenger.notice=="works.changed");
            Check(hunt.State.wood==55 && VoyageCoast.works.Count==9,"Stale page cost");
            if(!guest)
            {
                yield return Wait(9);
                CrewOrder(new WorksInput{command=8,at=new Vector2(-15,27),basis=2});
            }
            yield return Until("watchtower",()=>VoyageCoast.works.Count>=17 && VoyageCoast.works.Exists(w=>w.type==SquareTower));
            CrewOrder(guest?Part(ChainGate,10,24):Part(Dam,6,24));
            yield return Until("sea wall",()=>VoyageCoast.works.Count==19 && hunt.Tides.Sealed);
            Check(hunt.State.wood==8 && hunt.State.Valid(),"Wrong bill "+hunt.State.wood);
            Wharf GateLeaf()=>VoyageCoast.works.Find(w=>w.type==ChainGate);
            Wharf Entrance()=>VoyageCoast.works.Find(w=>w.Door);
            if(guest)CrewOrder(Adjust(GateLeaf(),3));
            else CrewOrder(Adjust(Entrance(),3));
            yield return Until("two moving mechanisms",()=>GateLeaf().aperture==1 && Entrance().aperture==1);
            Check(!hunt.Tides.Sealed,"Unreleased pool");
            if(!guest)
            {
                var order=Adjust(GateLeaf(),12);order.dye=2;
                CrewOrder(order);
            }
            yield return Until("recoating",()=>GateLeaf().dye==2);
            Check(GateLeaf().open && GateLeaf().aperture==1 && GateLeaf().wear==1 && !hunt.Tides.Sealed,"Recoat closed waterway");
            if(guest)
            {
                yield return Wait(9);
                CrewOrder(Adjust(GateLeaf(),3));
            }
            yield return Until("reclosure",()=>GateLeaf().aperture==0 && hunt.Tides.Sealed);
            if(guest)CrewOrder(Adjust(GateLeaf(),13));
            yield return Until("one repair",()=>GateLeaf().wear==0);
            float floor=VoyageCoast.works.Find(w=>w.type==SquareTower).Elevation;
            if(!guest)
            {
                hunt.Warp(0,new Vector3(-15,floor+.06f,23.81f));
                hunt.Warp(1,new Vector3(-15,floor+.06f,34.19f));
            }
            hunt.CameraYaw=guest?180:0;
            yield return Until("tower entry",()=>Traveler.pos.x< -14);
            yield return PairWalk(-15,guest?31.25f:30.67f);
            yield return Until("two decks",()=>Navigator.pos.y>floor+2.89f && Abs(Passenger.pos.y-floor)<.07f &&
                Abs(Passenger.pos.z-Navigator.pos.z)<1.13f);
            Check(hunt.State.wood==7 && VoyageCoast.works.Count==19,"Repair transaction");
            yield return Still("01-passage",16);
            Debug.Log($"PAIR_DECKS levels={Navigator.pos.y:F2}/{Passenger.pos.y:F2} gate={GateLeaf().aperture:F2} tint={GateLeaf().dye} door={Entrance().aperture:F2}");
            if(guest)
            {
                yield return Wait(13);
                hunt.Link.Disconnect();
                yield return Until("reconnect to tower",()=>hunt.Link.Connected && hunt.State.markOwner==0,18);
            }
            else
            {
                yield return Until("solo on tower",()=>!Passenger.active);
                Check(hunt.Save(),"Store cabin");
                hunt.Driven=new HuntInput{mark=true};
                yield return Until("watchkeeper returns",()=>Passenger.active,18);
            }
            Check(hunt.State.wood==7 && VoyageCoast.works.Count==19 && VoyageCoast.folio.pages[0].version==1 &&
                GateLeaf().dye==2 && !GateLeaf().open && GateLeaf().wear==0 && Entrance().open &&
                Navigator.pos.y>floor+2.89f && Abs(Passenger.pos.y-floor)<.07f && hunt.State.Valid(),"Reloaded structures");
            Debug.Log($"PAIR_HOUSING_OK seat={hunt.Local} parts={VoyageCoast.works.Count} wood={hunt.State.wood} page=1 stale=1 repair=1 split=1 reconnect=1");
            if(!guest)yield return Wait(38);
        }
    }
}
