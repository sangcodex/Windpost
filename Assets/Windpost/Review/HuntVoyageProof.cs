using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator VoyageProof()
        {
            string directory=Path.Combine(Application.persistentDataPath,"Proofs","Voyages");
            Directory.CreateDirectory(directory);
            Check(Trial && hunt==null,"Only the isolated profile may be exercised");
            string first=Path.Combine(directory,"quay.json");
            var legacy=File.ReadAllText(Path.Combine(proofDir,"hunt-v1.json"));
            File.WriteAllText(first,legacy);
            Tap("hunt");
            yield return Still("01-migration");
            hunt.Begin(true,false,false);
            Check(hunt.Running,"Migration failed");
            var s=hunt.State;
            Check(s.version==HuntState.Format && s.stage==10 && s.wood==73 && s.homeAt>0 &&
                s.players[0].fish==3 && s.players[0].level==2 && s.tide.works.Count==3 &&
                s.tide.names[0].title==TideName() && hunt.Tides.Docked && s.tide.works[1].stocked,
                "First edition state was lost");
            bool archived=false;
            foreach(var match in Directory.GetFiles(directory,"quay.json.v1-*"))
                if(File.ReadAllText(match)==legacy)archived=true;
            Check(archived && JsonUtility.FromJson<HuntBook>(File.ReadAllText(first)).world.version==HuntState.Format,
                "Original backup or upgraded file missing");
            yield return Still("02-upgraded");
            hunt.Leave();
            yield return Wait(10);
            string original=File.ReadAllText(first);
            string second=Path.Combine(directory,"quay-2.json");
            string third=Path.Combine(directory,"quay-3.json");
            var crafts=File.ReadAllText(Path.Combine(proofDir,"hunt-v2.json"));
            File.WriteAllText(second,crafts);
            Tap("hunt");hunt.SelectSlot(1);
            hunt.Begin(true,false,false);
            var h=hunt.State;
            Check(hunt.Running && h.version==HuntState.Format && !h.freeCraft && h.wood==54 &&
                h.tide.folio.Valid() && h.tide.pattern.Count==7 && h.tide.works.Count==8 &&
                h.tide.works[4].type==Works.StoneWindow && h.tide.works[4].dye==1 &&
                h.tide.works[5].type==Works.Gable && h.tide.works[5].tier==1 && h.tide.works[5].datum==130,
                "Builder edition migration");
            archived=false;
            foreach(var f in Directory.GetFiles(directory,"quay-2.json.v2-*"))
                if(File.ReadAllText(f)==crafts)archived=true;
            Check(archived,"Builder backup");
            Debug.Log($"RUNE_UPGRADE_OK source=2 format={h.version} pieces={h.tide.works.Count} pattern={h.tide.pattern.Count} backup=1");
            hunt.Leave();
            yield return Wait(9);
            string spindle=File.ReadAllText(Path.Combine(proofDir,"hunt-v5.json"));
            File.WriteAllText(third,spindle);
            Tap("hunt");hunt.SelectSlot(2);hunt.Begin(true,false,false);
            yield return Wait(17);
            var tower=hunt.State;
            bool ship=false;
            Check(hunt.Running && tower.version==HuntState.Format && tower.stage==10 && hunt.Tides.Docked &&
                tower.registry.Valid() && tower.registry.stamps==0 && Traveler.rest==Resting.Scope &&
                tower.keep.watch.peals==12 && Traveler.appearance==11 && hunt.Keep.PlotSight(out _,out ship) &&
                ship && (tower.marker.Flat()-tower.tide.boat).magnitude<.147f && tower.Valid(),"Fifth edition at lens");
            archived=false;
            foreach(var name in Directory.GetFiles(directory,"quay-3.json.v5-*"))
                if(File.ReadAllText(name)==spindle)archived=true;
            Check(archived,"Tower backup");
            Debug.Log($"RUNE_UPGRADE_OK source=5 format={tower.version} bells=12 sight={ship} backup=1");
            yield return Still("03-watch");
            hunt.Leave();
            yield return Wait(10);
            for(int i=1;i<=2;i++)
            {
                Tap("hunt");
                hunt.SelectSlot(i);
                hunt.Select(i+2);
                hunt.Begin(false,false,false);
                yield return Wait(9);
                Check(hunt.Running && Traveler.role==i+2,"New voyage");
                Traveler.fish=10*i;
                hunt.Leave();
                yield return Wait(8);
                Check(hunt==null,"Expected clean exit");
            }
            Check(File.ReadAllText(first)==original &&
                JsonUtility.FromJson<HuntBook>(File.ReadAllText(second)).world.players[0].fish==10 &&
                JsonUtility.FromJson<HuntBook>(File.ReadAllText(third)).world.players[0].fish==20,
                "Profile contamination");
            var future=JsonUtility.FromJson<HuntBook>(File.ReadAllText(third));
            future.world.version=HuntState.Format+1;
            string text=JsonUtility.ToJson(future);
            File.WriteAllText(third,text);
            Tap("hunt");
            hunt.SelectSlot(2);
            hunt.Begin(true,false,false);
            Check(!hunt.Running && File.ReadAllText(third)==text,"Future version overwritten or silently downgraded");
            yield return Still("03-version");
            hunt.SelectSlot(1);
            hunt.Begin(true,false,false);
            Check(hunt.Running && Traveler.fish==10 && Traveler.role==3,"Slot resume");
            hunt.Focus(false);
            float pausedTime=hunt.State.time;
            yield return Wait(17);
            Check(hunt.State.time==pausedTime,"Host did not pause on lost focus");
            hunt.Focus(true);
            hunt.Leave();
            yield return Wait(8);
            Debug.Log("RUNE_VOYAGES_OK slots=3 backed_up=1 future_rejected=1 focus=paused");
        }

        IEnumerator WriterLease()
        {
            Time.captureFramerate=0;
            Application.targetFrameRate=45;
            Tap("hunt");
            hunt.SelectSlot(1);
            bool other=Has("--hunt-contender");
            hunt.Select(other?1:4);
            hunt.Begin(false,false,false);
            if(other)
            {
                Check(!hunt.Running,"A second process acquired the same save");
                string path=Path.Combine(Application.persistentDataPath,"Proofs","Voyages","quay-2.json");
                var owner=JsonUtility.FromJson<HuntBook>(File.ReadAllText(path));
                Check(owner.world.players[0].role==4,"Owner file overwritten");
                yield return Still("01-reserved");
                Debug.Log("RUNE_LEASE_REJECTED");
                yield break;
            }
            Check(hunt.Running,"First lease failed");
            Debug.Log("RUNE_LEASE_ACTIVE");
            string finish=Path.Combine(proofDir,"release");
            float limit=Time.realtimeSinceStartup+28;
            while(!File.Exists(finish) && Time.realtimeSinceStartup<limit)yield return Wait(1);
            Check(File.Exists(finish),"Lease barrier timed out");
            Check(hunt.Save(),"Lease holder write failed");
            Debug.Log("RUNE_LEASE_OK");
        }
    }
}
