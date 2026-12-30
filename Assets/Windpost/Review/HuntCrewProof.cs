using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace Windpost
{
    public sealed partial class BayGame
    {
        void PublishRoom(string file)
        {
            Check(Trial && hunt.Running && hunt.Host && hunt.Link!=null,"Room must be open");
            File.WriteAllText(file+".part",hunt.Link.Invitation);
            File.Move(file+".part",file);
        }

        IEnumerator ReadRoom(string file)
        {
            float limit=Time.realtimeSinceStartup+22;
            while(!File.Exists(file))
            {
                Check(Time.realtimeSinceStartup<limit,"No invitation");
                yield return Wait(1);
            }
            hunt.Invitation=File.ReadAllText(file);
        }

        IEnumerator CrewProof()
        {
            Time.captureFramerate=0;
            Application.targetFrameRate=60;
            bool guest=Has("--hunt-successor");
            string stage=Path.Combine(proofDir,"..","hunt-crew");
            string first=Path.Combine(stage,"first");
            string next=Path.Combine(stage,"next");
            string signal=Path.Combine(stage,"transfer");
            if(!guest)
            {
                Tap("hunt");
                hunt.Begin(false,true,false);
                PublishRoom(first);
                yield return Until("crew first",()=>hunt.Link.Connected,35);
                var s=hunt.State;
                Check(s.players[1].role==2 && s.players[1].appearance==3 && !hunt.OfferTransfer(),"Cannot replace joined guest");
                yield return Until("gear deposited",()=>s.oreBank==1 && s.players[1].weapon==5);
                yield return Until("guest away",()=>!s.players[1].active);
                yield return Until("transfer requested",()=>File.Exists(signal),35);
                Check(s.players[1].ore==1 && hunt.OfferTransfer(),"Seat transfer");
                PublishRoom(next);
                yield return Until("admitted",()=>hunt.Link.Connected && s.markOwner==1,35);
                Check(!hunt.Link.Offered && s.guestKnown && s.players[1].ore==1 && s.oreBank==1 &&
                    s.players[1].role==2 && s.players[1].appearance==3 && s.players[1].weapon==5 && hunt.Save(),"Crew save");
                Debug.Log("CREW_OK host=1 bank=1 role=2 appearance=3 weapon=5");
                yield return Wait(48);
                yield break;
            }
            Tap("hunt");
            yield return ReadRoom(first);
            string initial=hunt.Invitation;
            hunt.Invitation="000000";
            hunt.Begin(false,true,true);
            yield return Until("wrong code",()=>hunt.Link.Refused==HuntLink.WrongCode);
            hunt.Leave();
            yield return Wait(10);
            Tap("hunt");
            hunt.Invitation=initial;
            hunt.Select(2,3,4);
            hunt.Begin(false,true,true);
            yield return Until("visit",()=>hunt.Link.Connected);
            Check(Traveler.weapon==4 && Traveler.appearance==3,"Initial loadout");
            hunt.Driven=new HuntInput{share=true,switchWeapon=true};
            yield return Until("gear",()=>hunt.State.oreBank==1 && Traveler.weapon==5);
            hunt.Leave();
            yield return Wait(12);
            Tap("hunt");
            hunt.Invitation=initial;
            hunt.ProofIdentity="new-machine";
            hunt.Begin(false,true,true);
            yield return Until("reserved",()=>hunt.Link.Refused==HuntLink.Reserved);
            hunt.Leave();
            yield return Wait(10);
            File.WriteAllText(signal,"reassign");
            Tap("hunt");
            yield return ReadRoom(next);
            string renewed=hunt.Invitation;
            Check(initial!=renewed,"Room number unchanged");
            hunt.Invitation=initial;
            hunt.ProofIdentity="new-machine";
            hunt.Begin(false,true,true);
            yield return Until("old room",()=>hunt.Link.Refused==HuntLink.WrongCode);
            hunt.Leave();
            yield return Wait(10);
            Tap("hunt");
            hunt.Select(4);
            hunt.Invitation=renewed;
            hunt.ProofIdentity="new-machine";
            hunt.Begin(false,true,true);
            yield return Until("welcome",()=>hunt.Link.Connected);
            Check(Traveler.role==2 && Traveler.appearance==3 && Traveler.ore==1 && hunt.State.oreBank==1 && Traveler.weapon==5,
                "Replacement received fresh gear");
            hunt.Driven=new HuntInput{mark=true};
            yield return Until("handoff",()=>hunt.State.markOwner==1);
            Debug.Log("CREW_OK guest=1 invalid=1 reserved=1 retired=1 personal=1 shared=1");
        }
    }
}
