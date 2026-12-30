using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using UnityEngine;
using Debug=UnityEngine.Debug;

namespace Windpost
{
    public sealed partial class BayGame
    {
        string proofDir;
        int proofFaults;
        int proofFrames;
        string phase="start";
        readonly List<string> foley=new List<string>();

        partial void BeginProof()
        {
            int i=Array.IndexOf(args,"--capture-dir");
            proofDir=i>=0 && i+1<args.Length?Path.GetFullPath(args[i+1]):Path.Combine(Application.persistentDataPath,"Proofs","Captures");
            Directory.CreateDirectory(proofDir);
            Application.logMessageReceived+=Listen;
            Debug.Log("PROOF "+proofDir+" "+Screen.width+"x"+Screen.height);
            Driven=true;
            Cursor.visible=false;
            Time.captureFramerate=Has("--measure")?0:30;
            QualitySettings.vSyncCount=0;
            Application.targetFrameRate=-1;
            StartCoroutine(Guarded(RunProof()));
        }

        void Listen(string msg,string trace,LogType type)
        {
            if(type==LogType.Exception || type==LogType.Error || type==LogType.Assert)
            {
                proofFaults++;
                if(proofFaults>6)Application.Quit(1);
            }
        }

        IEnumerator Guarded(IEnumerator test)
        {
            var stack=new Stack<IEnumerator>();
            stack.Push(test);
            while(stack.Count>0)
            {
                var step=stack.Peek();
                object value=null;
                try
                {
                    if(!step.MoveNext()){stack.Pop();continue;}
                    value=step.Current;
                }
                catch(Exception e)
                {
                    Debug.LogError("PROOF STOP "+phase+": "+e);
                    break;
                }
                if(value is IEnumerator run)stack.Push(run);
                else yield return value;
            }
            Application.logMessageReceived-=Listen;
            Debug.Log("PROOF_END errors="+proofFaults+" frames="+proofFrames);
            Application.Quit(proofFaults>0?1:0);
        }

        static void Check(bool condition,string label)
        {
            if(!condition)throw new InvalidOperationException(label);
        }

        IEnumerator RunProof()
        {
            yield return Wait(12);
            Debug.Log("AUDIO ready="+sound.Prepared+" sampleRate="+AudioSettings.outputSampleRate);
            if(Has("--hunt-cast"))yield return CastProof();
            else if(Has("--tide-reel"))yield return TideReel();
            else if(Has("--tide-proof"))yield return TideProof();
            else if(Has("--hunt-director"))yield return DirectorProof();
            else if(Has("--hunt-portraits"))yield return PortraitChecks();
            else if(Has("--hunt-tidepad"))yield return TidePadProof();
            else if(Has("--hunt-voyages"))yield return VoyageProof();
            else if(Has("--hunt-starfall"))yield return StarfallProof();
            else if(Has("--hunt-outfits"))yield return HuntOutfits();
            else if(Has("--hunt-gear"))yield return HuntGearProof();
            else if(Has("--hunt-host-housing") || Has("--hunt-guest-housing"))yield return HuntHousingPair();
            else if(Has("--hunt-host-voyagers") || Has("--hunt-guest-voyagers"))yield return HuntSailingPair();
            else if(Has("--hunt-host-netters") || Has("--hunt-guest-netters"))yield return HuntFishingPair();
            else if(Has("--hunt-host-market") || Has("--hunt-guest-market"))yield return HuntMarketPair();
            else if(Has("--hunt-host-lamps") || Has("--hunt-guest-lamps"))yield return HuntLampsPair();
            else if(Has("--hunt-host-survey") || Has("--hunt-guest-survey"))yield return HuntChartPair();
            else if(Has("--hunt-host-nightmeal") || Has("--hunt-guest-nightmeal"))yield return HuntMealPair();
            else if(Has("--hunt-host-flood") || Has("--hunt-guest-flood"))yield return HuntFloodPair();
            else if(Has("--hunt-host-sluice") || Has("--hunt-guest-sluice"))yield return HuntSluicePair();
            else if(Has("--hunt-host-quarters") || Has("--hunt-guest-quarters"))yield return HuntQuartersPair();
            else if(Has("--hunt-host-keepcheck") || Has("--hunt-guest-keepcheck"))yield return PairKeepCheck();
            else if(Has("--hunt-host-aisle") || Has("--hunt-guest-aisle"))yield return PairAisle();
            else if(Has("--hunt-host-dockfix") || Has("--hunt-guest-dockfix"))yield return HuntDockFixPair();
            else if(Has("--hunt-host-spire") || Has("--hunt-guest-spire"))yield return PairSpire();
            else if(Has("--hunt-host-strike") || Has("--hunt-guest-strike"))yield return HuntStrikePair();
            else if(Has("--hunt-host-stormtide") || Has("--hunt-guest-stormtide"))yield return HuntStormTidePair();
            else if(Has("--hunt-host-roads") || Has("--hunt-guest-roads"))yield return HuntRoadsPair();
            else if(Has("--hunt-host-threat") || Has("--hunt-guest-threat"))yield return HuntThreatPair();
            else if(Has("--hunt-host-forge") || Has("--hunt-guest-forge"))yield return HuntForgePair();
            else if(Has("--hunt-motion"))yield return HuntMotionProof();
            else if(Has("--hunt-threat"))yield return HuntThreatProof();
            else if(Has("--hunt-porters"))yield return HuntPorters();
            else if(Has("--hunt-berths"))yield return HuntBerths();
            else if(Has("--hunt-stormtide"))yield return HuntStormTide();
            else if(Has("--hunt-guilds"))yield return HuntGuilds();
            else if(Has("--hunt-wayback"))yield return HuntWayBack();
            else if(Has("--hunt-roads"))yield return HuntRoads();
            else if(Has("--hunt-strike"))yield return HuntStrikeProof();
            else if(Has("--hunt-spindles"))yield return HuntSpindles();
            else if(Has("--hunt-rigback"))yield return HuntRigback();
            else if(Has("--hunt-dockfix"))yield return HuntDockFix();
            else if(Has("--hunt-spire"))yield return HuntSpire();
            else if(Has("--hunt-lookout"))yield return QuayRevisit();
            else if(Has("--hunt-keepback"))yield return KeepReturn();
            else if(Has("--hunt-keepcheck"))yield return KeepRevisit();
            else if(Has("--hunt-table"))yield return HuntTableProof();
            else if(Has("--hunt-nightcaps"))yield return HuntNightcaps();
            else if(Has("--hunt-quarters"))yield return HuntQuarters();
            else if(Has("--hunt-floodcheck"))yield return HuntFloodProof();
            else if(Has("--hunt-sluice"))yield return HuntSluice();
            else if(Has("--hunt-counter"))yield return HuntCounter();
            else if(Has("--hunt-anvil"))yield return HuntAnvil();
            else if(Has("--hunt-kitchen"))yield return HuntKitchen();
            else if(Has("--hunt-survey"))yield return HuntSurvey();
            else if(Has("--hunt-daywatch"))yield return HuntDaywatch();
            else if(Has("--hunt-sky"))yield return HuntSky();
            else if(Has("--hunt-seal"))yield return HuntSeal();
            else if(Has("--hunt-lamps"))yield return HuntLamps();
            else if(Has("--hunt-trade"))yield return HuntTrade();
            else if(Has("--hunt-rod"))yield return HuntRod();
            else if(Has("--hunt-sailing"))yield return HuntSailing();
            else if(Has("--hunt-locks"))yield return HuntLocks();
            else if(Has("--hunt-estate"))yield return HuntEstate();
            else if(Has("--hunt-album"))yield return HuntAlbumProof();
            else if(Has("--hunt-foundry"))yield return HuntFoundry();
            else if(Has("--hunt-craft"))yield return HuntCraftProof();
            else if(Has("--hunt-house"))yield return BuildHouseProof();
            else if(Has("--hunt-gesture"))yield return HuntGestureProof();
            else if(Has("--hunt-knot"))yield return HuntKnot();
            else if(Has("--hunt-marsh"))yield return HuntMarsh();
            else if(Has("--hunt-wilds"))yield return HuntWildsProof();
            else if(Has("--hunt-land"))yield return HuntLand();
            else if(Has("--hunt-tempo"))yield return SwordSchool();
            else if(Has("--hunt-crew") || Has("--hunt-successor"))yield return CrewProof();
            else if(Has("--hunt-owner") || Has("--hunt-contender"))yield return WriterLease();
            else if(Has("--hunt-meter"))yield return HuntMeter();
            else if(Has("--hunt-coast"))yield return HuntCoast();
            else if(Has("--hunt-tools"))yield return HuntTools();
            else if(Has("--hunt-host") || Has("--hunt-guest") || Has("--hunt-host-reload") || Has("--hunt-guest-reload"))yield return HuntPair();
            else if(Has("--hunt") || Has("--hunt-reload"))yield return HuntTrail();
            else if(Has("--measure"))yield return Measure();
            else if(Has("--qa-make"))yield return MakeProof();
            else if(Has("--qa-open"))yield return ReadProof();
            else if(Has("--qa-legacy"))yield return LegacyProof();
            else if(Has("--film") || Has("--rehearse"))yield return Film();
            else yield return Photos();
        }

        IEnumerator Wait(int frames)
        {
            for(int i=0;i<frames;i++)
            {
                yield return new WaitForEndOfFrame();
                if(Has("--film"))
                {
                    var frame=ScreenCapture.CaptureScreenshotAsTexture();
                    File.WriteAllBytes(Path.Combine(proofDir,proofFrames.ToString("D5")+".jpg"),frame.EncodeToJPG(94));
                    Destroy(frame);
                }
                proofFrames++;
            }
        }

        IEnumerator Still(string name,int hold=5)
        {
            phase=name;
            yield return Wait(hold);
            var image=ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(proofDir,name+".png"),image.EncodeToPNG());
            Destroy(image);
            Debug.Log($"SNAP {name} frame={proofFrames} pos={lens.transform.position} fps={1f/Time.smoothDeltaTime:F1}");
        }

        void Tap(string id)
        {
            var pixel=ui.Center(id);
            Pointer(pixel,true,true,false,Vector2.zero,false,false,0,false,false);
            Pointer(pixel,false,false,true,Vector2.zero,false,false,0,false,false);
            Debug.Log($"BUTTON {id} -> {page}");
        }

        IEnumerator Photos()
        {
            Recent=0;
            yield return Still("01-title",16);
            Tap("gallery");
            yield return Still("02-gallery",8);
            for(int i=1;i<9;i++)
            {
                gallery.Show(i);
                yield return Still("collection-"+gallery.Label,4);
            }
            gallery.Show(9);
            yield return Still("03-courier");
            gallery.Show(10);
            yield return Still("04-cat");
            gallery.ToggleClay();
            yield return Still("05-clay");
            gallery.ToggleClay();
            foreach(var sample in new[]{12,15,18,19,22,23,28,31,33,36,38})
            {
                gallery.Show(sample);
                yield return Still("collection-"+gallery.Label,4);
            }
            Tap("back");
            yield return Wait(3);
            Tap("new");
            Array.Clear(Slots,0,Slots.Length);
            yield return Still("06-slots");
            Tap("slot/1");
            if(Confirm==1)Tap("slot/1");
            yield return Still("07-new");
            Tap("create");
            Check(page==Page.Play,"New world failed");
            prefs.pace=0;
            yield return Still("08-build",10);
            Tap("tool/1");
            yield return Still("09-houses");
            Tap("tool/5");
            yield return Still("10-garden");
            Tap("tool/0");
            Tap("switch");
            yield return Still("11-resident",56);
            if(Prompt=="pet")Interact();
            yield return Still("12-orange",23);
            yield return Wait(44);
            var office=State.map.lots.Find(o=>o.kind==Kind.PostOffice);
            hero.GoInside(office);
            view.SetLook(0,8);
            Hidden=true;
            yield return Still("13-room",14);
            view.SetLook(-44,8);
            yield return Still("14-counter");
            hero.GoOutside();
            foreach(var kind in new[]{Kind.Cottage,Kind.Windmill})
            {
                var home=State.map.lots.Find(lot=>lot.kind==kind);
                hero.GoInside(home);
                view.SetLook(0,7.25f);
                yield return Still("hall-"+kind,13);
                hero.Warp(hero.room.Center+new Vector3(0,.09f,-.8f),0);
                view.SetLook(167,4.25f);
                yield return Still("door-"+kind,7);
                hero.GoOutside();
            }
            view.SetLook(-26,7.5f);
            var span=world.field.spans[0];
            hero.Warp(span.line[span.line.Length-3]+Vector3.up*.023f,127);
            yield return Still("15-bridge",23);
            Act("switch");
            view.Home();
            yield return Wait(67);
            Hidden=true;
            for(int i=0;i<4;i++)
            {
                State.zoom=i==2?51:64;
                State.heading=new[]{-12f,20,-31,8}[i];
                State.elevation=new[]{29f,38,19,28}[i];
                ChangeTime(new[]{14.9f,9.9f,16.9f,20.9f}[i],i);
                yield return Still("season"+i,18);
            }
            State.heading=-13; State.zoom=59;
            ChangeTime(18.27f,0);
            yield return Still("dusk",21);
            State.weather=1;
            yield return Still("rain",24);
            State.weather=0;
            if(State.mail.Count==0)yield return Wait(260);
            Act("mail");
            yield return Still("letter");
            if(State.mail.Count>0)Act("read");
            Act("back");
            Act("help");yield return Still("help");
            Back();Act("settings");yield return Still("settings");
        }

        IEnumerator MakeProof()
        {
            NewTown(1,0,false,116);
            prefs.pace=0;
            yield return Wait(5);
            Stroke Add(Ink ink,params Vector2[] points)
            {
                brush.Line(ink);brush.Begin(points[0],true);
                for(int j=1;j<points.Length;j++)brush.Hover(points[j],true);
                Check(brush.Release(points[points.Length-1],true),"Stroke: "+ink+" "+brush.note);
                return State.map.strokes[State.map.strokes.Count-1];
            }
            void Place(Kind kind,float x,float z,float dx=0,float dz=0)
            {
                brush.Select(kind);
                brush.Begin(new Vector2(x,z),true);
                Check(brush.Release(new Vector2(x+dx,z+dz),true),"Prop: "+kind+" "+brush.note);
            }
            Place(Kind.Cottage,-11,-8,5.8f,4.9f);
            Place(Kind.Court,5,-10,7.3f,6.4f);
            Place(Kind.Windmill,8,7);
            Place(Kind.Postbox,-7,-1.4f);
            Place(Kind.Bench,6,1.35f);
            Place(Kind.Lamp,8.4f,1.75f);
            Place(Kind.Cherry,-8,5);
            Place(Kind.Meadow,4.5f,4.6f);
            Add(Ink.Stream,new Vector2(-2,-32),new Vector2(.93f,-13),Vector2.zero,new Vector2(-1,10),new Vector2(3,33));
            Vector2 left=new Vector2(-6,0),right=-left;
            Check(world.field.Route(left,right).Length==0,"Isolated river");
            Add(Ink.Path,left,Vector2.zero,right);
            Check(world.field.spans.Count==1,"Missing crossing");
            ChangeTime(18.28f,2);
            yield return Still("qa-dusk",16);
            ChangeTime(21.4f,3);
            yield return Still("qa-night",9);
            State.spawn=left;
            Act("switch");
            view.SetLook(-90,12);
            yield return Wait(57);
            yield return Travel(right,true);
            Check(hero.Nearby(life.CatPosition)=="use_bench","Missing bench interaction");
            Interact();Check(hero.Seated,"Could not sit");yield return Wait(8);
            Interact();Check(!hero.Seated,"Could not stand");
            Act("switch");
            yield return Wait(52);
            brush.Choose(Tool.Erase);
            brush.Begin(Vector2.zero,true);
            Check(brush.Release(Vector2.zero,true),"Cut failed");
            Check(world.field.spans.Count==0 && world.field.Route(left,right).Length==0,"Stale cut");
            Add(Ink.Raise,new Vector2(-6,11));
            Add(Ink.Path,new Vector2(-8,1.8f),new Vector2(-2,.5f),new Vector2(3,2.7f),new Vector2(6,3.24f));
            Check(world.field.spans.Count==1,"Second crossing");
            saving=44.997f;
            yield return Wait(6);
            Check(saving<2 && files.Open(1)!=null,"Autosave failed");
            Check(Save(false),"Disk write failed");
            File.WriteAllText(Path.Combine(proofDir,"original.json"),JsonUtility.ToJson(State));
            NewTown(2,2,true,913);
            yield return Wait(3);
            Act("switch");
            yield return Wait(56);
            Interact();
            Check(State.affinity==1,"Cat did not respond: "+Prompt);
            yield return Wait(36);
            Act("switch");yield return Wait(55);
            Check(Save(false),"Second slot save failed");
            Debug.Log("QA_CREATED lots="+State.map.lots.Count+" affinity="+State.affinity);
        }

        IEnumerator ReadProof()
        {
            Check(Open(2) && State.affinity==1 && State.layout==2,"Slot two lost");
            yield return Wait(6);
            Check(Open(1),"Slot one missing");
            string original=File.ReadAllText(Path.Combine(proofDir,"original.json"));
            Check(JsonUtility.ToJson(State)==original,"World data changed");
            Check(State.season==3 && State.map.strokes.Count>3 && world.field.spans.Count==1,"Map not restored");
            int nodes=world.field.Route(new Vector2(-6,0),new Vector2(6,0)).Length;
            Check(nodes>0,"Path not restored");
            yield return Still("qa-reloaded",12);
            Debug.Log($"QA_RELOADED all_fields=equal route={nodes} lots={State.map.lots.Count} letters={State.mail.Count}");
        }

        IEnumerator LegacyProof()
        {
            for(int i=1;i<=2;i++)
            {
                var path=Path.Combine(proofDir,$"Imported-{i}.json");
                var record=JsonUtility.FromJson<Town>(File.ReadAllText(path));
                Check(record.legacyRock.Length==Field.Count,"Missing height grid");
                Make(record,0);
                Show(Page.Play);
                prefs.pace=0;
                Check(State.map.lots.Count==(i==1?40:95),"Legacy lots");
                Debug.Log($"QA_LEGACY slot={i} objects={State.map.lots.Count} strokes={State.map.strokes.Count} bridges={world.field.spans.Count} mail={State.mail.Count}");
                yield return Still("legacy"+i,25);
            }
        }

        IEnumerator Travel(Vector2 to,bool crossing)
        {
            int contacts=0;
            for(int i=0;i<255;i++)
            {
                var offset=to-hero.Flat;
                if(i%42==0) Debug.Log($"STEP i={i} pos={hero.Position} speed={hero.Motion:F2} dt={Time.deltaTime:F4} src={Time.unscaledDeltaTime:F4}");
                if(offset.magnitude<.17f)break;
                DrivenWish=offset.normalized;
                yield return Wait(1);
                if(world.field.Ground(hero.Flat)<0 && hero.OnGround && hero.Position.y>.36f)contacts++;
            }
            DrivenWish=Vector2.zero;
            yield return Wait(8);
            Debug.Log($"QA_WALK end={hero.Position} on_deck={contacts}");
            Check((to-hero.Flat).magnitude<.5f,"Blocked on the way to "+to);
            if(crossing)Check(contacts>5,"No bridge contact");
        }

        IEnumerator Measure()
        {
            NewTown(3,0,true,116);
            prefs.pace=1;
            foreach(string tag in new[]{"overview","walk","night","balanced","low"})
            {
                if(tag=="walk")Act("switch");
                if(tag=="night"){Act("switch");view.Home();ChangeTime(21,0);}
                if(tag=="balanced"){ChangeTime(14.9f,1);prefs.quality=1;lighting.SetQuality(1);}
                if(tag=="low"){prefs.quality=0;lighting.SetQuality(0);}
                QualitySettings.vSyncCount=0; Application.targetFrameRate=-1;
                yield return Wait(80);
                var watch=Stopwatch.StartNew();
                var ms=new List<double>();
                double end=0;
                for(int i=0;i<300;i++)
                {
                    if(hero.Walking)view.Orbit(new Vector2(1.26f,0));
                    else State.heading+=.055f;
                    yield return Wait(1);
                    double now=watch.Elapsed.TotalMilliseconds;
                    ms.Add(now-end);end=now;
                }
                ms.Sort();
                Debug.Log($"METER tag={tag} level={prefs.quality} n={ms.Count} fps={1000*ms.Count/end:F2} median={ms[150]:F2}ms p95={ms[285]:F2}ms p99={ms[297]:F2}ms");
            }
        }
    }
}
