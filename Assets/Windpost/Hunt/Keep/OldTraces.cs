using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        // Reveal the detail suggested by the note, at its source in the room.
        // OldBerth models face south. These offsets face the visitor in the hall basis.
        readonly Transform[] traces=new Transform[3];
        readonly float[] traceLift=new float[3];
        internal float Unfolding(int house)=>traceLift[house];

        void Folded(int index,Vector3 center)
        {
            var c=new Carving();
            Vector3 at;
            switch(index)
            {
                case 0:
                    // The starboard pan is .589 m below the end of the beam.
                    at=center+V(.422f,1.386f,.914f);
                    c.Block(V(0,.015f,0),.213f,.008f,.18f,Ivory);
                    foreach(int side in new[]{-1,1})
                    {
                        c.Beam(V(.104f*side,.018f,0),V(.179f*side,.067f,0),.172f,.008f,Ivory);
                        c.Tube(V(.021f*side,.034f,-.006f),V(.043f*side,.092f,.003f),.023f,Ivory,6);
                        c.Tube(V(.022f*side,.073f,0),V(.023f*side,.146f,.009f),.04f,Ivory,7);
                        c.Tube(V(.023f*side,.143f,.009f),V(.022f*side,.158f,.009f),.032f,Ivory,7);
                    }
                    for(int j=0;j<4;j++)
                    {
                        var p=V(-.079f+j*.032f,.021f,-.041f-.038f*(j%2));
                        c.Tube(p,p+V(0,.021f,0),.016f,Glass,5);
                    }
                    break;
                case 1:
                    // A hatch drawn into a crease of the paper. Reuse the actual
                    // two porcelain / five copper order on the gaol release.
                    at=center+V(-.083f,.835f,.681f);
                    var sheet=Carving.Color(0xe9cb93,Carving.Fabric);
                    c.Block(V(0,.169f,.044f),.461f,.344f,.013f,sheet);
                    c.Block(V(0,.173f,.028f),.373f,.263f,.009f,Oak);
                    c.Block(V(0,.164f,.021f),.348f,.236f,.007f,Slate);
                    for(int s=-1;s<=1;s+=2)
                    {
                        var edge=V(.229f*s,.006f,.043f);
                        var fold=V(.316f*s,.184f,-.013f);
                        var top=V(.229f*s,.336f,.043f);
                        c.Triangle(edge,top,fold,sheet);
                        c.Triangle(edge,fold,top,sheet);
                        c.Beam(V(s*.086f,.317f,.033f),V(s*.21f,.317f,.033f),.008f,.008f,Oak);
                    }
                    for(int j=0;j<7;j++)
                    {
                        float x=(j<2?.08f*(j-.5f):.066f*(j-4)),y=j<2?.217f:.116f;
                        c.Tube(V(x,y,.024f),V(x,y,.004f),.024f,j<2?Glass:Gilt,9);
                    }
                    c.Block(V(0,.017f,.118f),.461f,.019f,.192f,sheet);
                    c.Block(V(0,.165f,.016f),.006f,.247f,.006f,Oak);
                    c.Block(V(0,.289f,.017f),.374f,.011f,.005f,BrassEdge);
                    break;
                default:
                    at=center+V(-.484f,1.724f,.753f);
                    for(int j=0;j<9;j++)
                    {
                        var p=V(.018f*Sin(j*.51f),.024f*j,.068f+.003f*j);
                        c.Beam(p,p+V(.009f,.016f,0),.009f,.013f,Flag);
                        if(j<3)continue;
                        int side=j%2==0?1:-1;
                        var end=p+V(.059f*side,.026f,0);
                        c.Beam(p,end,.016f,.012f,j<6?Flag:Red);
                        c.Tube(end,end+V(.021f*side,.028f,0),.01f,j<6?Flag:Red,5);
                    }
                    for(int j=0;j<13;j++)
                    {
                        var p=V((j-6)*.021f,.013f*Cos(1.31f*j),.064f);
                        c.Beam(p,p+V(.015f,.005f,0),.012f,.01f,Red);
                    }
                    break;
            }
            var item=traces[index]=Bake(c,inside,"Notes in the cloth");
            item.localPosition=at;
            Show(item,false);
        }

        void Reveal(int house,bool read,float dt)
        {
            var item=traces[house];
            Show(item,read);
            if(!read){traceLift[house]=0;return;}
            if(traceLift[house]>=1)return;
            float u=traceLift[house]=MoveTowards(traceLift[house],1,dt*2.56f);
            item.localScale=new Vector3(1,SmoothStep(.016f,1,u),1);
        }
    }
}
