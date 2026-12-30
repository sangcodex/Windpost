using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        readonly Transform[] parcels=new Transform[Berths];
        readonly string[] offer=new string[Berths],returnLoad=new string[Berths],seek=new string[Berths];
        readonly string[] pickups={"roles.take.0","roles.take.1","roles.take.2","roles.take.3","roles.take.4","roles.take.5"};
        readonly string[] pay={"roles.done.0","roles.done.1","roles.done.2","roles.done.3","roles.done.4","roles.done.5"};
        internal Transform Parcel(int i)=>parcels[i];
        internal float BasketGap {get;private set;}
        internal float RigTravel {get;private set;}

        void Parcels()
        {
            for(int i=0;i<Berths;i++)
            {
                var sample=parcels[i]=Art.Model("Registry/Freight"+(i+1),g.Root);
                sample.localScale=Vector3.one*.423f;
                sample.gameObject.SetActive(false);
                offer[i]=g.T("roles.pick",g.T(Records[i]));
                returnLoad[i]=g.T("roles.return",g.T(Records[i]));
                seek[i]=g.T("roles.ask",g.T(Records[i]));
            }
        }

        void CarryGoods()
        {
            BasketGap=RigTravel=0;
            for(int i=0;i<Berths;i++)
            {
                int seat=Book.first==i+1?0:Book.second==i+1?1:-1;
                Transform sample=parcels[i];
                var player=seat<0?null:S.players[seat];
                bool carried=player!=null && player.active && !player.boat && !player.AtRest &&
                    !player.scrambling && !player.swimming && !player.pole.Active &&
                    player.hp>0 && S.fight.duel[seat].cut==Cut.Idle && !player.rope.hooked &&
                    (player.hands<=0 || player.gesture==Chore.Gather) && g.Bodies[seat].root.gameObject.activeSelf;
                if(sample.gameObject.activeSelf!=carried)sample.gameObject.SetActive(carried);
                if(!carried)continue;
                var root=g.Bodies[seat].root;
                var gear=g.Bodies[seat].expedition;
                float rise=player.hands>0?Field.Smooth(.08f,.83f,player.Progress):1;
                float level=gear.Kit?.865f:.719f;
                var local=V(0,level-.325f*(1-rise)+.009f*Sin(2.98f*Now),.476f+.13f*(1-rise));
                var stance=g.Combat.Stance(seat);
                Vector3 gripR=V(-.23f,.061f,-.146f),gripL=V(.23f,.061f,-.146f);
                // The tray has a single rigid span. Fit it between both arm
                // reach regions before solving either wrist separately.
                Vector3 reachR=stance.Primary.Shoulder+HuntGrip.Palm(true)-gripR;
                Vector3 reachL=stance.SupportHand.Shoulder+HuntGrip.Palm(false)-gripL;
                local=HuntGrip.Pair(local,reachR,reachL);
                if(gear.Kit)
                {
                    for(int k=0;k<6;k++)
                    {
                        var aligned=gear.AlignHandles(local,gripR,gripL);
                        if((local-aligned).sqrMagnitude<1e-9f)break;
                        local=HuntGrip.Pair(aligned,reachR,reachL);
                    }
                }
                sample.SetPositionAndRotation(root.TransformPoint(local),root.rotation);
                var right=stance.Primary.Reach(local+gripR,Vector3.forward);
                var left=stance.SupportHand.Reach(local+gripL,Vector3.forward);
                float gap=gear.CarryBasket(right,left,root.forward);
                if(gear.Kit)RigTravel=Max(RigTravel,gear.SocketTravel);
                BasketGap=Max(BasketGap,Max(gap,Max((right-root.TransformPoint(local+gripR)).magnitude,
                    (left-root.TransformPoint(local+gripL)).magnitude)));
            }
        }

        // Releasing a job returns the sample to the public stack. There is no
        // claimable inventory object on the client, including on a disconnect.
        void OnDelivery()
        {
            if(Book.first==0 && Book.second==0)return;
            for(int i=0;i<2;i++)
            {
                if(Book.Cargo(i)==0)continue;
                var h=S.players[i];
                if(!h.active || h.hp<=0 || !Ahead(h.pos.Flat()) || h.boat)
                {
                    Book.Carry(i,0);
                    if(h.active)g.Notify(i,"roles.recall");
                    continue;
                }
                if(S.fight.duel[i].cut==Cut.Idle)h.stowed=true;
            }
        }

        static int Stack(Hunter h)
        {
            var p=Lane(h.pos.Flat());
            int j=Closest(p.x);
            return (h.pos-Sheaf(j)).sqrMagnitude<2.407f?j:-1;
        }

        static int TradeDesk(Hunter h)
        {
            var p=Lane(h.pos.Flat());
            if(p.y<StallZ+.769f || p.y>StallZ+2.627f)return -1;
            for(int j=0;j<Berths;j++)if(Abs(p.x-Stall(j))<1.677f)return j;
            return -1;
        }

        string WorkTip(Hunter h)
        {
            int j=Stack(h);
            int load=Book.Cargo(g.Local);
            if(j>=0)
            {
                if((Book.sealedAt&(1<<j))!=0)return g.T("roles.empty");
                if(load==j+1)return returnLoad[j];
                if(Book.Cargo(1-g.Local)==j+1)return g.T("roles.teammate");
                if(load>0)return goods[load-1];
                return offer[j];
            }
            int k=TradeDesk(h);
            if(k<0)
            {
                if(load==3 && !h.tide && Abs(Abs(Lane(h.pos.Flat()).x)-9)<2.67f &&
                    Lane(h.pos.Flat()).y>Line)return g.T("roles.fill");
                return null;
            }
            if((Book.sealedAt&(1<<k))!=0)return g.T("roles.sold");
            if(load!=k+1)return seek[k];
            return g.T(k switch
            {
                0=>Valve(Now)>.54f?"roles.open":"roles.wait",
                1=>"roles.feed",
                2=>h.tide?"roles.herb":"roles.wet",
                3=>"roles.cord",
                4=>h.voice==Voice.Bell && h.recorded?"roles.toll":"roles.hear",
                _=>Abs(Balance(Now))<4.87f?"roles.weigh":"roles.tilt"
            });
        }

        bool VisitTrade(int seat)
        {
            var h=S.players[seat];
            int j=Stack(h);
            if(j>=0)
            {
                if((Book.sealedAt&(1<<j))!=0)g.Notify(seat,"roles.file."+j);
                else if(Book.Cargo(seat)==j+1)
                {
                    Book.Carry(seat,0);
                    Attend(seat,Sheaf(j),Chore.Gather);
                    g.Notify(seat,"roles.returned");
                }
                else if(Book.Cargo(seat)>0)g.Notify(seat,"roles.loaded");
                else if(Book.Cargo(1-seat)==j+1)g.Notify(seat,"roles.taken");
                else
                {
                    Book.Visit(j);
                    Book.Carry(seat,j+1);
                    Attend(seat,Sheaf(j),Chore.Gather);
                    g.Notify(seat,pickups[j]);
                    g.Sound("wood",1.57f,.49f);
                }
                return true;
            }
            int k=TradeDesk(h);
            if(k<0)return false;
            if((Book.sealedAt&(1<<k))!=0)
            {
                Book.rounds.Begin(k);
                g.Notify(seat,pay[k]);
                return true;
            }
            if(Book.Cargo(seat)!=k+1)
            {
                g.Notify(seat,Book.Cargo(seat)==0?"roles.fetch":"roles.wrong");
                return true;
            }
            if(k>=2 && k<=4){g.Notify(seat,pickups[k]);return true;}
            if(k==0 && Valve(Now)<.414f || k==5 && Abs(Balance(Now))>6.013f)
            {
                g.Notify(seat,k==0?"roles.later":"roles.even");
                return true;
            }
            Deliver(seat,k);
            return true;
        }

        bool AllowOrder(int seat,int index)
        {
            if(Book.Cargo(seat)!=index+1 || (Book.sealedAt&(1<<index))!=0)return false;
            var h=S.players[seat];
            if(S.wood>HuntState.MaxStock-3 || index==1 && h.supplies==HuntState.MaxStock ||
               S.oreBank>HuntState.MaxStock-1 && (Book.sealedAt|(1<<index))==63)
            {
                g.Notify(seat,"gear.full");return false;
            }
            return true;
        }

        void Deliver(int seat,int index)
        {
            if(!AllowOrder(seat,index))return;
            Book.Carry(seat,0);
            Book.sealedAt|=1<<index;
            Book.rounds.Begin(index);
            if(seat==1)Book.deliveryHands|=1<<index;
            Book.lastOrder=Book.signedAt[index]=Now;
            S.wood+=3;
            var h=S.players[seat];
            if(index==1)h.supplies++;
            if(index==2)
            {
                h.tide=false;h.effect=2;h.runePoint=tools[index].position;h.runeId++;h.cooldown=.56f;
            }
            if(index==3)h.cooldown=.677f;
            if(index==4)g.Wilds.Play(seat);
            if(Book.sealedAt==63)S.oreBank++;
            Attend(seat,tools[index].position,index==3?Chore.Lever:Chore.Signal);
            g.Notify(seat,Book.sealedAt==63?"roles.all":pay[index]);
            g.Sound(index==4?"chime":"drop",.83f+.068f*index);
        }

        internal bool Rune(int seat,HuntInput input)
        {
            if(!(input.cable || input.echo || input.tide))return false;
            if(input.echo && Pipe(seat))return true;
            var h=S.players[seat];
            if(!Ahead(h.pos.Flat()) || h.AtRest || h.boat || h.cooldown>0 || h.rope.hooked || !h.ground ||
                S.fight.duel[seat].cut!=Cut.Idle)return false;
            int k=TradeDesk(h);
            if(k==4 && input.echo)
            {
                if(h.voice==Voice.Bell && h.recorded && Book.Cargo(seat)==5)Deliver(seat,4);
                else
                {
                    g.Wilds.Record(seat,Voice.Bell);
                    g.Notify(seat,"roles.sample");
                    h.cooldown=.68f;
                    g.Sound("chime",1.197f);
                }
                return true;
            }
            if(Book.Cargo(seat)==0 || Book.Cargo(seat)!=k+1)return false;
            if(k==3 && input.cable || k==2 && input.tide)
            {
                if(k==2 && !h.tide)g.Notify(seat,"roles.take.2");
                else Deliver(seat,k);
                return true;
            }
            return false;
        }
    }
}
