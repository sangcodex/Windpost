using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntOutfits()
        {
            Tap("hunt");
            yield return Wait(5);
            var stance=hunt.Combat.Stance(0);
            var body=hunt.Bodies[0];
            var duel=hunt.State.fight.duel[0];
            float maxGrip=0,maxTip=0;
            int checks=0;
            var previous=body.Joint("Head").GetComponent<MeshFilter>().sharedMesh;
            for(int i=0;i<6;i++)
            {
                hunt.Select(i%5,i%5,i);
                yield return Still("look-"+i,9);
                CheckStarfallModel(0);
                var head=body.Joint("Head").GetComponent<MeshFilter>().sharedMesh;
                Check(i==0 || previous!=head,"Head not changed");
                previous=head;
                Traveler.yaw=15;
                yield return Still("turn-"+i,4);
                for(int k=0;k<24;k++)
                {
                    Traveler.yaw=k*15;
                    yield return Wait(1);
                    float gap=stance.Offset(i);
                    maxGrip=Max(gap,maxGrip);
                    var item=stance.Held(i,false);
                    var screen=lens.WorldToViewportPoint(item.position+item.up*Length[i]);
                    Check(screen.x>.432f && screen.x<1 && screen.y>.15f && screen.y<1,
                        $"Portrait clipped weapon={i} angle={Traveler.yaw} screen={screen}");
                }
                Traveler.yaw=190;
                duel.strike=i;
                if(Missile(i))
                {
                    duel.cut=Cut.Draw;duel.charge=1;duel.age=.8f;
                    yield return Still("prime-"+i);
                    maxGrip=Max(maxGrip,stance.Offset(i));
                    foreach(Cut cut in new[]{Cut.Slash,Cut.Back,Cut.Point,Cut.Crush})
                    {
                        duel.cut=cut;
                        duel.age=Timing(cut,i).start;
                        duel.charge=cut==Cut.Crush?1:0;
                        yield return Wait(1);
                        var muzzle=body.root.TransformPoint(HuntGrip.Launch(cut,i,duel.charge));
                        maxTip=Max(maxTip,Vector3.Distance(stance.Launch(i),muzzle));
                        checks++;
                    }
                }
                else
                {
                    for(Cut cut=Cut.Slash;cut<=Cut.Plunge;cut++)
                    {
                        duel.cut=cut;
                        var timing=Timing(cut,i);
                        for(int j=0;j<=16;j++)
                        {
                            duel.age=Lerp(timing.start,timing.end,j/16f);
                            yield return Wait(1);
                            maxGrip=Max(maxGrip,stance.Offset(i));
                            for(int side=0;side<(i==Twins?2:1);side++)
                            {
                                var live=stance.Held(i,side==1);
                                Blade(cut,i,timing.Flow(duel.age),out _,out var tip,side==1);
                                float error=Vector3.Distance(live.position+live.up*Length[i],body.root.TransformPoint(tip));
                                maxTip=Max(maxTip,error);
                                if(error>.002f)
                                    Debug.Log($"GRIP_MISS weapon={i} cut={cut} step={j} side={side} error={error:F5}");
                                checks++;
                            }
                        }
                    }
                    duel.cut=Cut.Guard;duel.age=.2f;
                    yield return Still("brace-"+i);
                    maxGrip=Max(maxGrip,stance.Offset(i));
                }
                duel.cut=Cut.Idle;duel.age=duel.charge=0;
            }
            Debug.Log($"GRIP_CHECK samples={checks} max_axis_m={maxGrip:F6} max_tip_m={maxTip:F6}");
            Check(maxGrip<.002f && maxTip<.002f,"Wrist or blade offset");
            hunt.Select(1,2,5);
            hunt.Begin(false,false,false);
            yield return Wait(18);
            Check(Traveler.role==1 && Traveler.appearance==2 && Traveler.weapon==5 && hunt.Save(),"Loadout not persisted");
            hunt.Leave();yield return Wait(8);
            Tap("hunt");
            yield return Wait(5);
            Check(Traveler.role==1 && Traveler.appearance==2 && Traveler.weapon==5,"Preview after reload");
            hunt.Select(0);
            hunt.Begin(true,false,false);
            yield return Wait(10);
            Check(Traveler.role==1 && Traveler.appearance==2 && Traveler.weapon==5,"Resume overwrote equipment");
            var filter=hunt.Bodies[0].Joint("Head").GetComponent<MeshFilter>();
            var close=filter.sharedMesh;
            hunt.Bodies[0].Detail(1);
            Check(filter.sharedMesh!=close,"Distant mesh missing");
            hunt.Bodies[0].Detail(100);
            Check(filter.sharedMesh==close,"Near mesh missing");
            yield return Still("loadout");
            yield return StarfallOutfits();
            Debug.Log($"RUNE_OUTFITS_OK samples={checks} looks=5 arms=6 max_axis_m={maxGrip:F6} max_tip_m={maxTip:F6} lod=1 disk=1");
        }

        static bool CrewSurface(Transform item)
        {
            foreach(var renderer in item.GetComponentsInChildren<MeshRenderer>())
            {
                var filter=renderer.GetComponent<MeshFilter>();
                if(renderer.enabled && !renderer.forceRenderingOff && renderer.gameObject.activeInHierarchy &&
                    filter && filter.sharedMesh && filter.sharedMesh.vertexCount>0)return true;
            }
            return false;
        }

        static void CheckCrewParts(Pose body,GameObject template)
        {
            var parts=template.GetComponentsInChildren<MeshFilter>(true);
            Check(parts.Length==37,"Incomplete costume "+template.name);
            foreach(var expected in parts)
            {
                var joint=body.Joint(expected.name);
                string label=template.name+"/"+expected.name;
                var parent=expected.transform.parent;
                Check(joint && joint.parent==(parent==template.transform?body.root:body.Joint(parent.name)),
                    "Detached joint "+label);
                Check((joint.localPosition-expected.transform.localPosition).sqrMagnitude<.000001f,
                    "Misaligned rig pivot "+label);
                var filter=joint.GetComponent<MeshFilter>();
                var renderer=joint.GetComponent<MeshRenderer>();
                Check(filter && filter.sharedMesh && filter.sharedMesh==expected.sharedMesh &&
                    filter.sharedMesh.vertexCount>0,"Stale or private mesh "+label);
                Check(renderer && renderer.enabled && renderer.sharedMaterial,"Invisible garment "+label);
                if(expected.name is "Head" or "Blink" or "Spine" or "HandL" or "HandR" or "FootL" or "FootR")
                    Check(renderer.gameObject.activeInHierarchy && !renderer.forceRenderingOff,"Hidden joint "+label);
            }
        }

        // Compare the live instance first. Forcing a detail switch alone could mask a stale mesh.
        void CheckCrewModel(int seat)
        {
            int index=hunt.VisibleAppearance(seat);
            var body=hunt.Bodies[seat];
            string key=HunterLivery.Key(index);
            string folder=index<StarfallWardrobe.LegacyCount?"Hunters/":"Hunters/Crew/";
            Check(key==folder+Path.GetFileName(StarfallWardrobe.Look(index).Prefab),"Wrong travel identity "+index);
            var near=Art.Prefab(key);
            var far=Art.Prefab(key+"_Far");
            Check(body.root.gameObject.activeInHierarchy && body.Joint("Body").parent==body.root &&
                !body.root.GetComponentInChildren<ExpeditionKit>(true),"Stale crew instance "+key);
            var head=body.Joint("Head").GetComponent<MeshFilter>();
            var original=head.sharedMesh;
            bool distant=original==Art.Find(far.transform,"Head").GetComponent<MeshFilter>().sharedMesh;
            CheckCrewParts(body,distant?far:near);
            body.Detail(distant?10000:0);
            Check(head.sharedMesh!=original,"Missing alternate LOD "+key);
            CheckCrewParts(body,distant?near:far);
            body.Detail(distant?0:10000);
            Check(head.sharedMesh==original,"Failed to restore LOD "+key);
        }

        void CheckStarfallModel(int seat)
        {
            if(!hunt.Bodies[seat].expedition.Kit)
            {
                CheckCrewModel(seat);
                return;
            }
            Check(hunt.VisibleAppearance(seat)>=StarfallWardrobe.LegacyCount,"Unexpected featured character");
            string path=StarfallWardrobe.Look(hunt.VisibleAppearance(seat)).Prefab;
            string expected=path.Substring(path.LastIndexOf('/')+1);
            var root=hunt.Bodies[seat].root;
            var active=root.Find(expected);
            Check(active && active.gameObject.activeInHierarchy,"Missing actor "+expected);
            foreach(string part in new[]{"Mantle","Portrait","Distant"})
            {
                var node=active.Find(part);
                Check(node,"Missing skin "+expected+"/"+part);
                var renderer=node.GetComponent<SkinnedMeshRenderer>();
                Check(renderer && renderer.sharedMesh && renderer.bones.Length>0,
                    "Unbound skin "+expected+"/"+part);
                foreach(var bone in renderer.bones)Check(bone,"Missing bone "+expected+"/"+part);
            }
            foreach(Transform child in root)
                Check(child==active || !child.gameObject.activeSelf || !child.Find("Mantle"),"Stale actor "+child.name);
        }

        float CheckFittingBlades(int preview)
        {
            var stance=hunt.Combat.Stance(0);
            var body=hunt.Bodies[0];
            var actor=body.expedition;
            bool named=actor.Kit;
            bool signature=named && StarfallWardrobe.Look(preview).Weapon==Twins;
            Check(!stance.Carried && hunt.VisibleAppearance(0)==preview &&
                hunt.VisibleAppearance(1)==hunt.State.players[1].appearance &&
                Traveler.appearance==StarfallWardrobe.Drift && Traveler.weapon==Twins &&
                Traveler.gear.revision==0,"Preview changed loadout or peer");
            CheckStarfallModel(0);
            Check(stance.Offset(Twins)<.002f,"Raised offhand lost grip "+preview);
            if(named)Check(actor.Blade(0).gameObject.activeInHierarchy==signature,"Wrong signature blade");
            if(signature)Check(actor.Blade(1).gameObject.activeInHierarchy,"Missing offhand blade");
            for(int side=0;side<2;side++)
            {
                var tool=stance.Held(Twins,side==1);
                Check(CrewSurface(tool)!=signature,"Missing or duplicate standard blade");
            }
            return body.root.InverseTransformPoint(stance.Held(Twins,true).position).y;
        }

        void CheckAwardSets()
        {
            var state=new HuntState{stage=1};
            var kit=state.wardrobe;
            int fresh=kit.skins;
            Check(state.Valid() && !kit.Valid(-1) && !kit.Valid(11),"Story bounds");
            kit.skins=fresh|(1<<StarfallWardrobe.Evelyn);
            Check(!state.Valid(),"Missing matching ferry reward");
            state.stage=6;
            kit.skins=fresh|(1<<StarfallWardrobe.Meteor);
            Check(!state.Valid(),"Missing earlier awards");
            kit.Discover(state.stage);
            Check(state.Valid() && kit.Initial(StarfallWardrobe.Lyssia)==StarfallWardrobe.Look(StarfallWardrobe.Lyssia).Role,
                "Missing guest fallback");
            state.players[1].appearance=StarfallWardrobe.Lyssia;
            Check(!state.Valid(),"Locked guest appearance");
            state.players[1].appearance=StarfallWardrobe.Meteor;
            state.version=4;
            kit.skins=((1<<StarfallWardrobe.Lyssia)-1)|(1<<StarfallWardrobe.Meteor);
            Check(state.UpgradeFourthEdition() && state.Valid() && kit.Owns(StarfallWardrobe.MoonRose) &&
                state.players[1].appearance==StarfallWardrobe.Meteor,"Fourth edition reward repair");
            Debug.Log("STARFALL_AWARDS_OK partial=declined lockedSeat=declined fourth=restored");
        }

        void CheckCrewPreview()
        {
            Check(Trial && Has("--hunt-outfits"),"Isolated outfit archive required");
            string path=Path.Combine(Application.persistentDataPath,"Proofs","Outfits","Seats");
            using var archive=new HuntArchive(path);
            archive.Acquire();
            string valid=JsonUtility.ToJson(new HuntBook{world=hunt.State});
            var damaged=JsonUtility.FromJson<HuntBook>(valid);
            damaged.world.players[0].appearance=StarfallWardrobe.Drift;
            damaged.world.players[1].appearance=StarfallWardrobe.Lyssia;
            string invalid=JsonUtility.ToJson(damaged);
            Check(!damaged.world.Valid() && hunt.State.Valid(),"Unexpected preview fixture");
            File.WriteAllText(archive.FileName,invalid);
            File.WriteAllText(archive.FileName+".bak",valid);
            var preview=archive.Inspect();
            Check(preview.world?.players[0].appearance==Traveler.appearance &&
                preview.world.players[1].appearance==hunt.State.players[1].appearance &&
                File.ReadAllText(archive.FileName)==invalid && File.ReadAllText(archive.FileName+".bak")==valid,
                "Preview ignored locked guest or rewrote archive");
            Debug.Log("STARFALL_SEATS_OK lockedGuest=declined backup=1 readOnly=1");
        }

        void CheckThirdEdition()
        {
            string path=Path.Combine(Application.persistentDataPath,"Proofs","Outfits","Migration");
            Check(Trial && Has("--hunt-outfits"),"Isolated outfit archive required");
            using var archive=new HuntArchive(path);
            archive.Acquire();
            var legacy=JsonUtility.FromJson<HuntState>(JsonUtility.ToJson(hunt.State));
            legacy.version=3;
            legacy.stage=10;
            string text=JsonUtility.ToJson(new HuntBook{world=legacy});
            text=text.Replace("\"wardrobe\":"+JsonUtility.ToJson(legacy.wardrobe)+",","");
            Check(!text.Contains("\"wardrobe\""),"Legacy fixture has ownership fields");
            File.WriteAllText(archive.FileName,text);
            var upgraded=archive.Load(hunt.World.field.Ground);
            bool preserved=false;
            foreach(var file in Directory.GetFiles(path,"quay.json.v3-*"))
                if(File.ReadAllText(file)==text)preserved=true;
            Check(preserved && archive.Upgraded && !archive.NeedsSiteProtection &&
                upgraded.wardrobe.Owns(StarfallWardrobe.Lyssia) &&
                upgraded.players[0].appearance==Traveler.appearance && upgraded.Valid(),"Third edition loss");
        }

        void CheckFourthEdition()
        {
            Check(Trial && Has("--hunt-outfits"),"Isolated outfit archive required");
            string path=Path.Combine(Application.persistentDataPath,"Proofs","Outfits","Fourth");
            using var archive=new HuntArchive(path);
            archive.Acquire();
            var legacy=JsonUtility.FromJson<HuntState>(JsonUtility.ToJson(hunt.State));
            legacy.version=4;
            legacy.stage=0;
            legacy.guestKnown=true;
            legacy.players[0].appearance=StarfallWardrobe.Evelyn;
            legacy.players[1].appearance=StarfallWardrobe.Kael;
            legacy.wardrobe.characters=legacy.wardrobe.skins=(1<<StarfallWardrobe.Lyssia)-1;
            var book=new HuntBook{world=legacy,guest="outfits-fourth"};
            string text=JsonUtility.ToJson(book).Replace(",\"inheritedAdventure\":false","");
            Check(!text.Contains("inheritedAdventure"),"Fourth edition fixture has migration fields");
            File.WriteAllText(archive.FileName,text);
            Check(archive.Inspect().world?.players[0].appearance==StarfallWardrobe.Evelyn,"Fourth edition preview");
            var upgraded=archive.Load(hunt.World.field.Ground);
            bool preserved=false;
            foreach(var file in Directory.GetFiles(path,"quay.json.v4-*"))
                if(File.ReadAllText(file)==text)preserved=true;
            Check(preserved && archive.Upgraded && !archive.NeedsSiteProtection && upgraded.Valid(),
                "Fourth edition backup missing");
            archive.Write(upgraded);
            var restored=archive.Load(hunt.World.field.Ground);
            Check(restored.version==HuntState.Format && archive.Guest==book.guest && restored.stage==0 &&
                restored.players[0].appearance==StarfallWardrobe.Evelyn && restored.players[1].appearance==StarfallWardrobe.Kael &&
                restored.wardrobe.Owns(StarfallWardrobe.Drift) && restored.wardrobe.Owns(StarfallWardrobe.Strand) &&
                !restored.wardrobe.Owns(StarfallWardrobe.MoonRose) && restored.Valid(),"Fourth edition ownership loss");
            Debug.Log("STARFALL_COAST_OK migrated=4 backup=1 seats=2");
        }

        IEnumerator CheckSkinReuse()
        {
            int switches=0;
            var heads=new HashSet<Mesh>();
            var coats=new HashSet<Mesh>();
            var frame=hunt.Bodies[0].Joint("Spine");
            for(int pass=0;pass<5;pass++)
            {
                for(int i=StarfallWardrobe.LegacyCount;i<StarfallWardrobe.Count;i++)
                {
                    var look=StarfallWardrobe.Look(i);
                    hunt.Select(look.Role,i,look.Weapon);
                    yield return Wait(2);
                    CheckStarfallModel(0);
                    if(!hunt.Bodies[0].expedition.Kit)
                    {
                        var head=hunt.Bodies[0].Joint("Head").GetComponent<MeshFilter>().sharedMesh;
                        var coat=frame.GetComponent<MeshFilter>().sharedMesh;
                        Check(frame==hunt.Bodies[0].Joint("Spine"),"Replaced skeleton "+look.SkinId);
                        Check(heads.Add(head)==(pass==0) && coats.Add(coat)==(pass==0),
                            "Duplicate or privately instantiated garment "+look.SkinId);
                        switches++;
                        continue;
                    }
                    var actors=hunt.Bodies[0].root.GetComponentsInChildren<ExpeditionKit>(true);
                    Check(actors.Length==1,"Actor retained after changing to "+look.SkinId);
                    var reference=Resources.Load<GameObject>(look.Prefab).GetComponent<ExpeditionKit>();
                    var actor=actors[0];
                    Check(actor.garment.sharedMaterial==reference.garment.sharedMaterial &&
                        actor.face.sharedMaterial==reference.face.sharedMaterial &&
                        actor.far.sharedMaterial==reference.far.sharedMaterial &&
                        actor.face.sharedMesh==reference.face.sharedMesh &&
                        actor.garment.sharedMesh==reference.garment.sharedMesh &&
                        actor.far.sharedMesh==reference.far.sharedMesh,"Unexpected private copy "+look.SkinId);
                    switches++;
                }
            }
            Debug.Log($"STARFALL_REUSE_OK switches={switches} live=1 shared=1 crew={heads.Count}");
        }

        IEnumerator StarfallOutfits()
        {
            CheckAwardSets();
            CheckCrewPreview();
            CheckThirdEdition();
            CheckFourthEdition();
            hunt.Leave();
            yield return Wait(10);
            Tap("hunt");
            var keys=InputSystem.AddDevice<Keyboard>();
            hunt.DeviceProof=true;
            IEnumerator Press(Key key)
            {
                InputSystem.QueueStateEvent(keys,new KeyboardState(key));
                yield return Wait(2);
                InputSystem.QueueStateEvent(keys,new KeyboardState());
                yield return Wait(2);
            }
            yield return Wait(4);
            yield return Press(Key.Digit7);
            Check(Traveler.appearance==StarfallWardrobe.Strand && Traveler.weapon==Heavy,"Pick Kael");
            CheckStarfallModel(0);
            yield return Still("starfall-kael");
            yield return Press(Key.G);
            Check(hunt.State.fight.duel[0].cut==Cut.Slash,"Lobby strike preview");
            yield return Still("starfall-strike",12);
            yield return Press(Key.Digit6);
            Check(Traveler.appearance==StarfallWardrobe.Drift && Traveler.weapon==Twins,"Pick Evelyn");
            CheckStarfallModel(0);
            yield return Still("starfall-evelyn");
            hunt.Begin(false,false,false);
            yield return Wait(18);
            var state=hunt.State;
            Check(Traveler.appearance==StarfallWardrobe.Drift && state.Valid() &&
                state.wardrobe.Owns(StarfallWardrobe.Drift) && state.wardrobe.Owns(StarfallWardrobe.Strand) &&
                !state.wardrobe.Owns(StarfallWardrobe.Evelyn) && !state.wardrobe.Owns(StarfallWardrobe.Kael) &&
                state.wardrobe.Initial(StarfallWardrobe.Evelyn)==StarfallWardrobe.Drift &&
                state.wardrobe.Initial(StarfallWardrobe.Kael)==StarfallWardrobe.Strand,"Wrong starting outfits");
            Check(!state.wardrobe.Owns(StarfallWardrobe.Lyssia) &&
                !state.wardrobe.Owns(StarfallWardrobe.Meteor) &&
                !state.wardrobe.Owns(StarfallWardrobe.MoonRose),"Imported locked equipment");
            yield return Press(Key.I);
            for(int i=0;i<3;i++)yield return Press(Key.Tab);
            float initial=CheckFittingBlades(StarfallWardrobe.Drift);
            yield return Press(Key.Digit1);
            float classic=CheckFittingBlades(0);
            yield return Press(Key.Equals);
            float knight=CheckFittingBlades(StarfallWardrobe.Strand);
            if(hunt.Bodies[0].expedition.Kit)
                Check(Min(initial,knight)>classic+.07f,"Grip followed equipped outfit instead of preview");
            else Check(Abs(classic-.604f)<.04f && Abs(initial-classic)<.04f && Abs(knight-classic)<.04f,
                $"Inconsistent offhand for shared skeleton {initial:F3}/{classic:F3}/{knight:F3}");
            yield return Press(Key.Minus);
            CheckFittingBlades(StarfallWardrobe.Drift);
            yield return Press(Key.Digit9);
            CheckFittingBlades(StarfallWardrobe.MoonRose);
            Debug.Log($"STARFALL_FITTING_ARMS_OK drift={initial:F3} classic={classic:F3} strand={knight:F3}");
            yield return Press(Key.Enter);
            Check(Traveler.gear.revision==0 && Traveler.appearance==StarfallWardrobe.Drift,"Locked gear equipped");
            yield return Still("starfall-preview");
            for(int side=0;side<2;side++)
            {
                var blade=hunt.Combat.Stance(0).Held(Twins,side==1);
                var tip=lens.WorldToViewportPoint(blade.position+blade.up*Length[Twins]);
                float left=943*Min(Screen.width/1440f,Screen.height/860f)/Screen.width;
                Debug.Log($"STARFALL_FITTING side={side} x={tip.x:F3} margin={left:F3}");
                Check(tip.x>left && tip.x<.998f && tip.y>0 && tip.y<1,"Fitting room clipped blade "+side);
            }
            GearOrder Order(int id)=>new GearOrder{action=GearAction.Clothes,item=id,revision=Traveler.gear.revision};
            Check(!Order(-1).Valid && !Order(StarfallWardrobe.Count).Valid &&
                !GearRules.Apply(state,0,Order(StarfallWardrobe.Evelyn),GearPlace.Road,out _) &&
                !GearRules.Apply(state,0,Order(StarfallWardrobe.Kael),GearPlace.Road,out _) &&
                !GearRules.Apply(state,0,Order(StarfallWardrobe.Lyssia),GearPlace.Road,out _),"Invalid outfit accepted");
            yield return Press(Key.I);
            yield return Wait(9);
            CheckFittingBlades(StarfallWardrobe.Drift);
            yield return Press(Key.E);
            Check(state.stage==1 && state.wardrobe.Owns(StarfallWardrobe.Evelyn) && state.wardrobe.Owns(StarfallWardrobe.Kael) &&
                Traveler.appearance==StarfallWardrobe.Drift && !state.wardrobe.Owns(StarfallWardrobe.MoonRose),
                "Ferry unlock boundary");
            yield return Still("starfall-ferry",4);
            yield return Press(Key.I);
            for(int i=0;i<3;i++)yield return Press(Key.Tab);
            yield return Press(Key.Digit6);
            yield return Press(Key.Enter);
            Check(Traveler.appearance==StarfallWardrobe.Evelyn && Traveler.gear.revision==1,"Ferry reward missing");
            CheckStarfallModel(0);
            yield return Still("starfall-fitted",4);
            yield return Press(Key.Digit9);
            hunt.Story(2);
            yield return Press(Key.Enter);
            Check(Traveler.appearance==StarfallWardrobe.MoonRose && Traveler.gear.revision==2 &&
                !state.wardrobe.Owns(StarfallWardrobe.Meteor),"Rose unlock boundary");
            for(int i=3;i<=6;i++)hunt.Story(i);
            yield return Press(Key.Digit0);
            yield return Press(Key.Enter);
            Check(Traveler.appearance==StarfallWardrobe.Meteor && !state.wardrobe.Owns(StarfallWardrobe.Lyssia),
                "Meteor unlock boundary");
            CheckStarfallModel(0);
            yield return Still("starfall-meteor");
            for(int i=7;i<=10;i++)hunt.Story(i);
            yield return Press(Key.Digit8);
            yield return Press(Key.Enter);
            Check(Traveler.appearance==StarfallWardrobe.Lyssia && Traveler.weapon==Twins &&
                Traveler.gear.revision==4 && Traveler.role==3 && Traveler.ore==2 && Traveler.level==1,
                "Lyssia or inventory loss");
            CheckStarfallModel(0);
            yield return Still("starfall-lyssia");
            yield return Press(Key.I);
            InputSystem.RemoveDevice(keys);
            hunt.DeviceProof=false;
            Check(hunt.Save(),"Save starfall");
            hunt.Leave();
            yield return Wait(9);
            Tap("hunt");
            Check(Traveler.appearance==StarfallWardrobe.Lyssia,"Saved preview");
            yield return CheckSkinReuse();
            hunt.Begin(true,false,false);
            yield return Wait(8);
            Check(hunt.Running && hunt.State.stage==10 && Traveler.appearance==StarfallWardrobe.Lyssia &&
                Traveler.role==3 && Traveler.weapon==Twins && Traveler.gear.revision==4 && hunt.State.wardrobe.Owns(StarfallWardrobe.MoonRose) &&
                hunt.State.wardrobe.Owns(StarfallWardrobe.Meteor),"Missing ownership after reload");
            CheckStarfallModel(0);
            Debug.Log($"STARFALL_WARDROBE_OK chars={hunt.State.wardrobe.characters} skins={hunt.State.wardrobe.skins} disk=1 preview=1 migrated=3");
        }
    }
}
