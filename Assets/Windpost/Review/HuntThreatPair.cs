using System.Collections;
using UnityEngine;
using static Windpost.NightWatch;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntThreatPair()
        {
            bool guest=Has("--hunt-guest-threat");
            Check(Trial && (guest || Has("--hunt-host-threat")),"Isolated paired player required");
            yield return PairOpen("threat",guest);
            NightWatch Watch()=>hunt.State.fight.watch;
            Hunter Player(int i)=>hunt.State.players[i];
            bool AtLamp(int i)=>(Player(i).pos.Flat()-Lamp).sqrMagnitude<2;
            if(!guest)
            {
                var s=hunt.State;
                s.stage=6;s.fight.enemies[0].hp=0;
                hunt.Story(7);
                for(int i=0;i<2;i++)
                    hunt.Warp(i,hunt.World.field.Place(Lamp+new Vector2(i==0?-.93f:.86f,.164f)));
            }
            yield return Until("both see the lamp",()=>Watch().open && AtLamp(0) && AtLamp(1));
            if(guest)hunt.Driven=new HuntInput{interact=true};
            yield return Until("owner consent",()=>Player(1).notice=="watch.host" || Watch().Awake);
            if(!guest)
            {
                Check(!Watch().Awake,"Guest activated patrol");
                hunt.Driven=new HuntInput{interact=true};
            }
            yield return Until("keeper invited",()=>Watch().Awake);
            if(guest)hunt.Driven=new HuntInput{interact=true};
            yield return Until("coast patrol",()=>Watch().keepers==3 && Watch().Playing);
            Debug.Log($"PAIR_THREAT_READY seat={hunt.Local} first={Watch().Singer}");
            int initial=Traveler.ore;
            int witnessed=0,offenses=0;
            float start=Time.realtimeSinceStartup;
            int last=-1;
            var periods=new float[4096];
            int samples=0;
            double lastFrame=Time.realtimeSinceStartupAsDouble;
            int maxBytes=0;
            while(Watch().Awake && Time.realtimeSinceStartup-start<65)
            {
                double now=Time.realtimeSinceStartupAsDouble;
                if(samples<periods.Length)periods[samples++]=(float)((now-lastFrame)*1000);
                lastFrame=now;
                maxBytes=Mathf.Max(maxBytes,hunt.Link.LastBytes);
                var w=Watch();
                if(!w.Playing)
                {
                    hunt.Driven=default;
                    yield return Wait(1);
                    continue;
                }
                int k=w.Singer;
                var e=hunt.State.fight.enemies[k];
                FrameVisitor(k,e);
                if(last!=k)
                {
                    Debug.Log($"PAIR_THREAT_VISIT seat={hunt.Local} k={k} hp={e.hp} crew={w.crew} time={hunt.State.time:F2}");
                    witnessed|=1<<k;
                    last=k;
                }
                hunt.Driven=FaceWatch(k,e,true);
                if(e.hits>0 && (offenses&(1<<k))==0)
                {
                    offenses|=1<<k;
                    yield return Still("paired-"+k,1);
                }
                yield return Wait(1);
            }
            hunt.Driven=default;
            Check(!Watch().Awake && Watch().tours==1 && witnessed==(1<<7|1<<8|1<<9) &&
                Watch().stamps[0].credit==1 && Watch().stamps[1].credit==1 && Traveler.ore==initial,"Paired ledger");
            System.Array.Sort(periods,0,samples);
            Debug.Log($"PAIR_THREAT_TIMING seat={hunt.Local} samples={samples} medianMs={periods[samples/2]:F2} p95Ms={periods[samples*95/100]:F2} maxBytes={maxBytes} captures=3");
            Debug.Log($"PAIR_THREAT_END seat={hunt.Local} series={hunt.State.fight.duel[0].series}/{hunt.State.fight.duel[1].series} bytes={hunt.Link.LastBytes} ping={hunt.Link.Ping}");
            Check(hunt.State.fight.duel[0].series>0 && hunt.State.fight.duel[1].series>0,"Silent combat partner");
            if(guest)
            {
                hunt.Driven=new HuntInput{mark=true};
                yield return Until("award acknowledged",()=>hunt.State.markOwner==1);
                hunt.Link.Disconnect();
                yield return Until("same ledger",()=>hunt.Link.Connected && hunt.State.markOwner==0,21);
            }
            else
            {
                yield return Until("guest away",()=>!Player(1).active,17);
                hunt.State.markOwner=0;
                Check(hunt.Save(),"Save outstanding credit");
                yield return Until("guest returned",()=>Player(1).active,21);
            }
            Check(Watch().stamps[hunt.Local].credit==1 && Traveler.ore==initial,"Changed credit on reconnect");

            float at=Time.realtimeSinceStartup;
            while((Traveler.pos.Flat()-Lamp).sqrMagnitude>1.23f && Time.realtimeSinceStartup-at<8)
            {
                hunt.Driven=new HuntInput{move=(Lamp-Traveler.pos.Flat()).normalized};
                yield return Wait(1);
            }
            hunt.Driven=default;
            yield return Until("together at chimes",()=>AtLamp(0) && AtLamp(1));
            yield return Wait(6);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("two personal stamps",()=>Watch().stamps[0].credit==0 && Watch().stamps[1].credit==0);
            hunt.Driven=new HuntInput{interact=true};
            yield return Wait(17);
            Check(Traveler.ore==initial+2 && Watch().tours==1 &&
                Watch().stamps[0].tools==1<<Player(0).weapon && Watch().stamps[1].tools==1<<Player(1).weapon &&
                Watch().stamps[0].tools!=Watch().stamps[1].tools && hunt.State.Valid(),"Duplicate or mixed stamps");
            yield return Still("two-imprints",3);
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("stamp receipt",()=>hunt.State.markOwner==1);
            Debug.Log($"PAIR_THREAT_OK seat={hunt.Local} masks={Watch().stamps[0].tools}/{Watch().stamps[1].tools} ore={Player(0).ore}/{Player(1).ore} packs={hunt.Link.Packets} ping={hunt.Link.Ping} reconnect=1");
            if(!guest)yield return Wait(37);
        }
    }
}
