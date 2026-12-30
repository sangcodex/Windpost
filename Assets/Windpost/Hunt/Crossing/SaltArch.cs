using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;
using static Windpost.Atolls;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        readonly Pose[] islands=new Pose[Count];
        Transform reed,cowl,vane,letters,scar,lid,amber,screen;
        Light lowLight,mailLight,hornLight;
        float screenHeight=-1;
        bool hasLetters;
        internal Transform Isle(int i)=>islands[i].root;
        internal Transform Shutter=>screen;
        internal Transform Cone=>cowl;
        internal Transform Beacon=>reed;
        internal Transform Pouch=>letters;
        internal Transform ValveLeaf=>lid;
        internal Transform Jewel=>amber;

        void PlantIslands()
        {
            for(int i=0;i<Count;i++)
            {
                string path="Cays/"+Names[i];
                var shell=Place(path,g.Root,At[i].Up(0),Bearing(i));
                var pose=islands[i]=new Pose(shell,path,0,false);
                pose.Dress(path);
                // The far mesh keeps shoreline, canopy and opening profiles.
                // Its static root has no mail, moving vanes, lid or pearls.
                var item=Art.Prefab(path+"_Far").GetComponent<MeshFilter>();
                var rock=Art.Node("Shoal and cliff",shell).gameObject.AddComponent<MeshCollider>();
                rock.sharedMesh=item.sharedMesh;
                for(int n=i==Eye?5:1;n<=8;n++)
                    StepStone(shell,.60f-.21f*n,1.60f+.30f*(n-.5f),1.72f,.301f);
            }
            Radio();
            Aft();
            Chancel();
        }

        static void StepStone(Transform t,float y,float z,float width,float depth)
        {
            Solid(t,V(0,(y-3.0f)*.5f,z),width,y+3.0f,depth);
        }

        void Radio()
        {
            var t=Isle(Horn);
            var rig=islands[Horn];
            reed=rig.Joint("Echo");
            cowl=rig.Joint("Cowl");
            vane=rig.Joint("Vane");
            StepStone(t,.60f,.95f,3.04f,1.30f);
            for(int side=-1;side<=1;side+=2)
                Solid(t,V(1.171f*side,.89f,1.585f),.15f,.60f,.16f);
            Solid(t,V(0,1.29f,.405f),.946f,1.466f,.304f);
            hornLight=Lamp(reed,Vector3.forward*.21f,new Color(1,.653f,.357f),.81f,2.74f);
        }

        void Aft()
        {
            var t=Isle(Post);
            letters=islands[Post].Joint("Mail");
            scar=islands[Post].Joint("Missing");
            StepStone(t,.60f,-.075f,2.4f,3.35f);
            for(int side=-1;side<=1;side+=2)
                Solid(t,V(1.24f*side,.785f,-.04f),.151f,.404f,3.39f);
            Solid(t,V(0,.964f,-1.517f),2.43f,.768f,.50f);
            Solid(t,V(-.876f,1.94f,-.862f),.321f,2.753f,.321f);
            mailLight=Lamp(scar,V(.083f,.564f,.326f),new Color(.995f,.628f,.318f),1.66f,4.68f);
        }

        void Chancel()
        {
            var t=Isle(Eye);
            lid=islands[Eye].Joint("Lid");
            amber=islands[Eye].Joint("Pearl");
            lowLight=Lamp(amber.parent,V(0,.759f,-2.883f),new Color(.367f,.894f,1),.934f,3.91f);
            StepStone(t,-.24f,.75f,2,4.1f);
            StepStone(t,-.03f,-1.50f,2,.40f);
            StepStone(t,.18f,-2.73f,2.48f,2.06f);
            for(int side=-1;side<=1;side+=2)
                Solid(t,V(side*1.754f,.66f,0),1.248f,3.523f,1.957f);
            Solid(t,V(0,2.357f,0),2.32f,1.245f,1.323f);
            Solid(t,V(0,.413f,-3.08f),1.047f,.459f,.818f);
            TidalHarp(t);
        }

        // One tide-driven grating slides into a groove between two columns.
        // The checkerboard of openings lets the water and amber light through.
        void TidalHarp(Transform arch)
        {
            var tracks=new Carving();
            var grating=new Carving();
            var copper=Carving.Color(0x44857c,Carving.Brass);
            var sheen=Carving.Color(0xffcf76,Carving.Glow);
            for(int sign=-1;sign<=1;sign+=2)
            {
                float x=sign*1.06f;
                tracks.Beam(V(x,-.42f,.414f),V(x,2,.414f),.179f,.171f,Iron);
                for(int j=0;j<=10;j++)
                {
                    float y=-.24f+j*.128f;
                    float size=j%3==0?.108f:.062f;
                    tracks.Block(V(x-sign*.012f,y,.508f),size,.017f,.019f,j==0?sheen:BrassEdge);
                }
                for(int j=0;j<4;j++)tracks.Block(V(x,1.343f+.116f*j,.427f),.226f,.05f,.262f,copper);
            }
            tracks.Block(V(0,-.278f,.521f),2.121f,.075f,.091f,Iron);
            tracks.Block(V(0,-.278f,.294f),2.121f,.075f,.091f,Iron);
            tracks.Beam(V(-1.161f,1.764f,.414f),V(1.161f,1.764f,.414f),.221f,.096f,BrassEdge);
            Bake(tracks,arch,"Scales on the ebb");
            const float post=.219f;
            for(int k=-4;k<=4;k++)
            {
                float x=k*post;
                grating.Beam(V(x,-.3f,0),V(x,1.647f,0),.049f,.057f,copper);
                for(int row=0;row<3;row++)
                {
                    float y=.065f+.616f*row;
                    grating.Tube(V(x,y,-.056f),V(x,y,.057f),.051f,BrassEdge);
                    if(k==4)continue;
                    var peak=V(x+post*.5f,y+.153f,.027f);
                    grating.Tube(V(x,y,.027f),peak,.014f,BrassEdge,5);
                    grating.Tube(peak,V(x+post,y,.027f),.014f,BrassEdge,5);
                }
                if(Abs(k)<4)grating.Tube(V(x,1.521f,-.042f),V(x,1.521f,.048f),.023f,sheen);
            }
            for(int j=0;j<=3;j++)
                grating.Beam(V(-1.048f,-.229f+.628f*j,0),V(1.048f,-.229f+.628f*j,0),.073f,.082f,Iron);
            grating.Ring(V(0,.745f,.051f),.326f,.035f,BrassEdge,true);
            grating.Ring(V(0,.745f,.051f),.291f,.022f,copper,true);
            screen=Bake(grating,arch,"Seven warning reeds");
            Solid(screen,V(0,.68f,0),2.164f,1.943f,.143f);
            SetTideDoor(0);
        }

        void SetTideDoor(float fraction)
        {
            if(screenHeight==fraction)return;
            screenHeight=fraction;
            screen.localPosition=V(0,-2.012f*SmoothStep(0,1,fraction),.414f);
        }

        void ReadLetter()
        {
            if(Reply.letter!=hasLetters)
            {
                hasLetters=Reply.letter;
                letters.gameObject.SetActive(!hasLetters);
            }
            if(amber.gameObject.activeSelf==Reply.lamp)amber.gameObject.SetActive(!Reply.lamp);
            lid.localRotation=Quaternion.Euler(-58*Reply.Lid(Now),0,0);
        }
    }
}
