using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;
using static Windpost.HuntMoves;

namespace Windpost
{
    public enum Chore { Reach, Gather, Letter, Bowl, Hammer, Lever, Signal, Change, Share }

    public sealed partial class Hunter
    {
        public Chore gesture;
        internal float Duration=>gesture switch
        {
            Chore.Reach=>.48f,Chore.Gather=>.61f,Chore.Letter=>1.36f,Chore.Hammer=>.86f,
            Chore.Lever=>.81f,Chore.Bowl=>.92f,Chore.Signal=>.57f,Chore.Change=>.245f,Chore.Share=>1.86f,_=>.34f
        };
        internal float Progress=>1-Clamp01(hands/Duration);
        public void Act(Chore task)
        {
            if(!active || boat || swimming || hp<=0 || scrambling)return;
            gesture=task;
            hands=Duration;
        }
    }

    sealed partial class HuntMotion
    {
        Transform palmL,palmR,bowl,letter,hammer,die;
        static readonly Vector3 Slug=V(-.117f,.046f,0),Face=V(0,.282f,.131f);
        float swingAt;
        bool chore;
        const float Pin=.56f;

        void EquipHands()
        {
            palmL=pose.Joint("HandL");
            palmR=pose.Joint("HandR");
            var c=new Carving();
            c.Tube(V(0,-.108f,0),V(0,.336f,0),.022f,Oak);
            c.Tube(V(0,-.126f,0),V(0,-.089f,0),.032f,BrassEdge);
            c.Block(V(0,.282f,0),.105f,.106f,.226f,Iron);
            for(int k=-1;k<=1;k+=2)c.Block(V(0,.282f,.116f*k),.089f,.088f,.03f,Slate);
            c.Tube(V(0,.351f,0),V(0,.293f,0),.029f,BrassEdge);
            hammer=Bake(c,pose.root,"Planishing hammer");
            c=new Carving();
            c.Tube(V(-.101f,0,0),V(.079f,0,0),.022f,Iron);
            c.Tube(V(.062f,0,0),V(.079f,0,0),.031f,Gilt);
            c.Tube(V(-.117f,-.037f,0),V(-.117f,.027f,0),.077f,Slate,8);
            c.Tube(V(-.117f,.027f,0),Slug,.052f,BrassEdge,8);
            c.Ring(Slug,.039f,.003f,Red);
            die=Bake(c,pose.root,"Mint die");
            c=new Carving();
            c.Tube(V(0,-.044f,0),V(0,.02f,0),.111f,Sea);
            c.Tube(V(0,.019f,0),V(0,.033f,0),.137f,Sea);
            c.Tube(V(0,.032f,0),V(0,.036f,0),.123f,BrassEdge);
            c.Ring(V(0,.033f,0),.135f,.011f,Ivory);
            for(int k=-1;k<=1;k++)c.Tube(V(.042f*k,.034f,-.057f),V(.042f*k,.034f,.06f),.012f,k==0?Red:Flag);
            bowl=Bake(c,pose.root,"Supper");
            c=new Carving();
            c.Block(default,.227f,.008f,.28f,Ivory);
            for(int j=0;j<7;j++)
            {
                var p=V(0,.0049f,-.06f+.027f*j);
                c.Block(p,.122f+(j%2)*.042f,.004f,.01f,Sea);
            }
            c.Tube(V(-.061f,.004f,-.097f),V(-.061f,.009f,-.097f),.022f,Red);
            for(int k=-1;k<=1;k+=2)c.Tube(V(-.119f,0,.144f*k),V(.119f,0,.144f*k),.014f,Gilt);
            letter=Bake(c,pose.root,"Jetty dispatch");
            foreach(var prop in new[]{bowl,letter,hammer,die})prop.gameObject.SetActive(false);
        }

        static void Visible(Transform t,bool on)
        {
            if(t.gameObject.activeSelf!=on)t.gameObject.SetActive(on);
        }

        void PrepareHands(Hunter h,Duel d)
        {
            chore=h.hands>0 && d.cut==Cut.Idle && !h.rope.hooked && h.active && h.hp>0 &&
                  !h.boat && h.ground && !h.swimming && !h.scrambling;
            bool carrying=chore && h.Progress>.087f && h.Progress<.921f;
            Visible(hammer,carrying && h.gesture==Chore.Hammer);
            Visible(die,hammer.gameObject.activeSelf);
            Visible(letter,carrying && h.gesture==Chore.Letter);
            Visible(bowl,carrying && h.gesture==Chore.Bowl);
        }

        void Gesture(Hunter h,float t)
        {
            if(h.rope.hooked)
            {
                float cycle=Sin((1.3f-h.rope.life)*15);
                hips.localPosition-=Vector3.up*.093f;
                pose.Turn("Spine",-13+cycle*4,cycle*12);
                pose.Turn("Head",12,-cycle*4);
                pose.Turn("ArmL",-68-17*cycle,13,-6);
                pose.Turn("ArmR",-68+17*cycle,-13,6);
                pose.Turn("ElbowL",-52+29*cycle);
                pose.Turn("ElbowR",-52-29*cycle);
                pose.Turn("Scarf",45,8*cycle);
                return;
            }
            if(h.slide>0)
            {
                float u=Sin(PI*Clamp01(h.slide/.32f));
                hips.localPosition-=Vector3.up*(.11f*u);
                pose.Turn("Spine",18*u,23*u);
                pose.Turn("Head",-9*u,-17*u);
                pose.Turn("Scarf",u*46);
                return;
            }
            if(!chore)return;
            float phase=h.Progress;
            float w=SmoothStep(0,1,Min(phase*5,(1-phase)*5));
            float swing=Sin(PI*phase);
            switch(h.gesture)
            {
                case Chore.Letter:
                case Chore.Bowl:
                    bool sip=h.gesture==Chore.Bowl;
                    float lift=sip?Pow(swing,4):.31f;
                    pose.Turn("Spine",w*(9-7*lift),0);
                    pose.Turn("Head",w*(19-24*lift));
                    pose.Turn("ArmL",-(19+22*lift)*w,9,1);
                    pose.Turn("ArmR",-(19+22*lift)*w,-9,-1);
                    pose.Turn("ElbowL",(-62-26*lift)*w,11);
                    pose.Turn("ElbowR",(-62-26*lift)*w,-11);
                    break;
                case Chore.Gather:
                    hips.localPosition-=Vector3.up*(.207f*swing);
                    pose.Turn("Spine",43*swing,14*swing,6*swing);
                    pose.Turn("Head",-13*swing);
                    pose.Turn("ArmR",27*swing,6,-9);
                    pose.Turn("ElbowR",-17*swing);
                    pose.Turn("ArmL",-13*swing,7,19*swing);
                    break;
                case Chore.Share:
                    hips.localPosition-=Vector3.up*(.174f*w);
                    pose.Turn("Spine",42*w,-4*w,3*w);
                    pose.Turn("Head",-9*w,-11*w,4*w);
                    pose.Turn("ArmL",19*w,8*w,24*w);
                    pose.Turn("ElbowL",-31*w);
                    pose.Turn("ArmR",1,-6,-11);
                    pose.Turn("ElbowR",-24*w);
                    break;
                case Chore.Lever:
                    float pull=SmoothStep(0,1,phase);
                    hips.localPosition-=Vector3.up*(.1f*swing);
                    pose.Turn("Spine",w*(24-41*pull),0);
                    pose.Turn("Head",-5*w);
                    pose.Turn("ArmL",w*(-74+48*pull),12,3);
                    pose.Turn("ArmR",w*(-74+48*pull),-12,-3);
                    pose.Turn("ElbowL",w*(-34-45*pull));
                    pose.Turn("ElbowR",w*(-34-45*pull));
                    break;
                case Chore.Hammer:
                    float hit=SmoothStep(0,1,InverseLerp(.286f,Pin,phase));
                    float raise=w*(1-hit);
                    hips.localPosition-=Vector3.up*(hit*w*.069f);
                    pose.Turn("Spine",w*(-12+31*hit),9*raise);
                    pose.Turn("Head",11*w);
                    pose.Turn("ArmR",-97*raise-18*w);
                    pose.Turn("ElbowR",-26*w-31*raise);
                    pose.Turn("ArmL",-33*w,0,13*w);
                    pose.Turn("ElbowL",-34*w);
                    break;
                case Chore.Change:
                    pose.Turn("ArmR",-101*swing,9,-24*swing);
                    pose.Turn("ElbowR",-114*swing);
                    pose.Turn("Spine",7*swing,24*swing);
                    break;
                case Chore.Signal:
                    pose.Turn("ArmR",-93*w,-33,-19*w);
                    pose.Turn("ElbowR",-28*w);
                    pose.Turn("Head",3,17*w);
                    break;
                default:
                    pose.Turn("Spine",11*swing,-9*swing);
                    pose.Turn("ArmR",-68*swing,-7,-6);
                    pose.Turn("ElbowR",-18*swing);
                    break;
            }
        }

        // Constrain the entire item to both palms. The raw wrist midpoint leaves
        // small props floating between the hands on these broad-shouldered rigs.
        void Offer(Hunter h,float u,QuayStance stance)
        {
            var a=stance.Primary;
            var b=stance.SupportHand;
            var root=pose.root;
            var w=SmoothStep(0,1,Min(u,1-u)*12);
            if(h.gesture==Chore.Gather)
            {
                var pick=Sin(PI*u);
                a.Reach(V(-.116f,.59f-.48f*pick,.129f+.279f*pick),Vector3.forward,true,pick);
                return;
            }
            if(h.gesture==Chore.Lever)
            {
                float pull=SmoothStep(0,1,u);
                var handle=V(0,Lerp(.94f,.69f,pull),Lerp(.43f,.22f,pull));
                a.Reach(handle-Vector3.right*.146f,Vector3.right,false,w);
                b.Reach(handle+Vector3.right*.146f,Vector3.left,false,w);
                return;
            }
            bool sip=h.gesture==Chore.Bowl;
            if(!sip && h.gesture!=Chore.Letter)return;
            float lift=sip?Pow(Sin(u*PI),4):SmoothStep(0,1,Min(u,1-u)*3);
            var want=sip?V(0,.707f+.455f*lift,.324f+.016f*lift):V(0,.666f+.246f*lift,.317f+.049f*lift);
            var turn=Quaternion.Euler(sip?-22*lift:-17-19*lift,0,0);
            var axis=turn*Vector3.up;
            var offset=Vector3.right*(sip?.136f:.115f);
            var wrist=HuntGrip.Wrist(axis);
            var mid=HuntGrip.Pair(want,a.Shoulder+wrist*HuntGrip.Palm(true)+offset,
                b.Shoulder+wrist*HuntGrip.Palm(false)-offset);
            a.Reach(mid-offset,axis,!sip,w);
            b.Reach(mid+offset,axis,!sip,w);
            (sip?bowl:letter).SetPositionAndRotation(root.TransformPoint(mid),root.rotation*turn);
        }

        void StrikeDie(HuntGame game,int i,TideGlint fx,float u)
        {
            var root=pose.root;
            var arms=game.Combat.Stance(i);
            var lift=SmoothStep(0,1,InverseLerp(.088f,.276f,u));
            var hit=SmoothStep(0,1,InverseLerp(.286f,Pin,u));
            float bounce=Sin(PI*InverseLerp(Pin+.081f,.942f,u));
            var left=arms.SupportHand.Reach(V(.102f,.778f-.056f*(1-lift),.322f),Vector3.right);
            die.SetPositionAndRotation(left,root.rotation);
            var contact=die.TransformPoint(Slug);
            var q=Quaternion.Euler(Lerp(37-61*lift,90,hit)-bounce*29,Lerp(23,52,hit),0);
            var grip=Vector3.Lerp(V(-.238f,.769f+.277f*lift,.192f),
                root.InverseTransformPoint(contact)-q*Face,hit)+Vector3.up*(bounce*.034f);
            var hand=arms.Primary.Reach(grip,q*Vector3.up);
            hammer.SetPositionAndRotation(hand,root.rotation*q);
            if(swingAt>=Pin || u<Pin || (hammer.TransformPoint(Face)-contact).sqrMagnitude>.0002f)return;
            fx.Burst(contact,Tints[5],RoundToInt(15*game.Feedback),1.1f,Impact.Steel);
            if((contact-game.State.players[game.Local].pos).sqrMagnitude<128)game.Sound("forge",1.13f,.55f);
        }

        void PlayHands(HuntGame game,int i,TideGlint fx)
        {
            var h=game.State.players[i];
            var root=pose.root;
            if(h.rest is Resting.Scope or Resting.Pealing){WatchHands(game,i);return;}
            if(chore)
            {
                float u=h.Progress;
                if(hammer.gameObject.activeSelf)StrikeDie(game,i,fx,u);
                Offer(h,u,game.Combat.Stance(i));
                if(h.gesture==Chore.Signal)
                {
                    var at=palmR.TransformPoint(HuntGrip.Palm(true));
                    fx.Ring(at,180*u,317,.18f,.032f,Tints[2],Sin(PI*u),14);
                    fx.Glow(at,.175f,Tints[0],Sin(PI*u));
                }
            }
            swingAt=chore?h.Progress:0;
            if(h.slide>0)
            {
                for(int side=-1;side<=1;side+=2)
                {
                    var start=h.pos+Vector3.up*.11f+root.right*(side*.146f);
                    var to=start-root.forward*1.16f+root.right*(.27f*side);
                    fx.Line(start,to,.13f,Tints[0],.73f);
                    fx.Line(start,to,.033f,Color.white,.95f);
                }
            }
        }
    }
}
