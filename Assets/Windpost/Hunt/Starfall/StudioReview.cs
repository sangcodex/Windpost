using System;
using System.Collections;
using System.IO;
using UnityEngine;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class CharacterShowcase
    {
        bool proofPanel;
        string folder;
        float maxGrip;
        int samples;
        int poseSamples;
        float maxTravel,maxFlex;

        void CheckPose(int frame)
        {
            poseSamples++;
            float travel=Actor.SocketTravel,flex=Actor.HandAngle;
            maxTravel=Mathf.Max(travel,maxTravel);
            maxFlex=Mathf.Max(flex,maxFlex);
            maxGrip=Mathf.Max(Actor.GripError,maxGrip);
            bool grounded=move==21 || move==22 || move==23 || move==24;
            if(!(travel<=.06f && flex<=90 && Actor.GripError<=.003f && (!grounded || Actor.AnkleHeight>=.06f)))
                throw new InvalidOperationException($"Pose {Actor.Kit.name}/{Actor.Kit.clips[move].name}/{frame} "+
                    $"shoulder={travel:F5} angle={flex:F2} grip={Actor.GripError:F6} ankle={Actor.AnkleHeight:F5}");
        }

        void StartProof()
        {
            var args=Environment.GetCommandLineArgs();
            int i=Array.IndexOf(args,"--studio-proof");
            if(i<0 || i+1>=args.Length || Array.IndexOf(args,"--windpost-test")<0)return;
            proof=true;
            folder=Path.GetFullPath(args[i+1]);
            Directory.CreateDirectory(folder);
            Time.captureFramerate=60;
            Application.targetFrameRate=-1;
            QualitySettings.vSyncCount=0;
            StartCoroutine(Guard());
        }

        IEnumerator Guard()
        {
            var run=Review();
            while(true)
            {
                try{if(!run.MoveNext())break;}
                catch(Exception e){Debug.LogException(e);Application.Quit(1);yield break;}
                yield return run.Current;
            }
            Debug.Log($"STARFALL_POSE poses={poseSamples} shoulder={maxTravel:F5} angle={maxFlex:F2} OK");
            Debug.Log($"STARFALL_STUDIO samples={samples} max_grip={maxGrip:F7} OK");
            Application.Quit();
        }

        void Save(string key)
        {
            var image=ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(folder,key+".png"),image.EncodeToPNG());
            Destroy(image);
        }

        IEnumerator Review()
        {
            int frame=0;
            bool record=Array.IndexOf(Environment.GetCommandLineArgs(),"--studio-film")>=0;
            var end=new WaitForEndOfFrame();
            for(int k=0;k<8;k++){Show(.016f);yield return end;}
            foreach(int i in rail)
            {
                Choose(i);
                string actor=Actor.Kit.name;
                for(int j=0;j<7;j++)
                {
                    Angle(j);
                    Actor.ForceDetail=-1;
                    Show(1f/60);yield return end;
                    Save(actor+"-"+j);
                }
                Angle(0);
                Actor.ForceDetail=1;
                Show(0);yield return end;
                Save(actor+"-far");
                Actor.ForceDetail=0;
                proofPanel=i==StarfallWardrobe.Drift;
                if(proofPanel){Show(0);yield return end;Save("Showcase");proofPanel=false;}
                var moves=hero.weapon==Heavy?new[]{4,5,6,8,9,17,2}:i==7?new[]{10,4,9,17,2}:new[]{4,5,6,7,9,17,2};
                foreach(int index in moves)
                {
                    Play(index);
                    yaw=hero.weapon==Heavy?-35:24;
                    pitch=9;
                    zoom=hero.weapon==Heavy?1.47f:1.13f;
                    int ticks=index==9 || index==2?22:36;
                    for(int n=0;n<=ticks;n++)
                    {
                        float dt=length/ticks;
                        elapsed=n*dt;
                        lifetime+=dt;
                        Show(dt);
                        CheckPose(n);
                        samples++;
                        yield return end;
                        if(record && index>=4 && index<=10)Save($"Action-{frame++:D4}");
                        if(n==8 || n==17 || n==25)Save($"{actor}-{cut}-{index}-{n}");
                    }
                }
                Angle(0);
                foreach(int index in new[]{0,1,3,11,12,13,14,15,16,18,19,20,21,22,23,24,25,26,27})
                {
                    Play(index);
                    const int intervals=32;
                    for(int n=0;n<=intervals;n++)
                    {
                        elapsed=length*n/intervals;
                        lifetime+=length/intervals;
                        Show(length/intervals);
                        CheckPose(n);
                        yield return end;
                        if(n==intervals/2 || (index==26 && n==intervals))
                            Save($"{actor}-{Actor.Kit.clips[index].name}-{(n==intervals?8:4)}");
                    }
                }
            }
            for(int k=0;k<35;k++)
            {
                Choose(rail[k%rail.Length]);
                Show(.016f);
                yield return end;
                if(body.root.GetComponentsInChildren<ExpeditionKit>(true).Length!=1)
                    throw new InvalidOperationException("Stale skin");
            }
        }
    }
}
