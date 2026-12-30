using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    internal enum Repair { Driftwood, Breaker, Rigging, Powder, Barricade, Chimes, Treasury }

    [Serializable]
    public sealed class Salvage
    {
        public int broken,looted,legacy;
        public float falling,fuse;
        public int repaired;
        public bool Valid()=>((broken|looted|legacy)&~127)==0 && (looted&~broken)==0 &&
            (looted&48)==0 && (broken&32)==0 && (legacy&broken)==0 &&
            falling>=0 && falling<=.72f && (falling==0 || Gone(Repair.Rigging) && !Taken(Repair.Rigging)) &&
            fuse>=0 && fuse<=1.85f && (fuse==0 || !Gone(Repair.Powder)) && repaired>=0;
        internal bool Gone(Repair k)=>(broken&(1<<(int)k))!=0;
        internal bool Taken(Repair k)=>(looted&(1<<(int)k))!=0;
        internal bool Omitted(Repair k)=>(legacy&(1<<(int)k))!=0;
    }

    internal sealed partial class HuntWilds
    {
        readonly HuntGame g;
        Salvage S=>g.State.salvage;
        readonly Worksite[] sites=new Worksite[7];

        sealed class Worksite
        {
            public Repair type;
            public Transform origin,cover,cargo,lid,detail;
            public Collider target;
            public float radius,lift;
            public Vector3 At=>origin.position;
            public bool wood=>type!=Repair.Breaker && type!=Repair.Treasury;
            public Vector3 Pickup=>type==Repair.Breaker?At-origin.forward*.97f:At;
        }

        public HuntWilds(HuntGame game)
        {
            g=game;
            Place(Repair.Driftwood,-12.18f,15.36f,22,.78f);
            Place(Repair.Breaker,-15,-15.34f,0,2.31f);
            Place(Repair.Rigging,16,-15.23f,-12,2.1f);
            Place(Repair.Powder,-2,-19.55f,0,1.23f);
            Place(Repair.Barricade,-13.56f,-8,0,1.31f);
            Place(Repair.Chimes,13.4f,.61f,-90,.71f);
            Place(Repair.Treasury,-7.9f,-15.75f,180,1.53f);
            Apply();
        }

        // A pre-existing workshop or an occupied bed always has priority over new scenery.
        public void ProtectLegacy()
        {
            foreach(var s in sites)
            {
                foreach(var w in g.State.tide.works)
                    if(w.Distance(s.At.Flat())<s.radius)S.legacy|=1<<(int)s.type;
                foreach(var player in g.State.players)
                    if((s.At-player.pos).sqrMagnitude<(s.radius+.3f)*(s.radius+.3f))S.legacy|=1<<(int)s.type;
            }
        }

        public bool Reserved(Wharf plan)
        {
            foreach(var site in sites)
                if(!S.Omitted(site.type) && plan.Distance(site.At.Flat())<site.radius)return true;
            return false;
        }

        internal bool Wood(Collider c)
        {
            foreach(var site in sites)if(c.transform.IsChildOf(site.origin))return site.wood;
            return false;
        }

        internal void Touch(Collider collider,int seat,int weapon,Cut cut,Engraving rune)
        {
            if(!g.Host)return;
            foreach(var s in sites)
            {
                if(s.target!=collider || S.Gone(s.type) || S.Omitted(s.type))continue;
                switch(s.type)
                {
                    case Repair.Breaker:
                        if(weapon==Heavy || cut==Cut.Crush && !Missile(weapon))Break(s);
                        break;
                    case Repair.Rigging:
                        if(weapon==Bow)Break(s);
                        break;
                    case Repair.Powder:
                        if(rune==Engraving.Ember && S.fuse<=0)S.fuse=1.85f;
                        break;
                    case Repair.Driftwood:Break(s);break;
                }
                return;
            }
        }

        internal void ImpactWall(Collider collider)
        {
            if(!g.Host)return;
            foreach(var s in sites)
                if(s.target==collider && !S.Omitted(s.type) &&
                   (s.type==Repair.Barricade || s.type==Repair.Breaker))Break(s);
        }

        internal void Ignite(int seat,Vector3 at,float reach)
        {
            var s=sites[(int)Repair.Powder];
            if(S.Gone(s.type) || S.Omitted(s.type) || S.fuse>0 || (s.At-at).sqrMagnitude>reach*reach)return;
            if(!g.Combat.Covered(at+Vector3.up*.84f,s.At+Vector3.up*.77f,s.origin))S.fuse=1.85f;
        }

        void Break(Worksite s)
        {
            if(S.Gone(s.type))return;
            S.broken|=1<<(int)s.type;
            if(s.type==Repair.Rigging)S.falling=.72f;
            s.cover.gameObject.SetActive(false);
        }

        public void Step(float dt)
        {
            if(S.fuse>0)
            {
                S.fuse=Max(0,S.fuse-dt);
                if(S.fuse<=0)Break(sites[(int)Repair.Powder]);
            }
            S.falling=Max(0,S.falling-dt);
        }

        Worksite Nearest(Hunter h)
        {
            if(h.pos.y>6 || h.boat)return null;
            Worksite result=null;
            float best=2.06f*2.06f;
            foreach(var s in sites)
            {
                if(S.Omitted(s.type) || S.Taken(s.type))continue;
                var point=S.Gone(s.type)?s.Pickup:s.At;
                var dist=(point-h.pos).sqrMagnitude;
                if(dist<best){best=dist;result=s;}
            }
            return result;
        }

        public bool Use(int seat)
        {
            var h=g.State.players[seat];
            var site=Nearest(h);
            if(site==null)return g.Combat.RingIn(seat);
            var k=site.type;
            if(k==Repair.Chimes){Record(seat,Voice.Glass);return true;}
            if(!S.Gone(k) || k==Repair.Rigging && S.falling>0)
            {
                g.Notify(seat,Hint(k));
                return true;
            }
            if(k==Repair.Barricade)
            {
                if(g.State.wood<2){g.Notify(seat,"works.cost");return true;}
                foreach(var p in g.State.players)
                    if(p.active && (p.pos-site.At).sqrMagnitude<2.1f){g.Notify(seat,"wild.stand");return true;}
                foreach(var e in g.State.fight.enemies)
                    if(e.hp>0 && (e.pos-site.At).sqrMagnitude<2.8f){g.Notify(seat,"wild.stand");return true;}
                g.State.wood-=2;
                h.Act(Chore.Hammer);
                S.broken&=~(1<<(int)k);
                S.repaired++;
                g.Notify(seat,"wild.mended");
                site.cover.gameObject.SetActive(true);
                return true;
            }
            if(g.Combat.Covered(h.pos+Vector3.up*.84f,site.Pickup+Vector3.up*.4f,site.origin))return false;
            S.looted|=1<<(int)k;
            h.Act(Chore.Gather);
            if(k==Repair.Driftwood || k==Repair.Rigging)
                g.State.wood=Min(HuntState.MaxStock,g.State.wood+(k==Repair.Rigging?9:5));
            if(k==Repair.Rigging)h.supplies=Min(HuntState.MaxStock,h.supplies+2);
            if(k==Repair.Breaker || k==Repair.Powder)h.ore=Min(HuntState.MaxStock,h.ore+3);
            if(k==Repair.Treasury)g.State.oreBank=Min(HuntState.MaxStock,g.State.oreBank+5);
            g.Notify(seat,"wild.find."+(int)k);
            g.Sound("paper");
            return true;
        }

        string Hint(Repair k)
        {
            if(k==Repair.Powder && S.fuse>0)return "wild.burn";
            if(k==Repair.Rigging && S.falling>0)return "wild.fall";
            if(S.Gone(k))return k==Repair.Barricade?"wild.mend":"wild.take";
            return "wild.hint."+(int)k;
        }
    }
}
