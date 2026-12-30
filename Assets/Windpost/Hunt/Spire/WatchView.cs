using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        float oldPitch,oldYaw;
        float sightFov=24;
        Texture2D reticle;
        int distanceTo=-1,lensScale=-1,rotor=-1;
        string optics,focusName;
        bool trackingHull;

        void WindCamera()
        {
            Cutaway(false);
            if(restView!=Resting.Pealing)
            {
                oldPitch=pitch;oldYaw=yaw;
                var peer=State.players[1-Local];
                var side=peer.pos-Me.pos;
                windingSide=peer.active && side.x>0 && side.sqrMagnitude<4?-1:1;
                yaw=-87*windingSide;pitch=18;
                restView=Resting.Pealing;
            }
            float turn=SmoothStep(0,1,keep.DriveAge/HuntKeep.ResumeAt);
            var target=Me.pos+new Vector3(.14f,1.033f+turn*.176f,-.163f);
            yaw=windingSide*Clamp(yaw*windingSide,-107,-74);
            var q=Quaternion.Euler(Clamp(pitch,7,44),yaw-turn*5.14f*windingSide,0);
            Vector3 arm=q*Vector3.back;
            Eye.fieldOfView=65;
            Eye.transform.SetPositionAndRotation(target+arm*1.652f,q);
            Shader.SetGlobalVector(subjectId,new Vector4(target.x,target.y,target.z,.813f));
            Prompt=T("spire.wind");
        }
        int windingSide;

        HuntInput LensCommand()
        {
            var move=new Vector2((Down(Key.D)?1:0)-(Down(Key.A)?1:0),(Down(Key.W)?1:0)-(Down(Key.S)?1:0));
            yaw=Clamp(yaw,-76,76);
            pitch=Clamp(pitch,-14,36);
            return new HuntInput{
                sighting=true,move=move.normalized.Turn(yaw),yaw=yaw,elevation=-pitch,
                interact=Press(Key.E),jump=Press(Key.Space),
                mark=Press(Key.M) || Mouse.current!=null && Mouse.current.leftButton.wasPressedThisFrame
            };
        }

        void SightCamera()
        {
            if(restView!=Resting.Scope)
            {
                oldPitch=pitch;oldYaw=yaw;
                yaw=State.keep.watch.azimuth;
                pitch=State.keep.watch.Inclination;
                restView=Resting.Scope;
            }
            Cutaway(true);
            Eye.fieldOfView=sightFov;
            Eye.transform.SetPositionAndRotation(keep.ScopeQuay,keep.ScopeRotation);
            Prompt=T("spire.view");
        }

        static Texture2D MakeReticle()
        {
            const int n=704;
            var image=new Texture2D(n,n,TextureFormat.RGBA32,false){name="Port sight",wrapMode=TextureWrapMode.Clamp};
            var pixels=new Color32[n*n];
            Color32 shell=new Color32(2,6,8,250),rim=new Color32(185,123,54,250),
                engrave=new Color32(251,211,131,244),patina=new Color32(29,81,81,249),
                ink=new Color32(10,29,26,213),glare=new Color32(255,213,128,231);
            for(int j=0;j<n;j++)
            for(int i=0;i<n;i++)
            {
                float x=i+.5f-n/2,y=j+.5f-n/2,r=Sqrt(x*x+y*y);
                Color32 dye;
                if(r>343)dye=shell;
                else if(r>339 || r>329 && r<331 || r>319 && r<321)dye=engrave;
                else if(r>332)dye=rim;
                else if(r>317)
                {
                    float a=Atan2(x,y)*Rad2Deg;
                    bool large=Abs(DeltaAngle(0,a*12))<6;
                    bool tick=r<324 && Abs(DeltaAngle(0,a*120))<19;
                    dye=large || tick?engrave:patina;
                }
                else if(r>313)dye=ink;
                else
                {
                    float d=Min(Abs(x),Abs(y)),h=Max(Abs(x),Abs(y));
                    bool big=Abs(h-Round(h/72)*72)<.91f;
                    bool small=Abs(h-Round(h/18)*18)<.71f;
                    bool cross=h>8 && (d<.69f || big && d<10 || small && d<5.5f);
                    if(r>8 && r<9.55f || r<1.76f || cross && h<12)dye=glare;
                    else if(cross)dye=ink;
                    else dye=new Color32(4,20,23,(byte)RoundToInt(87*SmoothStep(0,1,InverseLerp(243,315,r))));
                }
                pixels[j*n+i]=dye;
            }
            image.SetPixels32(pixels);
            image.Apply(false,true);
            return image;
        }

        void WatchPaper()
        {
            if(!reticle)reticle=MakeReticle();
            float span=Min(height*.916f,width*.981f);
            float x=(width-span)*.5f,y=(height-span)*.5f;
            GUI.DrawTextureWithTexCoords(new Rect(0,0,width,height),reticle,
                new Rect(-x/span,-y/span,width/span,height/span));
            int a=RoundToInt(Repeat(State.keep.watch.azimuth,360))%360;
            int z=RoundToInt(10*Tan(61*Deg2Rad*.5f)/Tan(sightFov*Deg2Rad*.5f));
            if(a!=rotor || z!=lensScale)
            {
                rotor=a;lensScale=z;
                optics=T("spire.axes",a,.1f*z);
            }
            int d=keep.PlotSight(out var end,out bool skiff)?RoundToInt((end.Flat()-Me.pos.Flat()-Vector2.down*6).magnitude):0;
            if(d!=distanceTo || skiff!=trackingHull)
            {
                trackingHull=skiff;distanceTo=d;
                focusName=d==0?T("spire.off"):T(skiff?"spire.vessel":"spire.distance",d);
            }
            Text(optics,0,3,width,37,20,Gold,true);
            if(!HidePrompts && !CompactHud)Text(T(UsingPad?"tidehud.lens":"spire.view"),0,height-38,width,33,18,Paper,true);
            float middle=width*.5f;
            Bar(middle-127,height-y-span*.167f,254,32,Dark,14);
            Text(focusName,middle-127,height-y-span*.167f,254,32,17,Green,true);
        }
    }
}
