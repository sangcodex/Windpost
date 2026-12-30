using System.Collections;
using UnityEngine;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntStrikePair()
        {
            bool guest=Has("--hunt-guest-strike");
            Check(Trial && (guest || Has("--hunt-host-strike")),"Isolated paired player required");
            yield return PairOpen("strike",guest);
            // The joining side replaces State each message. Never capture an old Duel in a wait.
            Duel Hand(int seat)=>hunt.State.fight.duel[seat];
            Hunter Actor(int seat)=>hunt.State.players[seat];
            QuayEnemy Rack()=>hunt.State.fight.enemies[1];
            QuayEnemy Crab()=>hunt.State.fight.enemies[0];
            bool Armed()=>Actor(0).weapon==0 && Actor(1).weapon==Twins &&
                Actor(0).gear.revision==1 && Actor(1).gear.revision==1;
            bool Done()=>Crab().hp==0 && Crab().hits==1 && Actor(0).ore+Actor(1).ore==5 &&
                Actor(0).gear.edge[0]+Actor(1).gear.edge[Twins]==199;
            bool ByRack()=>Actor(0).pos.x< -8 && Actor(1).pos.x< -8;
            if(!guest)
            {
                hunt.Warp(0,Rack().pos+Vector3.forward*1.23f);
                hunt.Warp(1,Rack().pos+new Vector3(-.71f,0,3.5f));
                Actor(0).yaw=Actor(1).yaw=180;
            }
            yield return Until("both at the rack",ByRack);
            hunt.CameraYaw=158;
            if(guest)hunt.Driven=new HuntInput{attack=true,held=true,yaw=180};
            yield return Until("guest bow",()=>Hand(1).cut==Cut.Draw && Hand(1).charge>.93f);
            if(!guest)hunt.Driven=new HuntInput{attack=true,yaw=180};
            yield return Until("host dual contact",()=>Hand(0).trainingHits==2);
            Check(Hand(1).cut==Cut.Draw && Rack().hits==2,"Host hit released teammate's bow");
            if(guest)hunt.Driven=new HuntInput{release=true,yaw=180};
            yield return Until("guest arrow",()=>Hand(1).trainingHits==1 && Rack().hits==3);
            Debug.Log($"PAIR_STRIKE_RACK seat={hunt.Local} blades={Hand(0).trainingHits} arrow={Hand(1).trainingHits} total={Rack().hits}");
            yield return Until("ready for equipment",()=>Hand(0).cut==Cut.Idle && Hand(1).cut==Cut.Idle);
            hunt.Driven=new HuntInput{gear=new GearOrder{action=GearAction.Wear,slot=guest?Twins:0,
                                                       revision=Traveler.gear.revision}};
            yield return Until("individual equipment",Armed);
            yield return Wait(7);
            Check(hunt.Combat.Stance(0).Held(0,false).gameObject.activeInHierarchy &&
                  hunt.Combat.Stance(1).Held(Twins,true).gameObject.activeInHierarchy,
                "Incorrect weapons after shared fitting");
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("ready at the pier",()=>hunt.State.markOwner==1 || hunt.State.stage>=1);
            if(!guest)
            {
                hunt.Story(1);
                Crab().hp=35;
                for(int i=0;i<2;i++)
                {
                    hunt.Warp(i,Crab().pos+new Vector3(i==0?-.35f:.35f,0,1.17f));
                    Actor(i).yaw=180;
                }
                hunt.State.markOwner=-1;
                yield return Until("crab preparing",()=>Crab().wind>0);
                hunt.Driven=new HuntInput{cable=true,yaw=180};
            }
            yield return Until("opening",()=>Crab().exposed>0 && hunt.Combat.CanFinish(hunt.Local));
            // Delay the host until the remote action actually enters its wind-up.
            if(!guest)yield return Until("remote commitment",()=>Hand(1).cut==Cut.Finish);
            hunt.Driven=new HuntInput{interact=true,yaw=180};
            yield return Until("two commitments",()=>Hand(0).cut==Cut.Finish && Hand(1).cut==Cut.Finish);
            yield return Still("shared-finish",1);
            yield return Until("one award",()=>Done() && hunt.State.stage==2);
            yield return Until("recovered",()=>Hand(0).cut==Cut.Idle && Hand(1).cut==Cut.Idle);
            Check(Hand(0).series==2 && Hand(1).series==2,"Repeated finisher");
            Debug.Log($"PAIR_STRIKE_FINISH seat={hunt.Local} hits={Crab().hits} ore={Actor(0).ore}/{Actor(1).ore} edge={Actor(0).gear.edge[0]}/{Actor(1).gear.edge[Twins]}");
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("second rendezvous",()=>hunt.State.markOwner==1);
            if(!guest)
            {
                hunt.Warp(0,Rack().pos+new Vector3(-1.33f,0,1.43f));
                hunt.Warp(1,Rack().pos+Vector3.forward*1.25f);
            }
            yield return Until("return to practice",ByRack);
            if(guest)hunt.Driven=new HuntInput{attack=true,held=true,yaw=180};
            yield return Until("second draw",()=>Hand(1).cut==Cut.Draw && Hand(1).charge>.51f);
            if(guest)
            {
                hunt.Driven=default;
                hunt.Link.Disconnect();
                yield return Until("reconnected",()=>hunt.Link.Connected && hunt.State.markOwner==0,20);
            }
            else
            {
                yield return Until("guest departed",()=>!Actor(1).active);
                hunt.State.markOwner=0;
                Check(hunt.Save(),"Unable to save interrupted charge");
                yield return Until("partner returned",()=>Actor(1).active,20);
            }
            yield return Wait(32);
            Check(Armed() && Done() && Hand(1).cut==Cut.Idle && Hand(1).queued==Intent.None &&
                  Hand(1).series==3 && Rack().hits==3 && hunt.State.Valid(),"Replay or loss on rejoin");
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("partner confirmation",()=>hunt.State.markOwner==1);
            Debug.Log($"PAIR_STRIKE_OK seat={hunt.Local} records={hunt.Link.Packets} ping={hunt.Link.Ping} rack={Rack().hits} award=1 reconnect=1");
            if(!guest)yield return Wait(38);
        }
    }
}
