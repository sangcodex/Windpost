using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Windpost.Editor
{
    // Command line only. SessionState survives both Play Mode domain reloads.
    public static class FrameStudy
    {
        const string Key="Windpost.FrameStudy";
        const string Lake="Assets/Scenes/Lake.unity";
        const BindingFlags Static=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Static;
        const BindingFlags Instance=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance;
        static Type Utility=>typeof(EditorWindow).Assembly.GetType("UnityEditorInternal.FrameDebuggerInternal.FrameDebuggerUtility",true);
        static EditorWindow view;
        static BayGame bay;
        static int connection,attempt;
        static bool armed,snapshotQueued,snapshotSaved;
        static Exception snapshotFailure;
        static double snapshotDeadline;
        static bool IsLab()
        {
            var args=Environment.GetCommandLineArgs();
            int i=Array.IndexOf(args,"-executeMethod");
            var folder=new DirectoryInfo(Application.dataPath).Parent;
            return i>=0 && i+1<args.Length && args[i+1]==typeof(FrameStudy).FullName+".Run" &&
                Environment.GetEnvironmentVariable("WP_INSPECT_SCENE")==Application.dataPath &&
                folder.Parent?.Name==".local" && !Directory.Exists(Path.Combine(folder.FullName,".git"));
        }

        public static void Run()
        {
            if(!IsLab())throw new InvalidOperationException("Use Tools/inspect-frame.sh inside a .local project copy.");
            if(EditorApplication.isPlayingOrWillChangePlaymode || FrameDebugger.enabled)
                throw new InvalidOperationException("An active editing session cannot be inspected.");
            for(int i=0;i<SceneManager.sceneCount;i++)
                if(SceneManager.GetSceneAt(i).isDirty)throw new InvalidOperationException("Unsaved scene.");
            EditorSceneManager.OpenScene(Lake,OpenSceneMode.Single);
            SessionState.SetInt(Key,1);
            SessionState.SetFloat(Key+".deadline",(float)EditorApplication.timeSinceStartup+90);
            Resume();
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if(SessionState.GetInt(Key,0)==0 || !IsLab())return;
            EditorApplication.update-=Step;
            EditorApplication.update+=Step;
        }

        static void SetCapture(bool enabled)
        {
            Utility.GetMethod("SetEnabled",Static).Invoke(null,new object[]{enabled,connection});
        }

        static float MenuTime()
        {
            if(bay.gameObject.scene.path!=Lake)throw new InvalidOperationException("Unexpected scene.");
            var hunt=typeof(BayGame).GetField("hunt",Instance).GetValue(bay);
            if(hunt==null)return 0;
            if(!(bool)hunt.GetType().GetProperty("OpeningVisible",Instance).GetValue(hunt))
                throw new InvalidOperationException("Opening menu closed.");
            return (float)hunt.GetType().GetProperty("OpeningTime",Instance).GetValue(hunt);
        }

        // Keep the original Game View pixels, including the final IMGUI pass.
        static IEnumerator Snapshot()
        {
            yield return new WaitForEndOfFrame();
            Texture2D image=null;
            try
            {
                if(!IsLab() || SessionState.GetInt(Key,0)!=1 || !bay || MenuTime()<6.4f ||
                    EditorApplication.isPaused || FrameDebugger.enabled)
                    throw new InvalidOperationException("Game View capture cancelled.");
                var folder=new DirectoryInfo(Application.dataPath).Parent;
                var output=new DirectoryInfo(Path.Combine(folder.FullName,".local"));
                string path=Path.Combine(output.FullName,"FrameGameView.png");
                if(!output.Exists || (output.Attributes & FileAttributes.ReparsePoint)!=0 ||
                    (folder.Attributes & FileAttributes.ReparsePoint)!=0 ||
                    (File.Exists(path) && (File.GetAttributes(path) & FileAttributes.ReparsePoint)!=0))
                    throw new IOException("Local capture directory or file is unsafe.");
                image=ScreenCapture.CaptureScreenshotAsTexture();
                if(!image || image.width<=0 || image.height<=0)
                    throw new InvalidOperationException("Game View returned an empty texture.");
                byte[] png=image.EncodeToPNG();
                if(png==null || png.Length==0)throw new IOException("PNG encoding failed.");
                string temp=path+"."+Guid.NewGuid().ToString("N")+".tmp";
                bool created=false;
                try
                {
                    using(var stream=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None))
                    {
                        created=true;
                        stream.Write(png,0,png.Length);
                    }
                    if(File.Exists(path))File.Replace(temp,path,null);
                    else File.Move(temp,path);
                }
                finally {if(created && File.Exists(temp))File.Delete(temp);}
                Debug.Log($"INSPECTOR screenshot=.local/FrameGameView.png size={image.width}x{image.height} frame={Time.frameCount} bytes={png.Length}");
                snapshotSaved=true;
            }
            catch(Exception ex){snapshotFailure=ex;}
            finally {if(image)UnityEngine.Object.Destroy(image);}
        }

        static void Finish(int code)
        {
            if(armed)
            {
                armed=false;
                try {SetCapture(false);}
                catch(Exception ex){Debug.LogError("INSPECTOR release failed "+ex);code=1;}
            }
            SessionState.SetInt(Key,code==0?2:3);
            SessionState.SetFloat(Key+".deadline",(float)EditorApplication.timeSinceStartup+30);
            if(EditorApplication.isPlaying)EditorApplication.ExitPlaymode();
        }

        static void Step()
        {
            int state=SessionState.GetInt(Key,0);
            if(state>=2)
            {
                if(EditorApplication.isPlayingOrWillChangePlaymode)
                {
                    if(EditorApplication.timeSinceStartup<SessionState.GetFloat(Key+".deadline",0))return;
                    Debug.LogError("INSPECTOR timed out leaving Play Mode.");
                    state=3;
                }
                EditorApplication.update-=Step;
                SessionState.EraseInt(Key);
                SessionState.EraseFloat(Key+".deadline");
                Debug.Log("INSPECTOR closed status="+(state-2));
                EditorApplication.Exit(state-2);
                return;
            }
            try
            {
                if(EditorApplication.timeSinceStartup>SessionState.GetFloat(Key+".deadline",0))
                    throw new TimeoutException("No Game View menu frame.");
                if(snapshotFailure!=null)throw new InvalidOperationException("Game View capture failed.",snapshotFailure);
                if(snapshotQueued && !snapshotSaved && EditorApplication.timeSinceStartup>snapshotDeadline)
                    throw new TimeoutException("Game View did not finish rendering.");
                if(!EditorApplication.isPlaying || !Application.isPlaying)return;
                if(!view)
                {
                    view=EditorWindow.GetWindow(typeof(EditorWindow).Assembly.GetType("UnityEditor.GameView",true));
                    view.Focus();
                }
                if(!bay)bay=UnityEngine.Object.FindAnyObjectByType<BayGame>();
                if(!bay)return;
                float time=MenuTime();
                if(time<6.4f)return;
                view.Repaint();
                if(!snapshotSaved)
                {
                    if(!snapshotQueued)
                    {
                        snapshotQueued=true;
                        snapshotDeadline=EditorApplication.timeSinceStartup+12;
                        bay.StartCoroutine(Snapshot());
                    }
                    return;
                }
                if(!armed)
                {
                    var driver=typeof(UnityEditorInternal.ProfilerDriver);
                    if(!(bool)driver.GetMethod("IsConnectionEditor",Static).Invoke(null,null) ||
                        !(bool)Utility.GetProperty("locallySupported",Static).GetValue(null) || FrameDebugger.enabled)
                        throw new InvalidOperationException("Local Frame Debugger unavailable or in use.");
                    connection=UnityEditorInternal.ProfilerDriver.connectedProfiler;
                    EditorApplication.isPaused=true;
                    SetCapture(true);
                    armed=true;
                    Debug.Log($"INSPECTOR scene={Lake} menu_s={time:F2} size={bay.lens.pixelWidth}x{bay.lens.pixelHeight} api={SystemInfo.graphicsDeviceType}");
                    return;
                }
                if(++attempt<3 || !FrameDebugger.enabled)return;
                int count=(int)Utility.GetProperty("count",Static).GetValue(null);
                if(count<=0)return;
                var events=(Array)Utility.GetMethod("GetFrameEvents",Static).Invoke(null,null);
                if(events==null || events.Length==0)return;
                var field=events.GetType().GetElementType().GetField("m_Type",Instance);
                var totals=new SortedDictionary<string,int>(StringComparer.Ordinal);
                foreach(var item in events)
                {
                    string name=field.GetValue(item).ToString();
                    totals.TryGetValue(name,out int n);
                    totals[name]=n+1;
                }
                Debug.Log($"INSPECTOR events={events.Length} native_count={count} types={totals.Count}");
                foreach(var pair in totals)Debug.Log($"INSPECTOR type={pair.Key} count={pair.Value}");
                Finish(0);
            }
            catch(Exception ex)
            {
                Debug.LogError("INSPECTOR failed "+ex);
                Finish(1);
            }
        }
    }
}
