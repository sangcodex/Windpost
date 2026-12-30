using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    sealed partial class WharfArt
    {
        Transform model;
        bool outline;
        internal bool IsPreview=>outline;
        internal Transform Model=>model;

        static Color Lacquer(int dye)
        {
            var stain=DyeTint(dye).linear;
            stain.a=dye==0?0:.86f;
            return stain;
        }

        void Finish(Wharf w)
        {
            var block=new MaterialPropertyBlock();
            block.SetVector("_Lacquer",Lacquer(w.dye));
            foreach(var r in root.GetComponentsInChildren<MeshRenderer>(true))r.SetPropertyBlock(block);
        }

        void Box(Vector3 centre,Vector3 size,Transform pivot=null)
        {
            if(outline)return;
            var shape=(pivot?pivot:root).gameObject.AddComponent<BoxCollider>();
            shape.center=centre;
            shape.size=size;
        }

        void Tilt(Vector3 centre,Vector3 size,float pitch,float yaw=0,float roll=0)
        {
            if(outline)return;
            var pivot=Art.Node("Bearing",root);
            pivot.localPosition=centre;
            pivot.localRotation=Quaternion.Euler(pitch,yaw,roll);
            Box(default,size,pivot);
        }

        void Footings(Carving trim,Color32 paint,Field field)
        {
            if(!source.Stilted || outline)return;
            bool stone=source.Tower || source.type==StoneFloor || source.type==Beacon;
            Color32 rock=Carving.Color(0x696861,Carving.Stone);
            if(source.tier>0)
            {
                // A pair of shallow end trusses spans the clear space over doors and stair landings.
                for(int end=-1;end<=1;end+=2)
                {
                    float z=end*1.782f;
                    trim.Beam(V(-2,-.225f,z),V(2,-.225f,z),.177f,.15f,oak);
                    trim.Beam(V(-1.92f,-.491f,z),V(1.92f,-.491f,z),.11f,.11f,oak);
                    trim.Beam(V(1.782f*end,-.226f,-2),V(1.782f*end,-.226f,2),.16f,.15f,oak);
                    for(int r=0;r<8;r++)
                    {
                        float x=-1.912f+.478f*r;
                        trim.Beam(V(x,r%2==0?-.48f:-.256f,z),V(x+.478f,r%2==1?-.48f:-.256f,z),.1f,.088f,
                            r==0 || r==7?bronze:oak);
                    }
                }
                return;
            }
            for(int side=-1;side<=1;side+=2)
            for(int end=-1;end<=1;end+=2)
            {
                if(source.type==Drawbridge && end>0)continue;
                float x=side*(source.type==Drawbridge?1.83f:1.75f), z=end*1.74f;
                float bed=field.Ground(source.at+source.Axis*x+source.Forward*z)-height;
                float bottom=bed-.22f;
                float width=stone?.39f:.231f;
                var a=V(x,bottom,z);
                var b=V(x,-.034f,z);
                trim.Beam(a,b,width,width,stone?rock:oak,.027f);
                if(bottom<-.44f)
                {
                    trim.Beam(V(x,-.32f,z),V(x,-.198f,z),width+.054f,width+.054f,paint);
                    trim.Beam(a,a+Vector3.up*.365f,width+.111f,width+.111f,rock,.021f);
                }
                Box((a+b)*.5f,V(width,b.y-a.y,width));
            }
            if(source.type==Drawbridge)return;
            for(int side=-1;side<=1;side+=2)
                trim.Beam(V(side*1.75f,-.202f,-1.97f),V(side*1.75f,-.202f,1.97f),.194f,.159f,stone?rock:oak);
        }

        void FitModule(Carving trim,Color32 paint,Field field,bool guide)
        {
            outline=guide;
            model=Art.Model(source.Part.key,root);
            Footings(trim,paint,field);
            var type=source.type;
            if(type==LampChair)BootRest(trim,0,.269f,.337f);
            if(type==TidePump)Plumbing(trim,field);
            if(source.Platform)Box(V(0,-.08f,0),V(4,.16f,4));
            else if(source.Door)
            {
                Opening(0,.2f);
                blade=Art.Find(model,"Door");
                Box(V(.825f,1.13f,.038f),V(1.632f,2.25f,.07f),blade);
            }
            else if(source.Panel)
            {
                if(type==OakWindow || type==StoneWindow)
                {
                    Opening(0,.2f);
                    Box(V(0,.425f,0),V(1.65f,.85f,.2f));
                    Box(V(0,1.55f,0),V(1.65f,1.41f,.042f));
                }
                else Box(V(0,1.5f,0),V(4,3,.2f));
            }
            else if(type==OakPillar)Box(V(0,1.5f,0),V(.25f,3,.25f));
            else if(type==OakRail)Box(V(0,.5f,0),V(4,1,.16f));
            else if(type==OakStair)
            {
                // A single slope avoids 16 independent lips catching the capsule.
                Tilt(V(0,1.46f,.03f),V(1.66f,.1f,5),-36.8699f);
                for(int j=-1;j<=1;j+=2)Tilt(V(j*.882f,1.96f,0),V(.127f,.83f,5),-36.8699f);
            }
            else if(type==Gable)
            {
                for(int j=-1;j<=1;j+=2)
                {
                    Tilt(V(j, .842f,0),V(2.54f,.121f,4),0,0,-j*38);
                    Box(V(0,.46f,j*1.917f),V(2.3f,.92f,.152f));
                }
                Box(V(0,.055f,0),V(4,.11f,4));
            }
            else if(source.Tower)TowerWalls(type);
            else if(type<LampChair)FitHarbour(field);
            else FitHearth(type);
            if(source.Hinged)Animate(source.aperture,source.reverse);
        }

        void Opening(float z,float depth)
        {
            for(int j=-1;j<=1;j+=2)Box(V(j*1.4125f,1.5f,z),V(1.175f,3,depth));
            Box(V(0,2.63f,z),V(1.65f,.74f,depth));
        }

        void TowerWalls(Works type)
        {
            Box(V(0,-.08f,0),V(4,.16f,4));
            Box(V(0,2.98f,0),V(4,.04f,4));
            bool rampart=type==Battlement;
            for(int j=-1;j<=1;j+=2)
            {
                Box(V(j*1.47f,3.44f,-1.87f),V(1,.88f,.24f));
                if(rampart)Box(V(0,1.5f,j*1.87f),V(4,3,.25f));
                else Box(V(j*1.87f,3.44f,0),V(.25f,.88f,3.5f));
            }
            Box(V(0,3.44f,1.87f),V(4,.88f,.24f));
            if(rampart){Box(V(0,3.44f,-1.87f),V(2,.88f,.24f));return;}
            if(type==SquareTower)
            {
                Opening(1.87f,.25f);
                Box(V(0,1.5f,-1.87f),V(4,3,.25f));
                for(int j=-1;j<=1;j+=2)Box(V(j*1.87f,1.5f,0),V(.25f,3,3.5f));
                return;
            }
            for(int j=0;j<16;j++)
            {
                float angle=29.1f+(j+.5f)*301.8f/16;
                var offset=Quaternion.Euler(0,angle,0)*Vector3.forward*1.83f;
                Tilt(offset+Vector3.up*1.5f,V(.64f,3,.28f),0,angle);
            }
            for(int j=-1;j<=1;j+=2)Box(V(j*.945f,1.13f,1.62f),V(.24f,2.26f,.32f));
            Box(V(0,2.63f,1.79f),V(1.88f,.74f,.36f));
        }
    }
}
