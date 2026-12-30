using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class CharacterShowcase
    {
        static readonly Color Sea=new Color32(15,34,45,242), Gold=new Color32(255,204,126,255),
            TextColor=new Color32(230,237,230,255),Teal=new Color32(91,222,210,255);
        void RectAt(Rect box,Color color)=>GUI.DrawTexture(box,Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color.linear,0,2);
        void TextAt(string text,float x,float y,int size,Color color,float width=241)
        {
            label.fontSize=size;
            label.normal.textColor=color;
            GUI.Label(new Rect(x,y,width,36),text,label);
        }

        bool Key(string text,float x,float y,float w,bool on=false)
        {
            var box=new Rect(x,y,w,32);
            RectAt(box,on?Gold:box.Contains(Event.current.mousePosition)?new Color(.19f,.34f,.39f):new Color(.112f,.244f,.279f));
            TextAt(text,x,y-2,16,on?Sea:TextColor,w);
            return GUI.Button(box,GUIContent.none,GUIStyle.none);
        }

        void OnGUI()
        {
            if(proof && !proofPanel || !eye)return;
            label??=new GUIStyle{font=font,alignment=TextAnchor.MiddleCenter,clipping=TextClipping.Clip};
            float scale=Min(Screen.width/1440f,Screen.height/830f);
            var original=GUI.matrix;
            GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));
            float width=Screen.width/scale,height=Screen.height/scale,x=width-260;
            RectAt(new Rect(18,18,246,705),Sea);
            TextAt("R U N E    H U N T E R S",21,28,14,Gold);
            TextAt(words["studio.title"],21,58,23,TextColor);
            for(int j=0;j<rail.Length;j++)
            {
                int i=rail[j];
                if(Key(words["starfall.name."+StarfallWardrobe.Look(i).DefaultSkin]+"   /   "+words["outfit."+i],
                    33,101+j*36,216,style==i))Choose(i);
            }
            TextAt(words["studio.view"],21,355,16,Teal);
            for(int i=0;i<angles.Length;i++)
                if(Key(angles[i],33+i%3*74,394+i/3*38,68,view==i))Angle(i);
            if(Key(words["studio.light"]+"  "+(lit+1),107,470,68))lit=(lit+1)%suns.Length;
            if(Key(words["studio.back"]+"  "+(background+1),181,470,68))background=(background+1)%horizon.Length;
            if(Key(words["studio.face"]+"    "+emotes[face],33,517,216))face=(face+1)%expressions.Length;
            if(Key(words[Labels[hero.weapon]],33,560,122))
            {
                hero.weapon=(hero.weapon+1)%Length.Length;
                Play(0);
            }
            if(Key(words[hero.stowed?"studio.draw":"studio.equip"],161,560,88))
            {
                Play(0);
                hero.stowed=!hero.stowed;
            }
            TextAt(words["studio.stats"]+"    "+(Actor.ForceDetail==1?Actor.Kit.far.sharedMesh.GetIndexCount(0)/3:triangles),21,605,15,TextColor);
            TextAt(words["studio.note"],21,659,14,Gold);
            RectAt(new Rect(x,18,242,673),Sea);
            TextAt(words["studio.motion"],x,29,19,Gold);
            for(int i=0;i<poses.Length;i++)
                if(Key(poses[i],x+13+i%3*74,77+i/3*38,68,i==move))Play(i);
            if(Key(words["studio.combo"],x+13,470,105,combo)){step=0;Play(4,true);pause=false;}
            if(Key(words["studio.dummy"],x+124,470,105,dummy.gameObject.activeSelf))
                dummy.gameObject.SetActive(!dummy.gameObject.activeSelf);
            if(Key(words["studio.rig"],x+13,512,68,showBones))showBones=!showBones;
            if(Key(words["studio.trail"],x+87,512,68,trace))trace=!trace;
            if(Key(words["studio.fx"],x+161,512,68,lights.gameObject.activeSelf))
                lights.gameObject.SetActive(!lights.gameObject.activeSelf);
            if(Key("LOD "+(Actor.ForceDetail<0?"Auto":Actor.ForceDetail.ToString()),x+13,556,216))
                Actor.ForceDetail=Actor.ForceDetail==1?-1:Actor.ForceDetail+1;
            TextAt(words["studio.speed"]+"   "+rate.ToString("F2")+" x",x,594,15,TextColor);
            rate=GUI.HorizontalSlider(new Rect(x+18,642,206,24),rate,.05f,1.65f);
            float y=height-91;
            RectAt(new Rect(18,y,width-36,73),Sea);
            if(Key(words[pause?"studio.play":"studio.pause"],32,y+21,87,true))pause=!pause;
            if(Key(words["studio.step"],125,y+21,80)){pause=true;Next(1f/60);}
            float spanWidth=width-612;
            var span=Timing(cut,hero.weapon);
            if(Swing(cut))RectAt(new Rect(236+spanWidth*span.start/length,y+20,spanWidth*(span.end-span.start)/length,6),Teal);
            float value=GUI.HorizontalSlider(new Rect(228,y+33,spanWidth+16,28),elapsed,0,length);
            if(Abs(value-elapsed)>.0001f){pause=true;elapsed=value;}
            string stage=elapsed<span.start?"studio.start":elapsed<span.end?"studio.hit":"studio.recover";
            TextAt(poses[move]+"    "+(Swing(cut)?words[stage]:"")+$"     {elapsed:F3} / {length:F3} s",width-358,y+18,18,TextColor,320);
            GUI.matrix=original;
        }
    }
}
