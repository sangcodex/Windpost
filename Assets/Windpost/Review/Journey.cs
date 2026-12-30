using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        public bool PenDown {get;private set;}
        IEnumerator InkStroke(Tool tool,Vector2[] controls,int duration,Kind asset=Kind.Cottage,int pathStyle=0)
        {
            phase="Drawing "+tool+" "+asset;
            if(tool==Tool.House || tool==Tool.Yard || tool==Tool.Garden)brush.Select(asset);
            else if(tool==Tool.Road)brush.Line(Ink.Path,pathStyle);
            else brush.Choose(tool);
            yield return Wait(4);
            int before=world.revision;
            Vector2 last=Vector2.zero;
            PenDown=true;
            for(int f=0;f<duration;f++)
            {
                float progress=SmoothStep(0,1,f/(duration-1f))*(controls.Length-1);
                int j=(int)progress;
                Vector2 place=Vector2.Lerp(controls[j],controls[Min(j+1,controls.Length-1)],progress-j);
                Vector3 screen=lens.WorldToScreenPoint(place.Up(Max(0,world.field.Ground(place))));
                Vector2 px=screen;
                if(px.x<0 || px.x>Screen.width || px.y<0 || px.y>Screen.height)
                    throw new InvalidOperationException("Outside drawing area "+asset+" "+px);
                if(f==0 && ui.Hit(px)!="")throw new InvalidOperationException("Pointer hits "+ui.Hit(px)+" while drawing "+asset);
                Pointer(px,f==0,true,false,px-last,false,false,0,true,false);
                last=px;
                yield return Wait(1);
            }
            yield return Wait(5);
            Pointer(last,false,false,true,Vector2.zero,false,false,0,true,false);
            PenDown=false;
            Debug.Log($"INK {asset} done={world.revision>before} note={brush.note} start={controls[0]} end={controls[controls.Length-1]}");
            Check(world.revision>before,"The pen was rejected: "+brush.note);
            yield return Wait(duration>20?14:8);
        }

        IEnumerator PanTo(Vector2 focus,float angle,float tilt,float radius,int length)
        {
            Vector2 p0=State.focus;
            float a=State.heading,e=State.elevation,d=State.zoom;
            for(int j=0;j<length;j++)
            {
                float f=SmoothStep(0,1,j/(length-1f));
                State.focus=Vector2.Lerp(p0,focus,f);
                State.heading=LerpAngle(a,angle,f);
                State.elevation=Lerp(e,tilt,f);
                State.zoom=Lerp(d,radius,f);
                yield return Wait(1);
            }
        }

        IEnumerator Film()
        {
            sound.Cue=(key,pitch,gain)=>foley.Add(string.Format(CultureInfo.InvariantCulture,"{0},{1},{2:F4},{3:F4}",proofFrames,key,pitch,gain));
            prefs.pace=0;
            Recent=0;
            yield return Wait(49);
            Tap("gallery");
            yield return Wait(32);
            gallery.Rotate(new Vector2(-53,9));
            Act("clay");
            yield return Wait(28);
            Act("clay");
            gallery.Show(9);
            yield return Wait(41);
            gallery.Show(10);
            yield return Wait(32);
            Tap("back");yield return Wait(12);
            Tap("new");
            Slots[3]=null;
            yield return Wait(17);
            Tap("slot/4");yield return Wait(17);
            Tap("preset");yield return Wait(21);
            NewTown(4,0,false,116);
            yield return Wait(17);
            yield return PanTo(new Vector2(0,1.5f),1,54,66,43);
            yield return InkStroke(Tool.House,new[]{new Vector2(3.5f,-10.74f),new Vector2(11.92f,-4.23f)},37,Kind.PostOffice);
            yield return InkStroke(Tool.House,new[]{new Vector2(-12.82f,-9.47f),new Vector2(-3.89f,-3.63f)},43,Kind.Cottage);
            yield return InkStroke(Tool.House,new[]{new Vector2(5.41f,3.86f),new Vector2(10.72f,8.78f)},34,Kind.Windmill);
            yield return InkStroke(Tool.Water,new[]{new Vector2(-.39f,-16.5f),new Vector2(.66f,-10),new Vector2(-.82f,-4),
                Vector2.zero,new Vector2(1.44f,5),new Vector2(-.25f,9.5f),new Vector2(-1.84f,13.17f)},72);
            yield return InkStroke(Tool.Road,new[]{new Vector2(-6.9f,-2.26f),new Vector2(-6,0),new Vector2(-3.8f,0),
                new Vector2(3.85f,0),new Vector2(6,0),new Vector2(7.14f,-2.80f)},62,Kind.Cottage,1);
            Check(world.field.spans.Count==1,"Film failed to build a bridge");
            yield return Still("built",14);
            yield return InkStroke(Tool.Garden,new[]{new Vector2(-11.38f,1.75f),new Vector2(-10f,5.9f),new Vector2(-6.35f,9.46f)},28,Kind.Cherry);
            yield return InkStroke(Tool.Garden,new[]{new Vector2(2.52f,-6.69f)},9,Kind.Fir);
            yield return InkStroke(Tool.Garden,new[]{new Vector2(-8,1.15f),new Vector2(-5.45f,2.06f)},16,Kind.Lupine);
            yield return InkStroke(Tool.Yard,new[]{new Vector2(6,1.48f)},9,Kind.Bench);
            yield return InkStroke(Tool.Yard,new[]{new Vector2(8.29f,.41f)},9,Kind.Lamp);
            yield return InkStroke(Tool.Yard,new[]{new Vector2(-7.87f,-1.73f)},9,Kind.Postbox);
            yield return InkStroke(Tool.Garden,new[]{new Vector2(12.86f,-1.85f)},9,Kind.Birch);
            yield return InkStroke(Tool.Yard,new[]{new Vector2(-11.37f,-.18f)},9,Kind.Well);
            brush.Choose(Tool.Survey);
            Save();
            yield return PanTo(new Vector2(0,-1.42f),-38,26,36,56);
            State.spawn=new Vector2(-6,0);
            Act("switch");view.SetLook(-90,17);
            yield return Wait(52);
            yield return Travel(new Vector2(-1.67f,0),false);
            yield return Still("deck",17);
            yield return Travel(new Vector2(6,0),true);
            if(hero.Nearby(life.CatPosition)=="use_bench")
            {
                Interact();yield return Wait(32);Interact();yield return Wait(8);
            }
            for(int i=0;i<32;i++)
            {
                view.SetLook(Lerp(-90,0,SmoothStep(0,1,i/31f)),12);
                yield return Wait(1);
            }
            Lot house=State.map.lots.Find(o=>o.kind==Kind.PostOffice);
            yield return Travel(house.Door,false);
            if(hero.Nearby(life.CatPosition)=="use_house")Interact();
            else hero.GoInside(house);
            foley.Add(proofFrames+",fire,1,0.83");
            view.SetLook(3,8);
            yield return Wait(17);
            for(int i=0;i<72;i++)
            {
                view.SetLook(Lerp(3,-46,SmoothStep(0,1,i/71f)),9.4f);
                yield return Wait(1);
            }
            foley.Add(proofFrames+",/fire,1,0");
            hero.GoOutside();
            view.SetLook(17,15);
            yield return Wait(12);
            Act("switch");
            yield return Wait(54);
            Act("mail");
            yield return Wait(42);
            if(State.mail.Count>0)Act("read");
            yield return Wait(36);
            Back();
            yield return Wait(13);
            Act("home");
            yield return Wait(24);
            NewTown(3,0,true,116);
            yield return Wait(27);
            Act("switch");
            yield return Wait(57);
            Check(hero.Nearby(life.CatPosition)=="pet","Missing cat");
            Interact();
            yield return Still("kitten",29);
            yield return Wait(43);
            Act("switch");
            yield return Wait(13);
            yield return PanTo(Vector2.zero,-11,28,51,49);
            Hidden=true;
            yield return PanTo(new Vector2(1,-2),14,21,38,89);
            ChangeTime(14.73f,1);
            yield return PanTo(new Vector2(1,-2),33,17,33,77);
            ChangeTime(16.24f,2);
            yield return PanTo(new Vector2(1,-1),6,23,41,87);
            ChangeTime(15.64f,3);
            yield return PanTo(Vector2.zero,-24,31,52,78);
            for(int i=0;i<143;i++)
            {
                ChangeTime(Lerp(15.64f,20.49f,SmoothStep(0,1,i/142f)),3);
                State.heading+=.142f;
                yield return Wait(1);
            }
            yield return Still("last",24);
            yield return Wait(18);
            Check(foley.Count>12,"Missing recorded audio cues");
            File.WriteAllLines(Path.Combine(proofDir,"sound.csv"),foley);
            File.WriteAllText(Path.Combine(proofDir,"total.txt"),proofFrames.ToString());
            Debug.Log("FILM FINISHED "+proofFrames);
        }
    }
}
