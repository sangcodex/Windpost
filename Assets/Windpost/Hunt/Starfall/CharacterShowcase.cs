using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    // Developer stage. The same presentation code runs here and in the Lake scene.
    public sealed partial class CharacterShowcase : MonoBehaviour
    {
        readonly Dictionary<string,string> words=new();
        readonly Duel duel=new();
        readonly int[] rail={StarfallWardrobe.Drift,StarfallWardrobe.Evelyn,StarfallWardrobe.MoonRose,
            StarfallWardrobe.Strand,StarfallWardrobe.Kael,StarfallWardrobe.Meteor,StarfallWardrobe.Lyssia};
        readonly string[] expressions={"","BlinkL","BlinkR","Smile","Frown","Focus","Anger","Surprise","Hurt","Open","Speech"};
        readonly Color[] horizon={new(.145f,.206f,.254f),new(.424f,.345f,.29f),new(.057f,.068f,.103f),new(.684f,.715f,.753f)};
        readonly Color[] suns={new(1,.936f,.87f),new(.67f,.83f,1),new(1,.672f,.43f)};
        Camera eye;
        Light sun;
        Transform dummy,lights;
        Pose body;
        QuayStance stance;
        TideGlint ink;
        Expedition Actor=>body.expedition;
        Hunter hero;
        int style=StarfallWardrobe.Drift,move,view,face,lit,background,step;
        float yaw=-12,pitch=6,zoom=1,elapsed,lifetime,rate=1;
        bool pause,showBones,trace,combo,proof;
        Cut cut;
        float length;
        string[] poses,angles,emotes;
        Font font;
        GUIStyle label;
        int triangles;

        void Awake()
        {
            foreach(var book in Resources.LoadAll<TextAsset>("Hunt"))
                foreach(var line in book.text.Split('\n'))
                {
                    int j=line.IndexOf('=');
                    if(j>0)words[line[..j]]=line[(j+1)..].Trim();
                }
            poses=words["studio.moves"].Split('|');
            angles=words["studio.angle"].Split('|');
            emotes=words["studio.faces"].Split('|');
            font=Resources.Load<Font>("Fonts/sans");
            eye=Art.Node("Inspection",transform).gameObject.AddComponent<Camera>();
            eye.tag="MainCamera";
            eye.clearFlags=CameraClearFlags.SolidColor;
            eye.nearClipPlane=.018f;
            eye.farClipPlane=35;
            eye.allowHDR=false;
            sun=Art.Node("Key",transform).gameObject.AddComponent<Light>();
            sun.type=LightType.Directional;
            RenderSettings.sun=sun;
            RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight=new Color(.37f,.41f,.53f);
            dummy=QuayForge.Dummy(transform);
            dummy.localPosition=Vector3.forward*1.05f;
            dummy.gameObject.SetActive(false);
            body=HunterLivery.Create(transform,0);
            stance=new QuayStance(body,transform);
            lights=Art.Node("Accents",transform);
            ink=new TideGlint(lights,eye.transform);
            SetStage();
            Choose(style);
            StartProof();
        }

        void Choose(int index)
        {
            var look=StarfallWardrobe.Look(index);
            style=index;
            hero=Hunter.Start(look.Role,0,style,look.Weapon);
            hero.ground=true;
            HunterLivery.Wear(body,style);
            triangles=(int)(Actor.Kit.garment.sharedMesh.GetIndexCount(0)+Actor.Kit.face.sharedMesh.GetIndexCount(0))/3;
            face=0;
            Play(0);
        }

        void Play(int index,bool series=false)
        {
            combo=series;
            move=index;
            elapsed=0;
            duel.Interrupt();
            duel.strike=hero.weapon;
            duel.series++;
            var clip=Actor.Kit.clips[index];
            if(!System.Enum.TryParse(clip.name,out cut))cut=Cut.Idle;
            length=cut==Cut.Idle?clip.length:cut==Cut.Draw || cut==Cut.Guard?1.16f:Timing(cut,hero.weapon).total;
            hero.speed=index==1?1.5f:index==2?4:index==3?6:0;
            if(cut!=Cut.Idle)hero.stowed=false;
        }

        void Next(float dt)
        {
            if(dt<=0)return;
            lifetime+=dt;
            elapsed+=dt;
            if(elapsed>=length)
            {
                float excess=elapsed-length;
                if(combo)
                {
                    int count=hero.weapon==Twins?4:hero.weapon==Staff?2:3;
                    step=(step+1)%count;
                    Play(hero.weapon==Staff && step==1?10:4+step,true);
                }
                else {duel.series++;duel.sent=false;}
                elapsed=excess%length;
            }
        }

        void Update()
        {
            if(proof)return;
            var keys=Keyboard.current;
            if(keys!=null && keys.spaceKey.wasPressedThisFrame)pause=!pause;
            var mouse=Mouse.current;
            if(mouse!=null)
            {
                var p=mouse.position.ReadValue();
                if(p.x>Screen.width*.193f && p.x<Screen.width*.817f && p.y>Screen.height*.13f)
                {
                    if(mouse.leftButton.isPressed)
                    {
                        yaw-=mouse.delta.x.ReadValue()*.38f;
                        pitch=Clamp(pitch+mouse.delta.y.ReadValue()*.23f,-29,79);
                    }
                    zoom=Clamp(zoom*Exp(-mouse.scroll.y.ReadValue()*.002f),.33f,2.4f);
                }
            }
            float dt=pause?0:Min(.07f,Time.unscaledDeltaTime)*rate;
            Next(dt);
            Show(dt);
        }

        void Angle(int index)
        {
            view=index;
            yaw=index switch {2=>180,3=>90,5=>177,6=>22,_=>-12};
            pitch=index==4?49:index==5?19:index==1?1:6;
            zoom=1;
        }

        void Show(float dt)
        {
            Backdrop();
            sun.color=suns[lit];
            sun.intensity=lit==1?.67f:1.14f;
            sun.transform.rotation=Quaternion.Euler(34,149+lit*83,0);
            eye.backgroundColor=horizon[background];
            body.root.localPosition=Vector3.zero;
            body.root.rotation=Quaternion.identity;
            body.PreviewStride(elapsed,hero.speed,elapsed/length);
            duel.cut=cut;
            duel.age=elapsed;
            duel.charge=cut==Cut.Draw?Clamp01(elapsed/.87f):0;
            duel.aim=0;
            float t=elapsed/length;
            float bend=Sin(t*PI);
            if(cut==Cut.Roll)
            {
                float p=Clamp01(elapsed/.474f);
                var rot=Quaternion.Euler(360*SmoothStep(0,1,p),0,0);
                body.root.SetPositionAndRotation(Vector3.up*.71f-rot*Vector3.up*.71f,rot);
                body.Turn("Spine",59*bend);
                body.Turn("Head",35*bend);
                body.Turn("LegL",-108*bend);body.Turn("LegR",-101*bend);
                body.Turn("KneeL",117*bend);body.Turn("KneeR",121*bend);
            }
            hero.ground=cut!=Cut.Roll && move!=20;
            if(move==20)body.root.localPosition+=Vector3.up*(.45f*bend);
            bool unarmed=move>=20 && move!=25;
            stance.Animate(hero,duel,ink,lifetime,Sin(2*PI*t)*Clamp01(hero.speed/5));
            Actor.Inspect=move==25?t:0;
            if(unarmed)stance.Equipment.gameObject.SetActive(false);
            Actor.Play(hero,duel,unarmed?null:ink,eye,lifetime,dt,t);
            var kit=Actor.Kit;
            if(unarmed)
            {
                kit.Sample(kit.clips[move].name,t);
                var hips=Art.Find(kit.transform,"Hips");
                hips.localPosition=Vector3.up*(.945f-bend*(move==22 || move==24?.31f:.084f));
                if(move==26 || move==27)
                {
                    float drop=move==26?t:1-t;
                    hips.localPosition=Vector3.up*Lerp(.945f,.17f,drop);
                    hips.localRotation=Quaternion.Euler(-87*drop,0,0);
                    Art.Find(kit.transform,"Spine").localRotation=Quaternion.identity;
                    Art.Find(kit.transform,"Chest").localRotation=Quaternion.identity;
                }
                if(move==24)
                {
                    float sit=SmoothStep(0,1,Min(1,bend*1.75f));
                    hips.localPosition=Vector3.up*(.945f-.392f*sit);
                    hips.localRotation=Quaternion.identity;
                    Art.Find(kit.transform,"Spine").localRotation=Quaternion.Euler(6*sit,0,0);
                    Art.Find(kit.transform,"Chest").localRotation=Quaternion.identity;
                    foreach(var bone in kit.bones)
                    {
                        float angle=bone.name switch
                        {
                            "LowerArmL" or "LowerArmR"=>-43,
                            "UpperArmL" or "UpperArmR"=>-15,
                            _=>float.NaN
                        };
                        if(!float.IsNaN(angle))bone.localRotation=Quaternion.Euler(angle*sit,0,0);
                    }
                    Actor.Settle(sit,true);
                }
                else if(move==22 || move==21 || move==23)Actor.Settle(bend,false);
            }
            for(int i=1;i<expressions.Length;i++)
                if(face!=0 || i==4 || i==7)kit.Expression(expressions[i],i==face?1:0);
            if(showBones)
                foreach(var b in kit.bones)
                    if(b.parent && b.parent!=kit.transform && b.name!="Hips")
                        ink.Line(b.position,b.parent.position,.009f,Color.yellow);
            if(trace && !unarmed)
            {
                for(int k=0;k<(hero.weapon==Twins?2:1);k++)
                {
                    var blade=DisplayedBlade(k);
                    var tip=blade.position+blade.up*Length[hero.weapon];
                    ink.Line(blade.position,tip,.014f,Color.cyan);
                    if(!Swing(cut) || Missile(hero.weapon))continue;
                    Vector3 prev=default;
                    for(int j=0;j<=36;j++)
                    {
                        Blade(cut,hero.weapon,j/36f,out _,out var end,k==1);
                        if(j>0)ink.Line(prev,end,.008f,Color.cyan,.48f);
                        prev=end;
                    }
                }
            }
            if(dummy.gameObject.activeSelf && Swing(cut) && !duel.sent)
            {
                var b=stance.Held(hero.weapon,false);
                var p=b.position+b.up*Clamp(Vector3.Dot(dummy.position+Vector3.up*.81f-b.position,b.up),0,Length[hero.weapon]);
                if((p-dummy.position-Vector3.up*.81f).magnitude<.4f && elapsed>=Timing(cut,hero.weapon).start)
                {
                    ink.Burst(p,new Color(1,.65f,.25f),12,.66f,Impact.Splinter);
                    duel.sent=true;
                }
            }
            ink.Render(dt);
            var center=Vector3.up*.81f;
            float distance=view==5?4.5f:3.88f;
            if(hero.weapon==Heavy && view!=5)
            {
                center.y=1.018f;
                distance=4.39f;
                if(move==25){center.y=.9f;distance=5.23f;}
            }
            if(hero.weapon==Staff && view!=5){center.y=1.03f;distance=4.42f;}
            if(unarmed && view!=5)center.y+=move==20?.32f*bend:move>=26?-.25f:0;
            eye.fieldOfView=view==5?51:34;
            if(view==1)
            {
                center=Art.Find(kit.transform,"Head").position+Vector3.up*.103f;
                distance=.68f;
            }
            if(view==6)
            {
                var blade=DisplayedBlade(0);
                center=blade.position+blade.up*(Length[hero.weapon]*.41f);
                distance=1.19f+Length[hero.weapon]*1.27f;
            }
            var look=Quaternion.Euler(pitch,yaw+180,0);
            eye.transform.SetPositionAndRotation(center-look*Vector3.forward*(distance*zoom),look);
        }

        Transform DisplayedBlade(int side)
        {
            var blade=Actor.Blade(side);
            return blade && blade.gameObject.activeInHierarchy?blade:stance.Held(hero.weapon,side==1);
        }

        void OnDestroy()
        {
            ink?.Dispose();
            if(dial)Destroy(dial);
        }
    }
}
