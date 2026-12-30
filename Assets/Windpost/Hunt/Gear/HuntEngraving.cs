using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        // One reward regardless of whether a blow, cinder or secondary arc lands the last point.
        void Injure(int owner,int k,float amount)
        {
            var e=Fight.enemies[k];
            if(e.hp<=0 || k==1)return;
            e.hp=Max(0,e.hp-amount);
            if(e.hp>0)return;
            e.stun=e.wind=e.hear=e.burning=e.rooted=e.rush=e.track=0;
            if(NightWatch.Visitor(k)){EndVerse();return;}
            if(k>2)e.rebirth=280;
            var h=Players[owner];
            h.ore=Min(HuntState.MaxStock,h.ore+(k==2?4:1));
        }

        void Infuse(int i,int k,Engraving mark,Vector3 away)
        {
            if(mark==Engraving.Plain || mark==Engraving.Star)return;
            var e=Fight.enemies[k];
            var h=Players[i];
            if(mark==Engraving.Storm)
            {
                int target=-1;
                float range=4.7f;
                for(int b=0;b<Fight.enemies.Length;b++)
                {
                    if(b==k || b==1 || Fight.enemies[b].hp<=0 || !CanMeet(b,h))continue;
                    var next=Fight.enemies[b];
                    float distance=Vector3.Distance(e.pos,next.pos);
                    if(distance>=range || Blocked(Chest(e.pos),Chest(next.pos)))continue;
                    range=distance;target=b;
                }
                if(target>=0)
                {
                    var next=Fight.enemies[target];
                    Fight.duel[i].arc=AimPoint(target,next);
                    next.pain=.26f;next.hits++;
                    Injure(i,target,12);
                }
                else Injure(i,k,4);
                return;
            }
            if(e.hp<=0)return;
            switch(mark)
            {
                case Engraving.Tide:
                    var push=away*(h.wet>0?.79f:.34f);
                    for(int j=0;j<4;j++)if(!MoveEnemy(e,push*.25f,k))break;
                    break;
                case Engraving.Ember:
                    e.burning=2.15f;
                    e.cinderOwner=i;
                    break;
                case Engraving.Grove:
                    if(e.rooted<=0)
                    {
                        e.rooted=.81f;
                        if(h.active && h.hp>0)h.hp=Min(100,h.hp+4);
                    }
                    break;
            }
        }
    }

    // A small enamel clasp beside the left hip is visible even when both hands are busy.
    sealed class BeltClasp
    {
        readonly Transform[] models=new Transform[4];
        int active;
        public BeltClasp(Pose pose)
        {
            for(int i=1;i<models.Length;i++)
            {
                var c=new Carving();
                var metal=Carving.Color(0xe1a451,Carving.Brass);
                var face=Carving.Color(i==1?0x148b9c:i==2?0x458665:0x97432e,Carving.Paint);
                var up=Vector3.up;
                var right=Vector3.right;
                var tip=Vector3.forward*.02f;
                c.Tube(up*.062f,Vector3.zero,.007f,metal,6);
                c.Tube(Vector3.zero,tip,.052f,metal,8);
                c.Tube(tip,tip*1.44f,.045f,face,8);
                Vector3 p=tip*1.51f;
                if(i==3)
                {
                    c.Tube(p+up*.031f,p-up*.036f,.006f,metal,6);
                    c.Tube(p-right*.02f+up*.014f,p+right*.02f+up*.014f,.004f,metal,6);
                    for(int s=-1;s<=1;s+=2)
                        c.Tube(p-up*.033f,p-up*.011f+right*.032f*s,.006f,metal,6);
                }
                else
                {
                    for(int j=-1;j<=1;j++)
                    {
                        Vector3 a=p-right*.031f+up*(j*.018f-.008f);
                        Vector3 b=p+right*.032f+up*(j*.018f+.007f);
                        if(i==1)
                        {
                            c.Tube(a,p+up*(j*.018f+.006f),.004f,metal,5);
                            c.Tube(p+up*(j*.018f+.006f),b-up*.011f,.004f,metal,5);
                        }
                        else c.Tube(p-right*.021f-up*.019f,b,.004f,metal,5);
                    }
                }
                var model=models[i]=QuayForge.Bake(c,"Belt charm "+i,pose.Joint("Spine"));
                model.localPosition=new Vector3(.143f,-.056f,.111f);
                model.localRotation=Quaternion.Euler(-7,39,-3);
                model.gameObject.SetActive(false);
            }
        }
        public void Select(Brooch pin)
        {
            if((int)pin==active)return;
            if(active!=0)models[active].gameObject.SetActive(false);
            active=(int)pin;
            if(active!=0)models[active].gameObject.SetActive(true);
        }
    }
}
