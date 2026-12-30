using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    // The joints are the measured centres of the expedition rig in model space.
    readonly struct HuntStrike
    {
        public readonly Vector3 hips,main,off;
        public readonly Quaternion pelvis,spine;
        public readonly float lean,turn;

        public HuntStrike(Cut cut,int weapon,float flow)
        {
            bool bow=weapon==Bow;
            float u=SmoothStep(0,1,flow);
            turn=bow?-1:cut==Cut.Cast?-.41f+u*.97f:(u*2-1)*(cut==Cut.Back || cut==Cut.Return?-1:1);
            lean=bow?5:cut==Cut.Cast?Lerp(-8,16,u):cut==Cut.Crush?Lerp(-13,34,u):
                 cut==Cut.Plunge?Lerp(19,47,u):cut==Cut.Rush?34-18*u:cut==Cut.Return?27-24*u:
                 cut==Cut.Finish?Lerp(-16,49,u):7+Sin(u*PI)*(weapon==Heavy?28:19);
            bool sweep=cut==Cut.Turn || cut==Cut.Counter;
            float depth=bow?.028f:cut==Cut.Crush?.048f+.071f*u:cut==Cut.Finish?.015f+.147f*u:
                cut==Cut.Return?.118f-.077f*u:.049f+.023f*Sin(u*PI);
            hips=new Vector3(.021f*turn,.58f-depth,(cut==Cut.Rush?.091f:.036f)*Sin(u*PI));
            pelvis=Quaternion.Euler(0,turn*(sweep?59:weapon==Heavy?23:16),0);
            spine=Quaternion.Euler(lean,bow?-26:turn*(sweep?53:weapon==Twins?22:32),-turn*7);
            var pivot=hips+pelvis*Vector3.up*.137f;
            var facing=pelvis*spine;
            main=pivot+facing*new Vector3(-.181f,.214f,-.006f);
            off=pivot+facing*new Vector3( .181f,.214f,-.006f);
        }

        public void Apply(Pose pose,float weight)
        {
            var body=pose.Joint("Body");
            var back=pose.Joint("Spine");
            var head=pose.Joint("Head");
            body.localPosition=Vector3.Lerp(body.localPosition,hips,weight);
            body.localRotation=Quaternion.Slerp(body.localRotation,pelvis,weight);
            back.localRotation=Quaternion.Slerp(back.localRotation,spine,weight);
            head.localRotation=Quaternion.Slerp(head.localRotation,
                Quaternion.Euler(-lean*.63f,-turn*28,turn*6),weight);
            pose.Turn("Scarf",weight*(13+turn*17),turn*weight*19);
            pose.Turn("Bag",weight*(-lean*.27f+7),weight*turn*4);
        }
    }

    static class HuntGrip
    {
        static readonly float Reach=new Vector3(.055f,.176f,.007f).magnitude+
            new Vector3(.002f,.168f,.075f).magnitude-.002f;

        public static Quaternion Wrist(Vector3 axis)=>Quaternion.FromToRotation(Vector3.forward,axis);
        public static Vector3 Palm(bool right)=>new Vector3(right?.014f:-.014f,-.075f,.02f);
        public static float Support(int w)=>w==Heavy?-.155f:w==Spear?.258f:0;

        // Project a two-handed grip into the intersection of the two reach spheres.
        public static Vector3 Fit(Vector3 want,Vector3 axis,Vector3 right,Vector3 left,int w,bool other=false)
        {
            var rotation=Wrist(axis);
            Vector3 a=(other?left:right)+rotation*Palm(!other);
            float gap=Support(w);
            if(gap==0)return a+Vector3.ClampMagnitude(want-a,Reach);
            var b=left+rotation*Palm(false)-axis*gap;
            return Pair(want,a,b);
        }

        internal static Vector3 Pair(Vector3 want,Vector3 a,Vector3 b)
        {
            var p=a+Vector3.ClampMagnitude(want-a,Reach);
            if((p-b).sqrMagnitude<=Reach*Reach)return p;
            p=b+Vector3.ClampMagnitude(want-b,Reach);
            if((p-a).sqrMagnitude<=Reach*Reach)return p;
            var middle=(a+b)*.5f;
            float radius=Sqrt(Max(0,Reach*Reach-(a-middle).sqrMagnitude));
            return middle+Vector3.ClampMagnitude(Vector3.ProjectOnPlane(want-middle,b-a),radius);
        }

        public static Vector3 BowGrip(float weight)=>Vector3.Lerp(
            new Vector3(.366f,.705f,.231f),new Vector3(.141f,.973f,.425f),weight);

        public static void Archery(Vector3 right,Vector3 left,Quaternion angle,float weight,float pull,
            out Vector3 hold,out Vector3 nock)
        {
            var want=BowGrip(weight);
            var offset=angle*new Vector3(-.032f,.047f,-pull);
            var a=left+Wrist(angle*Vector3.up)*Palm(false);
            var b=right+Wrist(angle*Vector3.forward)*Palm(true)-offset;
            hold=Pair(want,a,b);
            nock=hold+offset;
        }

        public static float Pull(float charge)=>.389f+.125f*charge;

        public static Vector3 Launch(Cut cut,int w,float charge,float elevation=0)
        {
            if(w==Bow)
            {
                var frame=new HuntStrike(cut,w,0);
                var tilt=Quaternion.Euler(-elevation,0,0);
                Archery(frame.main,frame.off,tilt,1,Pull(charge),out _,out var nock);
                return nock+tilt*Vector3.forward*.64f;
            }
            Strike(cut,w,0,false,out var grip,out var tip);
            return Vector3.Lerp(grip,tip,.864f/Length[Staff]);
        }

        public static void Strike(Cut cut,int w,float u,bool other,out Vector3 grip,out Vector3 tip,float tilt=0)
        {
            var posture=new HuntStrike(cut,w,u);
            if(w==Staff)
            {
                var up=new Vector3(-.086f,.29f+.21f*u,1).normalized;
                grip=Fit(new Vector3(-.122f,.801f,.348f-.084f*u),up,posture.main,posture.off,w);
                tip=grip+up*Length[w];
                return;
            }
            float v=w==Twins?InverseLerp(other?.22f:0,other?1:.78f,u):u;
            float arc=SmoothStep(0,1,v);
            bool point=Point(w,cut) && w!=Heavy && w!=Twins;
            float yaw=point?Lerp(-8,6,arc):cut==Cut.Back?Lerp(68,-81,arc):
                      cut==Cut.Counter?Lerp(-129,141,arc):cut==Cut.Turn?Lerp(-153,157,arc):
                      cut==Cut.Return?Lerp(88,-103,arc):cut==Cut.Finish?Lerp(-27,19,arc):Lerp(-76,69,arc);
            float angle=point?4:cut==Cut.Back?Lerp(-12,29,arc):cut==Cut.Crush || cut==Cut.Plunge?
                        Lerp(66,-35,arc):cut==Cut.Finish?Lerp(71,-35,arc):cut==Cut.Turn?Lerp(8,-6,arc):
                        cut==Cut.Return?Lerp(-12,28,arc):Lerp(13,-7,arc);
            if(w==Heavy && cut!=Cut.Counter)
            {
                yaw*=.93f;
                if(cut==Cut.Slash)angle=Lerp(35,-18,arc);
                if(cut==Cut.Back)angle=Lerp(-24,42,arc);
                if(cut==Cut.Point){angle=Lerp(84,-38,arc);yaw=Lerp(-11,6,arc);}
            }
            if(w==Twins && cut==Cut.Point){angle=Lerp(28,-12,arc);yaw=Lerp(-57,54,arc);}
            if(w==Twins && !point)angle+=other?12:-9;
            // Pitch toward the low shell or the uphill chest before fitting both wrists.
            // Angle only affects the leading edge. Preserve the high starting pose of a crush.
            if(tilt!=0)angle=Clamp(angle+tilt*InverseLerp(76,23,Abs(angle)),-83,83);
            var ray=Quaternion.Euler(-angle,yaw,0)*Vector3.forward;
            var hand=new Vector3(-.076f,.79f,point?Lerp(-.04f,.171f,arc):.075f)+Direction(yaw*.74f)*.283f;
            hand.y+=ray.y*.21f;
            if(w==Twins)hand.y+=other?.061f:-.058f;
            if(other){ray.x=-ray.x;hand.x=-hand.x;}
            if(w==Heavy && cut==Cut.Point)hand.y+=.21f*(1-arc);
            if(w==Twins && (cut==Cut.Slash && other || cut==Cut.Back && !other))
            {
                // A tighter crossing arc lets the guarding hand catch up after the lead edge.
                float side=other?1:-1;
                hand=Vector3.Lerp(hand,new Vector3(side*.21f,.836f,.297f),.61f);
                ray=Vector3.Slerp(ray,new Vector3(-side*.27f,.32f,.91f).normalized,.57f);
            }
            if(w==Twins && cut==Cut.Turn)
            {
                // Keep the inside wrist in front of the turning ribs as the leading edge wraps around.
                var forward=Vector3.ProjectOnPlane(posture.pelvis*posture.spine*Vector3.forward,Vector3.up).normalized;
                var side=Vector3.Cross(Vector3.up,forward)*(other?1:-1);
                var mid=(posture.main+posture.off)*.5f;
                var delta=hand-mid;
                float reach=Vector3.Dot(side,delta);
                float depth=Vector3.Dot(forward,delta);
                hand+=side*Max(0,-.039f-reach)+forward*Max(0,Lerp(.298f,.153f,InverseLerp(.07f,.271f,reach))-depth);
            }
            grip=Fit(hand,ray,posture.main,posture.off,w,other);
            tip=grip+ray*Length[w];
        }
    }
}
