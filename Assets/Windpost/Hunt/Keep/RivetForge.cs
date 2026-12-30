using UnityEngine;
using static Windpost.KeepKit;
using static Windpost.HuntMoves;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Transform firebox,bellows,hammer,sole,tongs,billet;
        Light strike,stove;
        Pose smith;
        HuntArm grip,steady;
        static readonly Vector3 Centre=V(8,1.108f,4.14f);
        internal static Vector3 SmithFace=>Origin+V(8.23f,1.233f,3.408f);
        internal static float WorkAngle(Vector3 p)=>Atan2(Centre.x-p.x,Centre.z-p.z)*Rad2Deg+33;
        const float Beat=1.768f,Blow=.877f;
        float lastStroke=-1;
        internal float RivetGap=>(sole.position-Origin-Centre).magnitude;
        internal float PalmGap=>(hammer.position-grip.Center).magnitude;
        internal float RivetHeight=>sole.position.y-Origin.y;
        internal int ForgeCount {get;private set;}
        internal float Flash=>strike.intensity;
        internal float ImpactGap {get;private set;}

        void Forge()
        {
            var kiln=Fit("Worksites/Forge",inside,V(10.462f,.006f,3.311f),-90);
            firebox=Art.Find(kiln,"Fire");bellows=Art.Find(kiln,"Bellows");
            Solid(kiln,V(0,1.295f,0),2.14f,2.59f,1.071f);
            air.Coals(firebox.position-Origin+V(-.158f,0,0),.212f,.611f);
            stove=Lamp(inside,V(9.747f,1.238f,3.59f),new Color(1,.38f,.153f),2.78f,4.287f);
            var c=new Carving();
            var steel=Carving.Color(0x687078,9);
            c.Tube(V(8,0,4.14f),V(8,.618f,4.14f),.416f,Oak,16);
            for(int j=0;j<16;j++)
            {
                float a=j*PI/8;
                var da=V(.408f*Cos(a),0,.408f*Sin(a));
                c.Tube(V(8,.016f,4.14f)+da,V(8,.592f,4.14f)+da,.015f,Tar,4);
                if(j%2==0)
                    c.Tube(V(8,.465f,4.14f)+da,V(8,.465f,4.14f)+da*1.088f,.032f,BrassEdge,7);
            }
            foreach(float y in new[]{.102f,.465f,.573f})c.Ring(V(8,y,4.14f),.414f,.03f,Iron,false,16);
            c.Block(V(8,.66f,4.14f),.641f,.084f,.407f,Iron);
            c.Block(V(8,.731f,4.14f),.494f,.06f,.354f,steel);
            c.Block(V(8,.823f,4.14f),.363f,.149f,.299f,Iron);
            c.Block(V(8,.949f,4.14f),.906f,.114f,.404f,Iron);
            c.Block(V(8,1.023f,4.14f),.908f,.044f,.401f,steel);
            for(int i=0;i<5;i++)
            {
                var from=V(7.579f-i*.052f,.959f,4.14f);
                c.Tube(from,from-V(.054f,0,0),.125f-i*.02f,steel,12);
            }
            Solid(inside,V(7.957f,.538f,4.14f),1.153f,1.076f,.862f);
            var hot=new Carving();
            hot.Block(default,.446f,.063f,.095f,Ember);
            hot.Block(V(.144f,0,0),.166f,.065f,.099f,Carving.Color(0xcd4931,9));
            hot.Block(V(.243f,0,0),.061f,.043f,.066f,Iron);
            billet=Bake(hot,inside,"Cherry iron");
            billet.localPosition=Centre-V(0,.0315f,0);
            Bake(c,inside,"Swage and horn");
            smith=new Pose(Art.Model("Wayfarers/Smith",inside),"Smith",.72f,false);
            smith.root.localPosition=V(8.23f,.006f,3.408f);
            grip=new HuntArm(smith,true);
            steady=new HuntArm(smith,false);
            hammer=Art.Model("Chambers/RivetHammer",inside);
            sole=Art.Find(hammer,"Strike");
            Solid(inside,smith.root.localPosition+V(0,.66f,0),.534f,1.32f,.47f);
            var pincers=new Carving();
            for(int sign=-1;sign<=1;sign+=2)
            {
                pincers.Tube(V(0,sign*.031f,-.099f),V(0,0,.185f),.015f,Iron,7);
                pincers.Tube(V(0,0,.173f),V(0,-sign*.043f,.333f),.014f,steel,7);
                pincers.Block(V(0,-sign*.038f,.374f),.051f,.024f,.103f,Iron);
            }
            pincers.Tube(V(-.034f,0,.186f),V(.034f,0,.186f),.031f,BrassEdge,8);
            tongs=Bake(pincers,inside,"Forging tongs");
            strike=Lamp(inside,Centre+V(0,.132f,0),new Color(1,.391f,.119f),0,2.237f);
            Lamp(inside,V(8.832f,2.26f,4.39f),Warm,5.18f,7);
            Grindstone();
            Armoury();
        }

        void Blacksmith(float t,float dt)
        {
            float stamp=g.State.keep.forged;
            float elapsed=t-stamp;
            bool work=stamp>0 && elapsed<2*Beat;
            int n=FloorToInt(elapsed/Beat);
            float u=Repeat(elapsed,Beat);
            float down=Blow-(work?.374f:0);
            bool rest=!work && n%4==3;
            float rise=rest?0:SmoothStep(0,1,InverseLerp(.062f,down-.209f,u))*
                SmoothStep(0,1,InverseLerp(down,down-.216f,u));
            float after=rest?0:SmoothStep(0,1,InverseLerp(down+.069f,down+.246f,u))*
                SmoothStep(0,1,InverseLerp(Beat,down+.284f,u));
            float breath=Sin(t*2.699f);
            smith.Person(t,dt,0);
            smith.Turn("Spine",13-18*rise+3*after,-5*rise,3*rise);
            smith.Turn("Head",17-14*rise+breath*1.38f,rest?Sin(PI*u/Beat)*24:-5+2*breath);
            smith.Turn("CoatR",-12*rise);smith.Turn("KneeL",5+9*rise);
            float angle=-68*rise-14*after;
            var swing=Quaternion.Euler(angle,0,0);
            Vector3 hit=Centre-smith.root.localPosition-sole.localPosition;
            Vector3 palm=hit+V(-.053f*rise,.151f*rise+.044f*after,-.148f*rise);
            hammer.SetPositionAndRotation(grip.Reach(palm,swing*Vector3.forward),swing);
            var tip=billet.position+Vector3.right*.23f;
            var point=steady.Reach(V(.196f,1.039f-breath*.012f,.356f),V(-.49f,0,.873f));
            tongs.SetPositionAndRotation(point,Quaternion.LookRotation(tip-point));
            Vector3 scale=tongs.localScale;
            scale.z=(tip-point).magnitude/.38f;
            tongs.localScale=scale;

            float flash=rest?0:Clamp01(1-(u-down)*7.9f);
            if(u<down)flash=0;
            float strokeAt=stamp+n*Beat+down;
            if(!rest && u>=down && u<down+.118f && lastStroke!=strokeAt && RivetGap<.016f)
            {
                lastStroke=strokeAt;
                ImpactGap=RivetGap;
                ForgeCount++;
                float energy=work?1:.69f;
                g.Combat.Glint.Burst(sole.position,Tints[4],RoundToInt(energy*g.Feedback*16),1.07f*energy);
                LocalSound("forge",sole.position,.917f+.053f*Cos(n*3.81f),work?.8f:.34f,work?10:6.73f);
            }
            strike.intensity=flash*(work?3.54f:1.31f)*g.Feedback;
            firebox.localScale=V(1,.95f+.137f*Cos(9*t),1);
            bellows.localScale=V(1,.813f+.166f*Cos(u*PI*2/Beat),1);
            stove.intensity=2.751f+.31f*Cos(9*t)+.398f*rise;
            Hone(t,dt);
        }
    }
}
