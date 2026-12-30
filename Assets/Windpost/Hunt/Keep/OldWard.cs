using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        const float Street=Underflow.Street,Landing=-2.158f;
        const float ShopZ=17.765f,Spur=12.62f;
        readonly Transform[] homes=new Transform[3],tablets=new Transform[3];
        readonly Light[] porches=new Light[3];
        Transform paper,meal,anchor,headlamp;
        float lastChime=-1;

        void OldWard()
        {
            var c=new Carving();
            // Under the covered pier. The floor and the extra iron gallery have
            // different elevations. Only the low street can take on seawater.
            Slab(c,0,Street,14.795f,22.5f,11.59f,Mortar);
            // The street rises behind the hall. Recess its vault over the
            // gateway so neither the lintel nor the slab cuts across the door.
            Slab(c,0,1.348f,15.154f,22.5f,10.996f,Tar);
            for(int side=-1;side<=1;side+=2)
                Slab(c,side*6.439f,1.348f,9.329f,9.622f,.654f,Tar);
            Slab(c,0,0,9.352f,3.3f,.704f,Slate);
            void Wall(float x,float z,float w,bool side=false)
            {
                c.Ashlar(V(x,-4.632f,z),w,5.73f,.468f,side);
                Solid(inside,V(x,-1.77f,z),side?.463f:w,5.74f,side?w:.463f);
            }
            Wall(0,20.58f,22.382f);
            Wall(-11.143f,14.766f,11.632f,true);
            Wall(11.143f,14.766f,11.632f,true);
            Wall(-6.347f,9.022f,9.773f);
            Wall(4.94f,9.022f,6.965f);
            Wall(10.971f,9.022f,.74f);
            c.Arch(V(0,-1.95f,9.011f),1.469f,.288f,.65f);
            c.Ashlar(V(0,-.263f,9.714f),3.271f,1.403f,.479f);
            Solid(inside,V(0,.426f,9.714f),3.278f,1.402f,.48f);
            c.Block(V(9.534f,.403f,9.002f),2.22f,1.347f,.504f,Slate);
            Solid(inside,V(9.534f,.403f,9.002f),2.22f,1.347f,.499f);

            // A row of broken street drains marks the high-tide step.
            Steps(c,V(0,-4,9),V(0,Street,10.54f),3.279f,4);
            HistoricPavement(c);
            for(int j=0;j<8;j++)
            {
                float z=10.81f+j*.633f;
                c.Block(V(0,Street+.003f,z),1.516f,.018f,.607f,Slate);
                c.Block(V(0,Street+.017f,z),.062f,.015f,.544f,Ivory);
            }
            for(int s=-1;s<=1;s+=2)
            {
                var ruin=Fit("OldBerth/QuayRuin",inside,V(s*3.165f,Street,10.367f),s<0?0:180);
                Solid(ruin,V(0,.289f,0),2.776f,.59f,.62f);
                for(int j=-1;j<=1;j+=2)Solid(ruin,V(j*1.173f,.574f,0),.277f,1.149f,.493f);
                for(int j=0;j<2;j++)
                {
                    float x=s*7.966f,z=10.957f+j*4.406f;
                    c.Block(V(x,-1.75f,z),.513f,5.52f,.511f,Slate);
                    c.Block(V(x,-4.126f,z),.794f,.673f,.731f,Limestone);
                    for(int r=0;r<8;r++)
                        c.Block(V(x,-3.525f+r*.607f,z),.549f,.038f,.544f,Iron);
                    c.Beam(V(x,-1.032f,z),V(x-s*1.873f,.881f,z),.247f,.201f,Oak);
                    Solid(inside,V(x,-1.703f,z),.606f,5.51f,.556f);
                }
            }
            for(int i=0;i<5;i++)
            {
                float z=10.957f+i*2.203f;
                c.Beam(V(-10.96f,.772f,z),V(10.96f,.772f,z),.393f,.46f,Oak);
                if(i==4)break;
                c.Beam(V(-7.669f,.616f,z),V(-5.523f,.736f,z+2.203f),.15f,.145f,Pine);
            }
            for(int j=-3;j<=3;j++)
            {
                var p=V(1.723f*j,-.844f-.11f*Cos(j),13.16f);
                c.Tube(p,p.Flat().Up(.636f),.026f,Iron,6);
                c.Ring(p,.193f,.033f,BrassEdge);
                c.Tube(p-V(0,.177f,0),p+V(0,.052f,0),.126f,j==3?Gilt:Ember,7);
                c.Tube(p+V(0,.049f,0),p+V(0,.094f,0),.198f,Tar,8);
            }
            Lamp(inside,V(0,-1.724f,12.54f),Warm,7.528f,8.313f);
            Lamp(inside,V(-7.376f,-1.876f,14.144f),Cool,5.84f,7.569f);
            Lamp(inside,V(7.061f,-1.495f,11.221f),Cool,5.137f,7.058f);
            var tally=Fit("OldBerth/BerthTally",inside,V(-2.479f,Street,11.349f),59);
            Solid(tally,V(0,.763f,0),1.536f,1.528f,.449f);
            var hook=Fit("OldBerth/WreckAnchor",inside,V(-9.739f,Street,13.664f),97);
            anchor=Art.Find(hook,"Ring");
            Solid(hook,V(0,.881f,0),1.588f,1.757f,.454f);
            var cradle=Fit("OldBerth/RationCradle",inside,V(-8.65f,Street,17.669f),90);
            meal=Art.Find(cradle,"Basket");
            Solid(cradle,V(0,1.06f,0),1.672f,2.128f,.863f);
            Lamp(inside,V(-8.368f,-2.11f,18.417f),Warm,4.338f,4.982f);
            Storefront(0,"SaltCellar",-5.516f);
            Storefront(1,"PaperWorkshop",0);
            Storefront(2,"SailLoft",5.516f);
            HighRoute(c);
            Bake(c,inside,"Seventh pier • bowed timbers and south steps");
        }

        void Storefront(int index,string model,float x)
        {
            var room=homes[index]=Fit("OldBerth/"+model,inside,V(x,Street,ShopZ),180);
            for(int s=-1;s<=1;s+=2)
            {
                Solid(room,V(1.42f*s,1.192f,1.185f),1.163f,2.384f,.34f);
                Solid(room,V(1.847f*s,1.219f,-.005f),.296f,2.441f,2.648f);
            }
            Solid(room,V(0,2.48f,1.18f),1.75f,.24f,.38f);
            Solid(room,V(0,1.27f,-1.34f),3.698f,2.542f,.27f);
            Solid(room,V(0,.445f,-.975f),2.82f,.73f,.63f);
            Solid(room,V(0,.04f,0),3.943f,.08f,2.977f);
            if(index==0)Solid(room,V(-1.207f,.5f,-.267f),.731f,1,.724f);
            else if(index==1)paper=Art.Find(room,"Mobile");
            tablets[index]=Art.Find(room,"Plaque");
            Folded(index,room.localPosition);
            var mark=Art.Find(room,"Bench").position;
            stations.Add(new Spot(Station.Shop,mark.Flat().Up(Origin.y+Street+.08f),"house."+index,1.661f,index));
            porches[index]=Lamp(inside,V(x,-2.616f,17.159f),index==1?Cool:Warm,3.72f,5.788f);
        }

        void Steps(Carving c,Vector3 first,Vector3 last,float width,int count)
        {
            var run=last-first;
            var slope=Art.Node("Stone treads",inside);
            slope.localPosition=(first+last)*.5f;
            slope.localRotation=Quaternion.LookRotation(run.normalized);
            Solid(slope,V(0,-.097f,0),width,.194f,run.magnitude);
            bool side=Abs(run.x)>Abs(run.z);
            for(int j=0;j<count;j++)
            {
                var p=Vector3.Lerp(first,last,(j+.5f)/count);
                var d=run.Flat().magnitude/count;
                c.Block(p-V(0,.137f,0),side?d+.01f:width,.274f,side?width:d+.01f,j%2==0?Slate:Mortar);
                c.Block(p+V(0,.004f,0),side?.044f:width,.015f,side?width:.044f,j%4==0?Gilt:BrassEdge);
            }
        }

        bool AtCounter(Vector3 feet,int house)
        {
            Vector3 p=homes[house].InverseTransformPoint(feet);
            return Abs(p.x)<1.691f && p.z>-.674f && p.z<1.04f;
        }

        void Visit(int seat,int house)
        {
            var s=g.State;
            var h=s.players[seat];
            h.Act(Chore.Letter);h.yaw=0;
            if(s.stage<10){g.Notify(seat,"lock.firstBook");return;}
            ref var u=ref s.keep.under;
            if((u.finds&(1<<house))==0)
            {
                u.finds|=1<<house;
                g.Notify(seat,"lock.mark."+house);g.Sound("paper");
            }
            else g.Notify(seat,"lock.return."+house);
        }

        void LifeBelow(float t,KeepState k,float dt)
        {
            var u=k.under;
            var me=g.State.players[g.Local];
            var wet=InverseLerp(Street,-2.41f,Waterline);
            paper.localRotation=Quaternion.Euler((3.1f+wet*.79f)*Sin(1.76f*t),0,0);
            meal.localRotation=Quaternion.Euler(4.612f*Sin(t*1.62f),0,0);
            bool hanging=u.unlatched>0;
            Show(headlamp,hanging);
            for(int j=0;j<3;j++)
            {
                bool read=(u.finds&(1<<j))!=0;
                Reveal(j,read,dt);
                porches[j].intensity=(read?6.499f:3.831f)+.21f*Sin(4.539f*t+j);
                if(read || g.State.stage<10 || me.pos.y>417 || me.pos.z<9)continue;
                float wave=SmoothStep(0,1,Repeat(t*.5f+j*.18f,1));
                var p=tablets[j].position-Vector3.forward*.079f;
                g.Combat.Glint.Glow(p,.069f+.091f*wave,Warm,.649f*Sin(PI*wave));
            }
            if((me.pos-anchor.position).sqrMagnitude<18 && t>lastChime+5.81f)
            {
                LocalSound("forge",anchor.position,.42f,.174f);
                lastChime=t;
            }
        }
    }
}
