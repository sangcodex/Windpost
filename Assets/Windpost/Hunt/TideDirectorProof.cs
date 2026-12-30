using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Windpost
{
    // A separate test voyage and input devices keep the operator's cues intact.
    public sealed partial class BayGame
    {
        IEnumerator DirectorProof()
        {
            Check(Trial && Has("--hunt-director"),"Expected an isolated director route");
            Tap("hunt");
            Check(hunt.DirectorEnabled && Path.GetFileName(Path.GetDirectoryName(hunt.DirectorTrackPath))=="TideDirectorTest",
                "Director route must not write the operator's tracks");
            hunt.Begin(false,true,false);
            Check(!hunt.Running && hunt.Link==null,"Director accepted a network session");
            hunt.Begin(false,false,false);
            Check(hunt.Running,"No solo director session");
            yield return Wait(96);
            PlugIn();
            try
            {
                yield return Stroke(Key.F6);
                Check(hunt.CompactHud && !hunt.CleanFrame,"Compact display missed");
                yield return Still("director-compact");
                yield return Stroke(Key.F6);
                Check(hunt.CleanFrame && !Cursor.visible,"Clean screen retained pointer");
                yield return Still("director-clean");
                yield return Stroke(Key.F6);
                Check(!hunt.CompactHud && !hunt.CleanFrame,"Full display missed");
                yield return Stroke(Key.F7);
                Check(hunt.DirectorFlying,"Camera did not detach");
                var player=hunt.State.players[hunt.Local];
                var start=player.pos;
                var original=lens.transform.position;
                yield return HoldFor(17,Key.W,Key.E);
                Check((lens.transform.position-original).sqrMagnitude>.1f,"Flight input missed");
                Check((player.pos-start).sqrMagnitude<.04f,"Player moved with the camera");
                yield return Stroke(Key.G);
                yield return Stroke(Key.O);
                Vector3 axis=lens.transform.position;
                yield return Wait(20);
                Check((lens.transform.position-axis).sqrMagnitude>.001f,"Orbit failed");
                yield return Stroke(Key.Space);
                var held=lens.transform.position;
                yield return Wait(6);
                Check((held-lens.transform.position).sqrMagnitude<.00001f,"Orbit pause failed");
                yield return Stroke(Key.O);
                yield return Stroke(Key.R);
                yield return Stroke(Key.T);
                yield return Wait(15);
                Check(hunt.Weather.Intensity>.9f && hunt.World.town.weather==0,"Preview weather reached simulation");
                yield return Still("director-rain");
                yield return Stroke(Key.F10);
                yield return Stroke(Key.Digit1,Key.Digit2,Key.Digit3,Key.Digit4);
                yield return Stroke(Key.Digit5,Key.Digit6,Key.Digit7,Key.Digit9);
                Check(hunt.HideNames && hunt.HideDamage && hunt.HideObjectives && hunt.HidePrompts &&
                    hunt.HideNotifications && hunt.HideIdentity,"Layer selection failed");
                yield return Still("director-slate");
                yield return Stroke(Key.F10);
                yield return Still("director-portrait");
                yield return Stroke(Key.F10);
                yield return Stroke(Key.Digit0);
                yield return Stroke(Key.F10);
                Check(!hunt.HideNames && !hunt.HideDamage && !hunt.HideObjectives && !hunt.HidePrompts &&
                    !hunt.HideNotifications && !hunt.HideIdentity,"Layer reset failed");

                Vector3 a=new Vector3(-4,4.85f,32),b=new Vector3(5,9,21);
                Vector3 target=new Vector3(.6f,4,5);
                var facing=Quaternion.LookRotation(target-a);
                hunt.DirectorJump(a,facing,48,6.6f,0);
                yield return Stroke(Key.Digit1);
                yield return Stroke(Key.F8);
                hunt.DirectorJump(b,Quaternion.LookRotation(target-b),37,17.35f,0);
                yield return Stroke(Key.Digit2);
                yield return Stroke(Key.F8);
                var track=new TideDirectorTrack();
                JsonUtility.FromJsonOverwrite(File.ReadAllText(hunt.DirectorTrackPath),track);
                track.Validate();
                Check(track.shots[0].set && track.shots[1].set &&
                    Vector3.Distance(track.shots[0].position,a)<.001f &&
                    Vector3.Distance(track.shots[1].position,b)<.001f,"Cues not persisted");
                yield return Stroke(Key.Digit1);
                yield return Stroke(Key.F9);
                Check(Vector3.Distance(lens.transform.position,a)<.001f &&
                    Quaternion.Angle(lens.transform.rotation,facing)<.1f &&
                    Mathf.Abs(lens.fieldOfView-48)<.001f,"Recall mismatch");
                Vector3 middle=default;
                Quaternion rotation=default;
                float fov=0;
                hunt.SetDirectorDisplay(2);
                for(int i=0;i<3;i++)
                {
                    yield return Stroke(Key.P);
                    yield return Still("director-take-"+(i+1),58);
                    if(i==0)
                    {
                        middle=lens.transform.position;
                        rotation=lens.transform.rotation;
                        fov=lens.fieldOfView;
                        Check(fov<45 && fov>40,"Track did not advance");
                    }
                    Check(Vector3.Distance(lens.transform.position,middle)<.001f &&
                        Quaternion.Angle(lens.transform.rotation,rotation)<.1f &&
                        Mathf.Abs(lens.fieldOfView-fov)<.001f,"Unstable repeated framing");
                    Debug.Log($"TIDE_TAKE lap={i+1} position={lens.transform.position:F4} rotation={lens.transform.rotation:F4} fov={lens.fieldOfView:F4}");
                    yield return Wait(67);
                    Check(Vector3.Distance(lens.transform.position,b)<.001f,"Track endpoint missed");
                }
                yield return Stroke(Key.Escape);
                Check(!hunt.DirectorFlying && !hunt.CleanFrame && hunt.DirectorRain<0 &&
                    Vector3.Distance(lens.transform.position,b)>1,"Camera was not returned");
                yield return Wait(10);
                start=player.pos;
                yield return HoldFor(16,Key.W);
                Check((player.pos-start).sqrMagnitude>.04f,"Player input did not resume");
                yield return Still("director-return");
                yield return Stroke(Key.L);
                Check(hunt.PackVisible && hunt.Leaf==0,"Field book did not open");
                yield return Still("director-notes",9);
                yield return Stroke(Key.P);
                Check(hunt.CompassOpen && !hunt.PackVisible,"Field book to chart");
                yield return Still("director-chart",9);
                var point=hunt.Harbour.FerryMarker;
                Vector2 at=hunt.ChartPixel(point);
                float before=(hunt.ChartPixel(point+Vector2.right)-at).magnitude;
                yield return Stroke(Key.Equals);
                float after=(hunt.ChartPixel(point+Vector2.right)-hunt.ChartPixel(point)).magnitude;
                Check(after>before,"Chart zoom failed");
                var pointer=new MouseState{position=at};
                InputSystem.QueueStateEvent(proofMouse,pointer.WithButton(MouseButton.Left));
                yield return Wait(2);
                pointer.position=at+Vector2.right*64;
                InputSystem.QueueStateEvent(proofMouse,pointer.WithButton(MouseButton.Left));
                yield return Wait(3);
                InputSystem.QueueStateEvent(proofMouse,new MouseState{position=pointer.position});
                yield return Wait(2);
                Check(hunt.ChartPixel(point).x>at.x+55 && !hunt.Plotting &&
                    hunt.State.keep.Plan(hunt.Local).marks==0,"Chart drag changed ink or missed");
                yield return Stroke(Key.Home);
                Check(Vector2.Distance(at,hunt.ChartPixel(player.pos.Flat()))<1,"Chart did not centre player");
                yield return Stroke(Key.End);
                Check(Vector2.Distance(at,hunt.ChartPixel(point))<1,"Chart did not centre quest");
                yield return Stroke(Key.L);
                Check(!hunt.CompassOpen && hunt.PackVisible && hunt.Leaf==0,"Chart to field book");
                yield return Stroke(Key.L);
                Check(!hunt.PackVisible,"Log did not fold");
                Debug.Log("TIDE_CHART_OK zoom=1 pan=1 locator=2 notes=2");
                yield return Stroke(Key.F7);
                yield return Stroke(Key.F6);
                yield return Stroke(Key.F10);
                yield return Stroke(Key.Digit5,Key.Digit7);
                Check(hunt.DirectorFlying && hunt.HideIdentity && hunt.CompactHud,"Missing focus preconditions");
                hunt.Focus(false);
                Check(!hunt.DirectorFlying && !hunt.HideIdentity && !hunt.CompactHud &&
                    !hunt.CleanFrame && Cursor.lockState==CursorLockMode.None,"Focus loss retained camera or layers");
                yield return Wait(2);
                hunt.Focus(true);
                yield return Stroke(Key.Escape);
                yield return Wait(7);
                yield return Stroke(Key.F6);
                yield return Stroke(Key.F6);
                Check(hunt.CleanFrame,"Focus regain blocked director controls");
                yield return Stroke(Key.I);
                Check(hunt.PackVisible && !hunt.CleanFrame,"New panel stayed hidden");
                yield return Stroke(Key.F6);
                yield return Stroke(Key.F6);
                yield return Stroke(Key.L);
                Check(hunt.CleanFrame && hunt.PackVisible,"Hidden pack switched pages");
                yield return Stroke(Key.Escape);
                Check(hunt.PackVisible && !hunt.CleanFrame,"Escape closed the concealed panel");
                yield return Stroke(Key.I);
                Check(!hunt.PackVisible,"Bag failed to close after focus regain");
                Debug.Log("TIDE_DIRECTOR_FOCUS_OK callback=1 layers=1 panel=1");
                hunt.Warp(0,new Vector3(0,1.26f,16));
                yield return Wait(12);
                yield return Stroke(Key.E);
                Check(hunt.State.stage==1,"First ferry meeting missed");
                yield return Wait(18);
                yield return Stroke(Key.E);
                Check(player.notice=="lamp","Ferry response not received");
                int wood=hunt.State.wood,ore=hunt.State.oreBank,revision=player.gear.revision;
                yield return Stroke(Key.L);
                yield return Stroke(Key.R);
                Check(hunt.InStoryLog && hunt.StoryPage==2 && !hunt.FullLine,"Story ledger missed a local line");
                yield return Stroke(Key.Enter);
                Check(hunt.FullLine && hunt.StoryPage==2,"Reveal skipped dialogue");
                yield return Stroke(Key.T);
                yield return Still("director-story",8);
                yield return Stroke(Key.UpArrow);
                yield return Stroke(Key.Enter);
                Check(hunt.StoryPage==1 && hunt.FullLine,"History selection failed");
                yield return Stroke(Key.Enter);
                Check(hunt.StoryPage==2 && !hunt.FullLine,"History advance failed");
                yield return Stroke(Key.F6);
                yield return Stroke(Key.F6);
                yield return Stroke(Key.UpArrow,Key.Enter);
                Check(hunt.CleanFrame && hunt.StoryPage==2 && !hunt.FullLine,"Hidden history received input");
                yield return Stroke(Key.Escape);
                yield return Stroke(Key.Enter);
                yield return Stroke(Key.A);
                Check(hunt.StoryPage==0,"Auto read did not restart at the first line");
                yield return Stroke(Key.Enter);
                yield return Wait(125);
                Check(hunt.StoryPage==1,"Auto read failed to advance");
                yield return Stroke(Key.Escape);
                Check(!hunt.InStoryLog && hunt.PackVisible,"Failed to return to the field book");
                yield return Stroke(Key.R);
                yield return Stroke(Key.I);
                Check(!hunt.PackVisible && hunt.State.stage==1 && wood==hunt.State.wood &&
                    ore==hunt.State.oreBank && revision==player.gear.revision,"Replay changed voyage state");
                Debug.Log("TIDE_STORY_OK ferry=1 reveal=1 advance=1 auto=1 hidden=1 restored=1");
                Debug.Log("TIDE_DIRECTOR_OK takes=3 cues=2 orbit=1 controls=1 restored=1");
            }
            finally{Unplug();}
        }
    }
}
