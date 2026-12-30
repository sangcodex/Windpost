using System.Collections;
using System.Globalization;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        sealed class SpindleLog
        {
            readonly StreamWriter log;
            readonly Matrix4x4 baseSpace;
            public string label;
            public int serial;
            public static void ExportBlade(string dir,Mesh source,string label)
            {
                var points=source.vertices;
                var faces=source.triangles;
                using var data=new BinaryWriter(File.Create(Path.Combine(dir,label+".vertices")));
                data.Write(points.Length);data.Write(faces.Length);
                foreach(var point in points)
                {
                    data.Write(point.x);
                    data.Write(point.y);
                    data.Write(point.z);
                }
                foreach(int index in faces)data.Write(index);
            }
            public SpindleLog(StreamWriter log,Vector3 origin)
            {
                this.log=log;
                baseSpace=Matrix4x4.Translate(-origin);
            }

            public void Record(Transform joint,string model,string node)
            {
                var m=baseSpace*joint.localToWorldMatrix;
                log.Write($"{label}\t{serial}\t{model}\t{node}");
                for(int r=0;r<3;r++)for(int c=0;c<4;c++)
                {
                    log.Write('\t');
                    log.Write(m[r,c].ToString("R",CultureInfo.InvariantCulture));
                }
                log.WriteLine();
            }
        }

        IEnumerator HuntSpindles()
        {
            Time.captureFramerate=15;
            Tap("hunt");hunt.Select(0);hunt.Begin(false,false,false);
            yield return Wait(19);
            Debug.Log("RUNE_FIXTURE all appearances and deck hardware. Winding and sight controls at 15 Hz.");
            var s=hunt.State;
            s.stage=10;s.wardrobe.Discover(10);s.fight.enemies[0].hp=0;
            yield return Design(Part(Works.Pier,6,20));
            s.tide.boat=new Vector2(6.44f,31.14f);s.tide.belayed=false;
            var rig=hunt.Keep;
            var stance=hunt.Combat.Stance(0);
            var body=hunt.Bodies[0];
            string[] joints={"Scarf","Head","Bag","ArmL","ArmR","ElbowL","ElbowR"};
            using var file=new StreamWriter(Path.Combine(proofDir,"winding.tsv"));
            var spool=new SpindleLog(file,Winding.Foot);
            int steps=0,turns=0,sight=0;
            float worst=0,feet=0,palm=0,arm=0,wrist=0;
            void Arms(float a,float b)
            {
                worst=Max(worst,Max(a,b));
                if(!body.expedition.Kit)return;
                palm=Max(palm,body.expedition.GripError);
                arm=Max(arm,body.expedition.SocketTravel);
                wrist=Max(wrist,body.expedition.HandAngle);
            }
            for(int i=0;i<StarfallWardrobe.Count;i++)
            {
                var who=StarfallWardrobe.Look(i);
                Traveler.appearance=i;
                int weapon=Traveler.weapon=who.Weapon;
                hunt.Warp(0,new Vector3(-.065f,431.741f,4.387f));
                yield return Wait(7);
                yield return ActionAt();
                Check(Traveler.rest==Resting.Pealing,"At reel "+i);
                while(Traveler.AtRest && turns<1400)
                {
                    if(rig.DriveAge>.245f && rig.DriveAge<2.498f)
                        Arms((stance.Primary.Center-rig.ShaftGrip).magnitude,(stance.SupportHand.Center-rig.Brace).magnitude);
                    if(i>=5 && rig.DriveAge>.79f && rig.DriveAge<.857f)yield return Still("reel-"+i,1);
                    else yield return Wait(1);
                    turns++;
                }
                Check(s.keep.watch.peals==i+1 && !Traveler.AtRest,"Reel schedule "+i);
                hunt.Warp(0,new Vector3(3.644f,431.789f,7.295f));
                yield return Wait(7);
                CheckStarfallModel(0);
                yield return ActionAt();
                Check(Traveler.rest==Resting.Scope,"At sight "+i);
                for(int q=0;q<44;q++)
                {
                    hunt.Driven=new HuntInput{sighting=true,yaw=q<23?-73:73,elevation=q<23?14:-36};
                    yield return Wait(1);
                    Arms((stance.Primary.Center-rig.GlassGrip(true)).magnitude,
                        (stance.SupportHand.Center-rig.GlassGrip(false)).magnitude);
                    sight++;
                }
                yield return ActionAt();
                Check(!Traveler.AtRest,"Release glass "+i);
                Debug.Log($"SPIRE_RIG style={i} contact={worst:F6} skin={palm:F6} reach={arm:F4} wrist={wrist:F2}");
                for(int direction=0;direction<(i==0?4:2);direction++)
                {
                    bool up=(direction&1)==0;
                    weapon=Traveler.weapon=direction>=2?HuntMoves.Spear:who.Weapon;
                    hunt.Warp(0,up?new Vector3(-7.627f,424.061f,4.271f):new Vector3(-7.627f,431.739f,6.627f));
                    PlugIn();
                    yield return Wait(4);
                    hunt.CameraYaw=-90;
                    yield return Wait(5);
                    InputSystem.QueueStateEvent(proofKeys,new KeyboardState(Key.W,Key.LeftCtrl));
                    int frames=0;
                    MeshFilter[] extra=null;
                    spool.label=i+(up?"-up-":"-down-")+weapon;
                    for(int k=0;k<310;k++)
                    {
                        yield return Wait(1);
                        var p=Traveler.pos;
                        if(!Winding.Track(p,out var arc,.803f))
                        {
                            if(frames>30 && p.x> -7.775f)break;
                            continue;
                        }
                        frames++;spool.serial++;
                        bool legacy=!body.expedition.Kit;
                        if(legacy)foreach(var joint in joints)spool.Record(body.Joint(joint),HunterLivery.Key(i),joint);
                        var steel=stance.Held(weapon,false);
                        spool.Record(steel,"Tidearms/"+steel.name,"*");
                        if(weapon==HuntMoves.Twins)
                            spool.Record(stance.Held(weapon,true),"Tidearms/"+steel.name,"*");
                        if(weapon==0)spool.Record(steel,"Tidearms/Sheath","*");
                        if(!legacy)
                        {
                            if(extra==null)
                            {
                                var prop=body.expedition.Blade(0);
                                extra=prop.GetComponentsInChildren<MeshFilter>();
                                for(int n=0;n<extra.Length;n++)
                                    SpindleLog.ExportBlade(proofDir,extra[n].sharedMesh,"case"+i+"-"+n);
                            }
                            for(int n=0;n<extra.Length;n++)spool.Record(extra[n].transform,"case"+i+"-"+n,"*");
                            if(weapon==HuntMoves.Twins)spool.Record(body.expedition.Blade(1),"case"+i+"-0","*");
                        }
                        feet=Max(feet,hunt.Motion[0].Gap);
                        if(frames==32 && (i==0 || i==4 || i==8 || i==11))yield return Still("tread-"+spool.label,1);
                    }
                    steps+=frames;
                    InputSystem.QueueStateEvent(proofKeys,new KeyboardState());
                    yield return Wait(3);
                    Unplug();
                    Check(frames>46 && Abs(Traveler.pos.y-(up?431.7f:424))<.162f,"Landing "+i+" "+Traveler.pos);
                }
            }
            file.Flush();
            hunt.Warp(0,new Vector3(3.644f,431.789f,7.295f));
            yield return Wait(6);
            yield return ActionAt();
            var boat=s.tide.boat;
            for(int k=0;k<37;k++)
            {
                Vector3 r=boat.Up(hunt.Tides.Level(boat)+.446f)-rig.ScopeQuay;
                hunt.Driven=new HuntInput{sighting=true,yaw=Atan2(r.x,r.z)*Rad2Deg,
                    elevation=Atan2(r.y,r.Flat().magnitude)*Rad2Deg,mark=k==34};
                yield return Wait(1);
            }
            hunt.Driven=default;
            yield return Still("skiff",3);
            Debug.Log($"SPIRE_READY at={s.marker:F3} skiff={boat:F3} reel={turns} glass={sight} feet={feet:F6} palm={palm:F6} grip={worst:F6} reach={arm:F4} wrist={wrist:F2}");
            Check(Traveler.rest==Resting.Scope && Traveler.notice=="spire.skiff" && s.markOwner==0 &&
                (s.marker.Flat()-boat).magnitude<.003f && hunt.Save(),"Boat or save");
            PlugIn();
            yield return Stroke(Key.Escape);
            float hold=s.time;
            yield return Wait(6);
            Check(Abs(s.time-hold)<.0001f,"Solo scope time advanced at pause");
            yield return Stroke(Key.Escape);
            Unplug();
            Check(worst<.008f && palm<.003f && feet<.022f && s.Valid(),"Holding rig");
            Debug.Log($"RUNE_SPINDLES_OK appearances={StarfallWardrobe.Count} reel={turns} sight={sight} tread={steps} visible={worst:F6} skin={palm:F6}");
        }

        IEnumerator HuntRigback()
        {
            Tap("hunt");yield return Wait(3);
            hunt.Begin(true,false,false);
            yield return Wait(18);
            var s=hunt.State;
            Check(s.Valid() && Traveler.rest==Resting.Scope && s.keep.watch.peals==StarfallWardrobe.Count &&
                s.markOwner==0 && (s.marker.Flat()-s.tide.boat).magnitude<.15f && hunt.Keep.PlotSight(out _,out var hull) &&
                hull && lens.transform.position.y<18 && !hunt.Keep.Seaward,"Restore on active lens");
            yield return Still("found",3);
            yield return ActionAt();
            yield return Wait(4);
            Check(!Traveler.AtRest && Traveler.ground && Abs(Traveler.pos.y-431.7f)<.061f,"Return to platform");
            Debug.Log($"RUNE_RIGBACK_OK peals={s.keep.watch.peals} world={s.marker:F2} home={Traveler.pos:F2}");
        }
    }
}
