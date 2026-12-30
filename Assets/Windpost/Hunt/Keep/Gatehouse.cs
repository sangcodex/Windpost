using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        const float Sill=8.982f,LeafAngle=78;
        const int GateLens=10;
        static readonly Color32 Air=new Color32(0,0,0,0);
        static readonly Bounds Portal=new Bounds(Origin+V(0,1.58f,Sill),V(3.31f,3.224f,.18f));
        static readonly Bounds Inward=new Bounds(V(0,2.78f,Sill-6),V(3.31f,3.224f,.18f));
        internal float OpenAngle=>doorR.localEulerAngles.y;
        internal bool LookingIn=>sight && sight.enabled && inbound;
        float turnedTo=-1;
        bool inbound;

        // A cast bronze fan in the crown above the two swing leaves.
        void Grille(Carving c)
        {
            var p=V(0,3.136f,9.064f);
            for(int i=0;i<7;i++)
            {
                float a=PI*(i+.5f)/7;
                var dir=V(Cos(a),Sin(a),0);
                c.Beam(p+dir*.298f,p+dir*1.275f,.066f,.104f,BrassEdge);
                c.Tube(p+dir*1.258f,p+dir*1.258f+Vector3.forward*.045f,.092f,Glass);
            }
            for(int i=0;i<10;i++)
            {
                float a=PI*i/10,b=PI*(i+1)/10;
                c.Triangle(p,p+V(Cos(a),Sin(a),0)*.441f,p+V(Cos(b),Sin(b),0)*.441f,Gilt);
            }
            c.Block(p,3.04f,.084f,.071f,BrassEdge);
        }

        static void Doorway(Carving c)
        {
            c.Quad(V(-1.71f,-.034f,Sill),V(1.71f,-.034f,Sill),V(1.71f,3.183f,Sill),V(-1.71f,3.183f,Sill),Air);
        }

        void Gatehouse(Carving c,Carving lenses)
        {
            Doorway(lenses);
            panes.Add(Portal);
            var gate=new Carving();
            Doorway(gate);
            var aperture=gate.Mesh("Two sides of the harbour gate");
            aperture.UploadMeshData(true);
            // Material is assigned with the window panes after the elevations.
            doorWindow=aperture;
            c.Block(V(0,.027f,8.514f),2.382f,.014f,1.066f,Red);
            c.Block(V(0,3.187f,8.073f),3.118f,.146f,1.835f,Oak);
            c.Arch(V(0,2.179f,7.396f),1.39f,.234f,.314f);
            for(int s=-1;s<=1;s+=2)
            {
                var jamb=V(s*1.517f,0,7.396f);
                for(int j=0;j<6;j++)
                    c.Block(jamb+V(0,.181f+.363f*j,0),.314f,.356f,.327f,j%2==0?Limestone:Slate);
                Solid(inside,jamb+V(0,1.107f,0),.318f,2.215f,.327f);
                c.Block(jamb+V(0,2.182f,0),.422f,.166f,.428f,Limestone);
                c.Block(V(s*1.447f,1.102f,8.048f),.161f,2.198f,1.313f,Oak);
                Solid(inside,V(s*1.487f,1.442f,8.048f),.248f,2.884f,1.375f);
                c.Block(V(s*1.121f,.037f,8.584f),.043f,.01f,.806f,Gilt);
                var light=jamb+V(-s*.061f,1.566f,-.276f);
                c.Block(light+V(0,-.14f,0),.202f,.072f,.219f,Iron);
                c.Tube(light-Vector3.up*.132f,light+Vector3.up*.147f,.078f,Ember,6);
                c.Block(light+V(0,.146f,0),.182f,.049f,.206f,BrassEdge);
            }
        }

        Mesh doorWindow;
        void SetDoorWindow()
        {
            Art.Surface(outside,doorWindow,stained,false).gameObject.layer=GateLens;
            doorWindow=null;
        }

        // The blade swings away from the hall. Test the distance to its full
        // length, including the moving tip. Never sweep a waiting partner aside.
        bool ClearSweep(float next)
        {
            float a=LeafAngle*next*Deg2Rad;
            var d=new Vector2(-Cos(a),Sin(a));
            foreach(var h in g.State.players)
            {
                if(!h.active || h.pos.y>4.297f || h.pos.z>5.049f)continue;
                var p=new Vector2(Abs(h.pos.x)-1.51f,h.pos.z-3.095f);
                var delta=p-d*Clamp(Vector2.Dot(p,d),0,1.503f);
                if(delta.sqrMagnitude<.326f*.326f)return false;
            }
            return true;
        }

        internal static bool CanSeeHall(Vector3 p)=>Abs(p.x)<9.65f && p.z>2.29f && p.z<15.41f && p.y<9;

        void SwingLeaves(KeepState k,float dt)
        {
            bool near=false;
            foreach(var h in g.State.players)
            {
                if(!h.active || h.boat)continue;
                var delta=h.pos-(h.pos.y>100?Origin:outside.position)-V(0,0,Sill);
                if(delta.sqrMagnitude<22 && Abs(delta.x)<3.17f && Abs(delta.y)<2.824f){near=true;break;}
            }
            float next=MoveTowards(k.entrance,near && g.State.stage>=3?1:0,dt*1.94f);
            if(next==k.entrance || !ClearSweep(next))return;
            k.entrance=next;
            OrientLeaves(k.entrance);
        }

        void OrientLeaves(float amount)
        {
            if(turnedTo==amount)return;
            turnedTo=amount;
            float swing=SmoothStep(0,1,amount)*LeafAngle;
            doorL.localRotation=Quaternion.Euler(0,-swing,0);
            doorR.localRotation=Quaternion.Euler(0,swing,0);
        }

        internal void Through(int seat,Vector3 previous)
        {
            var h=g.State.players[seat];
            if(Abs(h.pos.x)>1.237f || h.boat || g.State.stage<3)return;
            bool hall=h.pos.y>100;
            var from=hall?Origin:outside.position;
            var delta=h.pos-from;
            if(delta.y<-.18f || delta.y>1.48f)return;
            if(hall?delta.z<Sill || previous.z-from.z>=Sill:delta.z>Sill || previous.z-from.z<=Sill)return;
            // Hold in the porch if the second hunter has obstructed a leaf.
            if(g.State.keep.entrance<.613f)
            {
                g.Move(seat,V(0,0,previous.z-h.pos.z));
                return;
            }
            var destination=delta+(hall?outside.position:Origin);
            var peer=g.State.players[1-seat];
            if(peer.active && (peer.pos-destination).sqrMagnitude<.535f*.535f)
                destination.x=Clamp(peer.pos.x+(peer.pos.x<0?.54f:-.54f),-1.068f,1.068f);
            float vertical=h.vertical;
            g.Warp(seat,destination);
            h.vertical=vertical;
            if(!hall)g.Story(4);
            g.Sound("wood",hall?.866f:1.064f,.38f);
        }

        // Eye and hunter can be on opposite sides of the arch. Move the eye
        // to the other coordinate space on the frame it passes the threshold.
        internal void PassLens(Vector3 target,ref Vector3 pos)
        {
            if(GateRay(target,pos,out _,out var shift))pos+=shift;
        }

        internal float PorchBlend(Vector3 feet)
        {
            if(feet.y>100)return 1;
            if(g.State.stage<3 || Abs(feet.x)>3 || feet.z>7 || feet.z<2.895f)return 0;
            return SmoothStep(0,1,InverseLerp(6.8f,2.99f,feet.z))*InverseLerp(3,1.12f,Abs(feet.x));
        }

        // An older voyage can start in the drawer, by the replaced birch or
        // beneath the new workbench. Other valid landings must stay unchanged.
        internal void ClearFurniture(int seat,Hunter h)
        {
            if(h.AtRest || h.boat)return;
            var pos=h.pos;
            bool kitchen=pos.y>=419.98f && pos.y<420.969f && pos.x< -5.35f && pos.z>.7f && pos.z<5.59f;
            bool quay=pos.y>=1.15f && pos.y<2.81f && (pos.x> -6.14f && pos.x<2.93f &&
                pos.z>9.403f && pos.z<12.931f || (pos.Flat()-new Vector2(10.7f,7.8f)).sqrMagnitude<1.14f);
            if(!kitchen && !quay)return;
            bool Clear(Vector3 p)=>!Physics.CheckCapsule(p+V(0,.32f,0),p+V(0,1.26f,0),.239f,
                ~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore);
            if(Clear(pos))return;
            var other=g.State.players[1-seat];
            for(int radius=1;radius<=9;radius++)for(int j=0;j<16;j++)
            {
                Vector2 point=pos.Flat()+Vector2.up.Turn(22.5f*j)*(.265f*radius);
                if(kitchen && (point.x< -10.81f || point.x> -5.565f || point.y<.35f || point.y>5.891f))continue;
                var here=kitchen?point.Up(420.041f):g.World.field.Place(point,.051f);
                if(!Clear(here) || other.active && (other.pos-here).sqrMagnitude<.342f)continue;
                g.Warp(seat,here);
                return;
            }
            g.Warp(seat,kitchen?Origin+V(-6.192f,.068f,3.237f+seat):V(.813f*seat,1.261f,13.726f));
        }

        internal bool GateRay(Vector3 target,Vector3 pos,out float f,out Vector3 shift)
        {
            f=0;shift=default;
            if(g.State.stage<3 || Abs(target.x)>6.8f)return false;
            bool hall=target.y>100;
            var from=hall?Origin:outside.position;
            float wall=from.z+Sill;
            if(hall?pos.z<=wall || target.z>wall:pos.z>=wall || target.z<wall)return false;
            f=(wall-target.z)/(pos.z-target.z);
            Vector3 crossing=Vector3.Lerp(target,pos,f)-from;
            if(Abs(crossing.x)>1.377f || crossing.y<.058f || crossing.y>3.081f)return false;
            shift=(hall?outside.position:Origin)-from;
            return true;
        }
    }
}
