using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntPort
    {
        Pose cub;
        Transform eyelids,snout,treat,motherOfPearl,lid;
        Vector3 shelf;
        int sandRevision=-1;
        float interest,heading=213;
        bool freeBeach;
        internal float Caress {get;private set;}
        internal float NoseGap {get;private set;}
        internal Vector3 Cub=>cub.root.position;
        internal bool Shy=>Log.startled>0 && S.time-Log.startled<7.7f;
        bool Feeding=>Log.friend && S.time-Log.sealAt<1.94f;

        void PrepareSeal()
        {
            const string key="Shoal/ButtonSeal";
            cub=new Pose(Art.Model(key,g.Root),"Seal",0,false);
            cub.Dress(key);
            snout=cub.Joint("Head");eyelids=cub.Joint("Blink");
            motherOfPearl=Art.Model("Cays/DawnShell",g.Root);
            lid=Art.Find(motherOfPearl,"Lid");
            motherOfPearl.localScale=Vector3.one*.245f;
            motherOfPearl.gameObject.SetActive(false);
            treat=Art.Model("Shoal/SilverDart",g.Root);
            treat.gameObject.SetActive(false);
        }

        void Rookery()
        {
            if(sandRevision==S.tide.revision)return;
            sandRevision=S.tide.revision;
            freeBeach=false;
            for(int n=0;n<14;n++)
            {
                var p=new Vector2(n%2==0?15.06f:14.08f,24.73f-n/2*.802f);
                if(!SandAvailable(p) || (p-new Vector2(13.5f,22)).sqrMagnitude<1.71f)continue;
                shelf=g.World.field.Place(p,.004f);
                freeBeach=true;
                break;
            }
            if(cub.root.gameObject.activeSelf!=freeBeach)cub.root.gameObject.SetActive(freeBeach);
        }

        bool SandAvailable(Vector2 p)
        {
            foreach(var w in S.tide.works)
                if((p-w.at).sqrMagnitude<34 && w.Distance(p)<.89f)return false;
            return true;
        }

        bool SealNear(Hunter h)
        {
            Rookery();
            if(!freeBeach || h.boat || h.swimming || h.scrambling || h.pos.y>2.1f ||
                (h.pos-shelf).sqrMagnitude>2.93f || h.pos.y<shelf.y-.17f || h.pole.Active || !h.ground)return false;
            return !Physics.Linecast(h.pos+Vector3.up*.76f,shelf+Vector3.up*.31f,
                ~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore);
        }

        void CheckSeal()
        {
            Rookery();
            if(!freeBeach || Log.friend || Shy)return;
            for(int i=0;i<2;i++)
            {
                var h=S.players[i];
                if(!h.active || h.boat || (h.pos-shelf).sqrMagnitude>10.17f ||
                    h.speed<5.64f && S.fight.duel[i].cut==Cut.Idle)continue;
                Log.startled=S.time;
                g.Notify(i,"port.alarmed");
                break;
            }
        }

        void Share(int i)
        {
            var h=S.players[i];
            if(Shy){g.Notify(i,"port.wait");return;}
            if(Feeding || h.speed>5.21f || S.fight.duel[i].cut!=Cut.Idle)
            {g.Notify(i,"port.soft");return;}
            if(!Log.friend && h.fish<=0){g.Notify(i,"port.needFish");return;}
            Log.bait=!Log.friend;
            if(!Log.friend)
            {
                h.EatFish();
                Log.friend=true;
                g.Notify(i,"port.received");
                g.Sound("chime",1.37f,.58f);
            }
            else g.Notify(i,"port.purr");
            Log.keeper=i;Log.sealAt=S.time;
            Face(h,shelf);
            h.Act(Chore.Share);
        }

        float Petting(Hunter h)
        {
            if(!h.active || !h.ground || h.boat || h.hands<=0 || h.gesture!=Chore.Share ||
               h.speed>1.92f || (h.pos-shelf).sqrMagnitude>3.5f)return 0;
            return SmoothStep(0,1,Min(h.Progress*2.78f,(1-h.Progress)*3.65f));
        }

        void Seal(float dt)
        {
            Rookery();
            if(!freeBeach)return;
            float t=S.time,escape=t-Log.startled;
            var friend=S.players[Log.keeper];
            var guest=Visitor(shelf,6);
            float touch=Feeding?Petting(friend):0;
            float proximity=guest==null || Shy?0:1;
            interest=MoveTowards(interest,proximity,dt*(proximity>0?2.47f:1.46f));
            float awake=Max(touch,interest);
            float aim=guest!=null?Atan2(guest.pos.x-shelf.x,guest.pos.z-shelf.z)*Rad2Deg:214;
            var pos=shelf;
            float retreat=0;
            float roll=0;
            if(Shy)
            {
                retreat=SmoothStep(0,1,Min(escape*.88f,(7.7f-escape)*.73f));
                var offshore=shelf.Flat()+Vector2.right*2.92f*retreat;
                float surface=g.Tides.Level(offshore);
                if(SandAvailable(offshore))
                {
                    float y=Max(g.World.field.Ground(offshore),surface-.239f+.043f*Sin(t*3.1f));
                    pos=offshore.Up(y+.012f);
                    aim=escape<6.4f?90:268;
                    float ahead=g.World.field.Ground(offshore+Vector2.right*.27f);
                    float behind=g.World.field.Ground(offshore-Vector2.right*.27f);
                    roll=(aim==90?1:-1)*Atan2(behind-ahead,.54f)*Rad2Deg*InverseLerp(-.26f,.41f,y-surface);
                }
            }
            if(touch>0)
            {
                var body=g.Bodies[Log.keeper].root;
                var end=body.TransformPoint(-.111f,0,.788f);
                end.y=g.World.field.Ground(end.Flat())+.004f;
                pos=Vector3.Lerp(pos,end,touch);
                aim=friend.yaw+180;
            }
            heading=MoveTowardsAngle(heading,aim,dt*356);
            float glance=Clamp(DeltaAngle(heading,aim),-27,27);
            var rotation=Quaternion.Euler(roll,LerpAngle(heading,aim,touch),0);
            cub.root.SetPositionAndRotation(pos,rotation);
            cub.Detail(15);
            float blink=Clamp01((Abs(Repeat(t+.47f,3.93f)-2.51f)-.032f)*16);
            eyelids.localScale=new Vector3(1,Lerp(.076f,1,Clamp01(awake*1.62f)*blink),1);
            cub.Turn("Spine",Lerp(8,-11,awake)+1.51f*Sin(t*2.11f),2*awake-4);
            cub.Turn("Head",Lerp(17,-14,awake)+touch*Sin(t*7)*4,Lerp(9,glance,awake),awake*(9*Cos(t*2.35f)));
            cub.Turn("ForeL",0,11+5*awake+12*retreat*Sin(9*t));
            cub.Turn("ForeR",0,-13-3*awake-12*retreat*Sin(9*t));
            cub.Turn("HindL",6+5*awake+4*Sin(t*5.7f),5);
            cub.Turn("HindR",16*awake+7*Cos(t*5.7f),-7,9*awake);
            cub.Turn("Tail",9-20*awake,Sin(t*(Log.friend?6.6f:2.7f))*26);
            if(motherOfPearl.gameObject.activeSelf!=Log.friend)motherOfPearl.gameObject.SetActive(Log.friend);
            if(!Log.friend)return;
            Vector3 gem=shelf+new Vector3(-.52f,0,.36f);
            motherOfPearl.SetPositionAndRotation(gem,Quaternion.Euler(0,159,0));
            lid.localRotation=Quaternion.Euler(-54*awake,0,0);
        }

        public void Pet()
        {
            var friend=S.players[Log.keeper];
            float u=friend.Progress;
            Caress=freeBeach && Feeding?Petting(friend):0;
            bool show=Log.bait && Caress>.04f && u<.465f;
            if(treat.gameObject.activeSelf!=show)treat.gameObject.SetActive(show);
            if(Caress<=0)return;
            var stance=g.Combat.Stance(Log.keeper);
            var body=g.Bodies[Log.keeper].root;
            var hand=stance.Primary;
            var nose=snout.TransformPoint(0,.067f,.29f);
            float lift=SmoothStep(0,1,(u-.44f)*7);
            var touch=nose+body.forward*(.058f*lift)+Vector3.up*(lift*(.04f+.012f*Sin(u*36)));
            var grip=hand.Reach(body.InverseTransformPoint(touch),Vector3.right,true,Caress);
            hand.Relax(.12f+.58f*(1-lift));
            NoseGap=(grip-touch).magnitude;
            if(show)treat.SetPositionAndRotation(grip-Vector3.up*.039f,body.rotation*Quaternion.Euler(-9,87,11));
        }
    }
}
