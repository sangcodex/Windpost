using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Transform wheel,pinion,sluice,sheet,signal;
        BoxCollider bars;
        const float Opening=2.41f;

        Transform Gear(Vector3 p,float radius,int teeth)
        {
            var c=new Carving();
            c.Ring(Vector3.zero,radius*.86f,radius*.078f,BrassEdge,true,teeth);
            c.Ring(Vector3.zero,radius*.74f,radius*.042f,Iron,true,teeth);
            for(int i=0;i<teeth;i++)
            {
                Vector3 r=V(Cos(2*PI*i/teeth),Sin(2*PI*i/teeth),0);
                c.Beam(r*(.89f*radius),r*(1.02f*radius),radius*.151f,radius*2.1f/teeth,BrassEdge,.009f,V(r.y,-r.x,0));
                if(i%2==0)c.Tube(r*(.14f*radius),r*(.84f*radius),radius*.035f,BrassEdge,6);
            }
            c.Tube(V(0,0,-.186f),V(0,0,.184f),radius*.159f,Iron,12);
            c.Tube(V(0,0,.16f),V(0,0,.22f),radius*.112f,BrassEdge,8);
            c.Tube(V(0,radius*.73f,0),V(0,radius*.73f,.34f),radius*.058f,Oak,7);
            var gear=Bake(c,inside,"Tide gear");
            gear.localPosition=p;
            return gear;
        }

        static void Links(Carving c,Vector3 p,float height)
        {
            int count=RoundToInt(height/.193f);
            for(int i=0;i<count;i++)
            {
                Vector3 q=p+V(0,i*.193f,0);
                Vector3 d=i%2==0?V(.073f,0,0):V(0,0,.073f);
                c.Tube(q-d,q+V(0,.141f,0),.027f,Iron,6);
                c.Tube(q+d,q+V(0,.141f,0),.027f,Iron,6);
                c.Tube(q-d,q-V(0,.141f,0),.027f,Iron,6);
                c.Tube(q+d,q-V(0,.141f,0),.027f,Iron,6);
            }
        }

        void Cistern()
        {
            var c=new Carving();
            Slab(c,0,-4,-6,22.5f,6,Slate);
            Slab(c,0,-4,3,3.4f,12,Slate);
            Slab(c,0,-4.72f,3,22.5f,12,Mortar);
            c.Ashlar(V(0,-4.7f,-9),22.5f,4.7f,.52f);
            Solid(inside,V(0,-2,-9),22.5f,4,.52f);
            for(int sign=-1;sign<=1;sign+=2)
            {
                Slab(c,sign*7.55f,-4,3,7.4f,12,Slate);
                c.Ashlar(V(sign*11.14f,-4.7f,0),18,4.7f,.52f,true);
                Solid(inside,V(sign*11.14f,-2,0),.52f,4,18);
                if(sign<0)Stores(c);
                else Passage(c,7.615f,-2.87f,2.83f,11.14f);

                c.Ashlar(V(2.337f*sign,-4,-2.87f),1.087f,3.71f,.72f);
                Solid(inside,V(2.337f*sign,-2.15f,-2.87f),1.087f,3.71f,.706f);
                float side=sign<0?-5.39f:3.74f;
                c.Ashlar(V(side,-4.64f,3),12,4.372f,.53f,true);
                Solid(inside,V(side,-2.45f,3),.55f,4.38f,12);
                // This inner wall keeps the cellar stairs dry at high water.
                c.Ashlar(V(sign*2.837f,-4.7f,3.128f),11.958f,4.423f,.255f,true);
                Solid(inside,V(sign*2.837f,-2.49f,3.124f),.26f,4.42f,11.954f);
                for(int j=0;j<13;j++)
                    c.Block(V(sign*1.964f,-3.87f+j*.176f,-3.267f),j%4==0?.321f:.163f,.042f,.083f,Gilt);
                Links(c,V(sign*2.41f,-3.92f,-3.518f),3.64f);
                Links(c,V(sign*1.38f,-3.92f,-7.51f),3.51f);
                Rail(c,V(sign*1.58f,-4,-2.637f),V(sign*1.58f,-4,8.904f));
                for(int j=0;j<3;j++)
                {
                    float z=.295f+j*3.434f;
                    c.Block(V(sign*2.363f,-2.501f,z),.906f,4.356f,.76f,Mortar);
                    if(sign==1)c.Arch(V(0,-2.514f,z),1.88f,.292f,.61f);
                    c.Block(V(sign*2.363f,-2.11f,z),1.153f,.25f,.96f,Limestone);
                    c.Ring(V(sign*2.363f,-2.86f,z-.397f),.252f,.028f,Gilt,true,12);
                    Solid(inside,V(sign*2.363f,-2.501f,z),.906f,4.356f,.75f);
                }
                for(int j=0;j<6;j++)Cask(c,V(sign*(5.59f+j*.87f),-4,-8.11f));
                Solid(inside,V(7.75f*sign,-3.45f,-8.08f),5.27f,1.12f,.87f);
            }
            for(int i=0;i<27;i++)
            {
                var p=V(0,-3.979f,-2.761f+i*.435f);
                c.Block(p,3.34f,.056f,.418f,i%4==0?Mortar:Carving.Color(0x80828a,Carving.Stone));
                c.Block(p+V(0,.029f,0),.065f,.005f,.362f,Ivory);
            }
            SluiceWorks(c);
            Cell(c);
            Ledger(c);
            OldWard();
            Water(c);
            Bake(c,inside,"Waterworks • vanished arcade");
            Lamp(inside,V(0,-1.79f,-5.86f),Warm,4.25f,6.2f);
            Lamp(inside,V(-5.28f,-1.7f,-5.69f),Cool,3.12f,5);
            Lamp(inside,V(0,-1.86f,.46f),new Color(.12f,.82f,1),5.07f,7);
            Lamp(inside,V(0,-1.76f,6.42f),Warm,4.08f,5.19f);
        }

        Transform slip;
        Light glow;
        void Ledger(Carving c)
        {
            Fit("OldBerth/NotchedJamb",inside,V(0,-3.947f,6.997f),180);
            for(int side=-1;side<=1;side+=2)
            {
                Solid(inside,V(side*1.041f,-2.751f,6.997f),.379f,2.431f,.448f);
                c.Block(V(-.873f+side*.394f,-3.571f,6.063f),.115f,.805f,.613f,Pine);
                c.Block(V(-.873f+side*.394f,-3.251f,6.063f),.14f,.066f,.631f,BrassEdge);
            }
            Solid(inside,V(0,-1.526f,6.996f),2.49f,.277f,.448f);
            c.Block(V(-.873f,-3.158f,6.063f),1.037f,.093f,.746f,Oak);
            c.Block(V(-.873f,-3.094f,6.063f),.943f,.035f,.674f,Red);
            Solid(inside,V(-.873f,-3.499f,6.063f),1.042f,.98f,.764f);
            var ledger=Fit("OldBerth/SeventhRegister",inside,V(-.873f,-3.073f,6.06f),180);
            slip=Art.Find(ledger,"Slip");
            var second=Fit("Belfry/SeventhLight",inside,V(1.235f,-3.075f,6.237f),180);
            c.Block(V(1.235f,-3.527f,6.237f),.394f,.933f,.465f,Oak);
            c.Block(V(1.235f,-3.106f,6.237f),.624f,.073f,.568f,BrassEdge);
            signal=Art.Find(second,"Flame");
            glow=Lamp(inside,second.localPosition+Vector3.up*.306f,Warm,0,3.53f);
            Solid(inside,V(1.235f,-3.234f,6.237f),.61f,1.52f,.533f);
        }

        void Waterworks(float t,float dt)
        {
            var k=g.State.keep;
            float since=t-k.under.book;
            float e=k.under.book>0?SmoothStep(0,1,Clamp01(since/.374f))*SmoothStep(0,1,Clamp01((4-since)/.75f)):0;
            slip.localPosition=V(-.213f,.088f+.195f*e,.0218f);
            slip.localRotation=Quaternion.Euler(-37*e,-12*e,3*e);
            bool lit=g.State.stage>=10 && Waterline< -2.928f;
            Show(signal,lit);
            glow.intensity=lit?1.464f+.226f*Sin(t*7):0;
            ShowLift(t,k);
            Machinery(t,k);
            CurrentBelow(t,k);
            LifeBelow(t,k,dt);
        }
    }
}
