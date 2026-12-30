using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class WharfArt
    {
        Transform bollard;

        void LandingPost(Wharf w)
        {
            float rail=w.type==Works.Pier?w.Half.x-.24f:1.59f;
            var post=Art.Model("Seafolk/MooringPost",root);
            post.localPosition=new Vector3(-rail,.016f,1.04f);
            post.localRotation=Quaternion.Euler(0,-90,0);
            post.localScale=Vector3.one*(w.type==Works.Pier?.56f:.8f);
            bollard=Art.Find(post,"Hitch");
        }

        internal Vector3 Cleat(float abeam)
        {
            if(abeam<0 && bollard)return bollard.position;
            if(source.type==Works.PierHead)return root.TransformPoint(1.38f,.64f,1.37f);
            return root.TransformPoint(.826f,.49f,1.746f);
        }
    }

    public sealed partial class HuntTides
    {
        sealed class Pen
        {
            public readonly Transform frame,net,pot,hitch;
            public int marker;
            public Pen(Transform root)
            {
                frame=Art.Node("Breeding pen",root);
                net=Art.Model("Seafolk/TideNet",frame);
                pot=Art.Model("Seafolk/CreelPot",frame);
                pot.localScale=Vector3.one*.713f;
                hitch=Art.Find(pot,"Hitch");
            }
        }

        readonly Pen[] pens=new Pen[4];
        readonly Wharf[] closePier=new Wharf[4];
        readonly float[] distances=new float[4];
        internal int Pens {get;private set;}

        Wharf NurseryDisplay(Vector2 here,float t)
        {
            for(int i=0;i<closePier.Length;i++){closePier[i]=null;distances[i]=625;}
            if(game.Running && Rider(game.Local).pos.y<20)
            foreach(var dock in State.works)
            {
                if(!dock.stocked)continue;
                float d=(dock.at-here).sqrMagnitude;
                if(d>=distances[^1])continue;
                int index=distances.Length-1;
                while(index>0 && d<distances[index-1])
                {
                    distances[index]=distances[index-1];closePier[index]=closePier[index-1];
                    index--;
                }
                distances[index]=d;closePier[index]=dock;
            }
            Pens=0;
            for(int j=0;j<closePier.Length;j++)
            {
                var dock=closePier[j];
                if(dock==null)
                {
                    if(pens[j]!=null && pens[j].frame.gameObject.activeSelf)pens[j].frame.gameObject.SetActive(false);
                    continue;
                }
                Pens++;
                var display=pens[j]??=new Pen(root);
                if(!display.frame.gameObject.activeSelf)display.frame.gameObject.SetActive(true);
                if(display.marker!=dock.id)
                {
                    display.marker=dock.id;
                    display.frame.rotation=Quaternion.Euler(0,dock.yaw,0);
                }
                float deck=WharfArt.Top(Terrain,dock);
                var outboard=dock.at+dock.Forward*2.27f;
                float water=Level(outboard);
                float draw=Max(.027f,water-Terrain.Ground(outboard));
                bool stow=draw<.29f || grid.Basin(outboard)!=grid.Basin(dock.Net) ||
                    Docked && (outboard-Boat).sqrMagnitude<4.6f || Nearest(outboard,.24f)!=null;
                float drop=Min(.83f,draw*.83f);
                float wake=.019f*Sin(t*3+dock.id);
                display.net.position=stow?dock.Net.Up(deck+.062f):outboard.Up(water-drop+wake);
                display.net.localScale=stow?new Vector3(.595f,.094f,.77f):new Vector3(.83f,drop/.83f,1);
                Vector2 moor=dock.at-dock.Axis*(dock.Half.x-.181f)+dock.Forward*1.521f;
                Vector2 cove=outboard-dock.Axis*.566f+dock.Forward*.281f;
                bool clear=!stow && Nearest(cove,.36f)==null && Level(cove)-Terrain.Ground(cove)>.562f;
                display.pot.position=clear?cove.Up(Level(cove)-.447f+wake):moor.Up(deck+.02f);
                if(clear)Painter(display.hitch.position,pieces[dock.id].Cleat(-1),.039f,Muslin);
            }
            return closePier[0];
        }
    }
}
