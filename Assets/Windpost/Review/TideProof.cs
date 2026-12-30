using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator CheckTideSettings()
        {
            hunt.ReplayOpening(true);
            hunt.ChooseEntry(3);
            yield return Wait(10);
            if(Has("--verify-saved"))
            {
                Check(hunt.ReducedMotion && Mathf.Abs(hunt.UIScale-.93f)<.001f &&
                    Mathf.Abs(prefs.music-.57f)<.001f && hunt.Shake==.5f,"Reopening preferences lost changes");
                for(int i=0;i<2;i++)yield return Stroke(Key.UpArrow);
                yield return Stroke(Key.Enter);
                Debug.Log("TIDE_PREFERENCES_OK reopen=1 reset=1");
            }
            else
            {
                Check(!hunt.ReducedMotion && Mathf.Abs(hunt.UIScale-1)<.001f &&
                    Mathf.Abs(prefs.music-.67f)<.001f && hunt.Shake==1,"Defaults missing");
                if(Has("--verify-defaults")){Debug.Log("TIDE_DEFAULTS_OK");yield break;}
                for(int i=0;i<3;i++)yield return Stroke(Key.DownArrow);
                yield return Stroke(Key.LeftArrow);
                yield return Stroke(Key.DownArrow);
                yield return Stroke(Key.RightArrow);
                yield return Stroke(Key.DownArrow);
                yield return Stroke(Key.LeftArrow);
                for(int i=0;i<4;i++)yield return Stroke(Key.DownArrow);
                yield return Stroke(Key.RightArrow);
                yield return Still("changed");
                Check(hunt.ReducedMotion && hunt.Shake==.5f,"Preferences did not change");
                Debug.Log("TIDE_PREFERENCES_WRITTEN");
            }
        }

        IEnumerator TideProof()
        {
            Check(hunt!=null && hunt.OpeningVisible && (PreferenceTrial || hunt.OpeningTime<2),"Desktop startup bypassed the harbour");
            if(Has("--measure")){yield return TideTiming();yield break;}
            PlugIn();
            try
            {
                if(PreferenceTrial){yield return CheckTideSettings();yield break;}
                if(Has("--tide-components")){yield return Still("components");yield break;}
                if(Has("--tide-title"))
                {
                    yield return Wait(46);
                    yield return Stroke(Key.Space);
                    float held=hunt.OpeningTime;
                    yield return Stroke(Key.B);
                    yield return Still("studio");
                    Check(held==hunt.OpeningTime,"Title failed to pause");
                    yield return Stroke(Key.R);
                    Check(hunt.OpeningTime<held,"Title failed to rewind");
                    yield return Stroke(Key.Escape);
                    Check(hunt.OpeningVisible && hunt.OpeningTime>=6,"Title did not return");
                    Debug.Log("TIDE_TITLE_OK pause=1 matte=1 replay=1 exit=1");
                    yield break;
                }
                if(Has("--tide-resume"))
                {
                    yield return PointMouse(new Vector2(Screen.width*.24f,Screen.height*.47f),true);
                    Check(hunt.OpeningVisible && hunt.OpeningTime>=6 && !hunt.Running,"Mouse skip passed through");
                    var pad=InputSystem.AddDevice<Gamepad>();
                    try
                    {
                        hunt.ReplayOpening();
                        yield return Wait(4);
                        InputSystem.QueueStateEvent(pad,new GamepadState(GamepadButton.South));
                        yield return Wait(8);
                        Check(hunt.OpeningVisible && hunt.OpeningTime>=6 && !hunt.Running,"Controller skip passed through");
                        InputSystem.QueueStateEvent(pad,new GamepadState());
                        yield return Wait(3);
                        Check(hunt.SelectedEntry==0,"No existing proof voyage");
                        InputSystem.QueueStateEvent(pad,new GamepadState(GamepadButton.South));
                        yield return Wait(1);
                        InputSystem.QueueStateEvent(pad,new GamepadState());
                        yield return Wait(36);
                        Check(hunt.Running && !hunt.IsMoored,"Continue failed");
                        yield return Stroke(Key.Escape);
                        Check(hunt.IsMoored,"First pause consumed by old modal");
                        Debug.Log("TIDE_RESUME_OK mouse=1 pad=1 continue=1 pause=1");
                    }
                    finally{InputSystem.RemoveDevice(pad);}
                    yield break;
                }
                yield return Still("01-swell",11);
                yield return Still("02-lights",49);
                yield return Still("03-wake",57);
                yield return Still("04-brass",61);
                Check(hunt.OpeningVisible && hunt.OpeningTime>=6,"Title did not settle");
                if(Has("--tide-print"))
                {
                    var print=ScreenCapture.CaptureScreenshotAsTexture(2);
                    Check(print && print.width==Screen.width*2 && print.height==Screen.height*2,"Expected supersampled still");
                    System.IO.File.WriteAllBytes(System.IO.Path.Combine(proofDir,"print.png"),print.EncodeToPNG());
                    Debug.Log("TIDE_PRINT_OK scale=2 width="+print.width+" height="+print.height);
                    Destroy(print);
                    yield break;
                }
                hunt.PaperEdition=true;
                yield return Still("05-paper");
                hunt.PaperEdition=false;
                for(int i=1;i<=3;i++)
                {
                    yield return Stroke(Key.T);
                    yield return Still("06-phase-"+i,13);
                }
                hunt.ReplayOpening();
                yield return Wait(5);
                yield return HoldFor(8,Key.Enter);
                Check(hunt.OpeningVisible && !hunt.Running && hunt.OpeningTime>=6,"Submit leaked through skip");
                hunt.SkyChoice=0;
                yield return Stroke(Key.DownArrow);
                for(int i=0;hunt.SelectedEntry<3 && i<3;i++)yield return Stroke(Key.DownArrow);
                yield return Stroke(Key.Enter);
                Check(hunt.InCabin,"Preferences unavailable");
                yield return Still("07-settings",9);
                yield return Stroke(Key.Escape);
                yield return Stroke(Key.UpArrow);
                yield return Stroke(Key.Enter);
                yield return Still("08-duo",15);
                yield return Stroke(Key.Escape);
                Check(hunt.OpeningVisible,"Lobby has no return");
                if(hunt.SelectedEntry==0)
                {
                    int previous=hunt.ActiveSlot;
                    yield return Stroke(Key.DownArrow);
                    yield return Stroke(Key.Enter);
                    Check(!hunt.Replacing,"Full slots must never preselect overwrite");
                    hunt.SelectSlot(previous);
                    yield return Stroke(Key.N);
                    Check(hunt.Replacing,"Explicit replacement unavailable");
                    yield return Stroke(Key.Enter);
                    Check(hunt.Replacing && !hunt.Running,"Fast second submit crossed the guard");
                    yield return Wait(15);
                    yield return Still("08-history");
                    yield return Stroke(Key.Enter);
                    Check(!hunt.Replacing && !hunt.Running,"Default choice must be cancel");
                    yield return Stroke(Key.Escape);
                    Check(hunt.ActiveSlot==previous,"Back selected a different voyage");
                    yield return Stroke(Key.DownArrow);
                }
                yield return Stroke(Key.Enter);
                yield return Stroke(Key.Digit6);
                yield return Still("09-portrait",19);
                Check(!hunt.Running && !hunt.OpeningVisible,"Expected wardrobe");
                yield return Stroke(Key.Enter);
                yield return Wait(101);
                Check(hunt.Running && hunt.Host,"Voyage did not start");
                yield return Still("10-world");
                yield return Stroke(Key.I);
                yield return Still("11-pack",10);
                Check(hunt.PackVisible,"Pack did not open");
                yield return Stroke(Key.I);
                yield return Stroke(Key.L);
                yield return Still("12-log",10);
                yield return Stroke(Key.L);
                yield return Stroke(Key.P);
                yield return Still("13-chart",10);
                Check(hunt.CompassOpen,"Chart did not open");
                yield return Stroke(Key.P);
                for(int i=0;i<4;i++)
                    foreach(var key in new[]{Key.I,Key.P,Key.L,Key.Escape})
                    {
                        yield return Stroke(key);yield return Stroke(key);
                        Check(!hunt.PackVisible && !hunt.CompassOpen,"Page retained input");
                    }
                yield return Stroke(Key.Escape);
                yield return Still("14-pause",8);
                yield return Stroke(Key.Escape);
                Check(hunt.Save(),"Save was refused");
                Debug.Log("TIDE_FLOW_OK skip=1 launch=1 outfit="+Traveler.appearance+" rapid=16 size="+Screen.width+"x"+Screen.height);
            }
            finally{Unplug();}
        }
    }
}
