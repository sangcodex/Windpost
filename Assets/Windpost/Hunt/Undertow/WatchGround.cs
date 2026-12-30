using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.NightWatch;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        readonly List<Wharf> nearWatch=new List<Wharf>(8);
        TideState chart;
        int chartRevision;
        bool freeAnchors;
        NightWatch Watch=>Fight.watch;
        Vector3 Plinth=>game.World.field.Place(Lamp);

        // The lime ridge ends at the signal fire to the east and the keep wall to the south.
        internal static bool OnRidge(Vector2 p)=>p.x>=-10.72f && p.x<=-3.31f && p.y>=-26.32f && p.y<=-17.43f &&
            (p-new Vector2(-2,-19.55f)).sqrMagnitude>3.8f;

        bool ClearOfHomes(Vector2 p,float margin)
        {
            // Clients receive replacement world snapshots. Do not depend on the
            // host's revision cache for prompts or aiming on the other seat.
            var plans=game.Host?nearWatch:game.State.tide.works;
            foreach(var plan in plans)
                if(plan.Distance(p)<margin)return false;
            return true;
        }

        bool HarborSpace(Vector2 p,float margin)=>ClearOfHomes(p,margin) &&
            (p-game.State.tide.boat).sqrMagnitude>9;

        bool ChartClear()
        {
            var tide=game.State.tide;
            if(tide!=chart || chartRevision!=tide.revision)
            {
                chart=tide;
                chartRevision=chart.revision;
                nearWatch.Clear();
                foreach(var plan in tide.works)
                    if(plan.Distance(Lamp)<12)nearWatch.Add(plan);
                freeAnchors=ClearOfHomes(Lamp,1.76f);
                for(int k=First;k<=Last;k++)freeAnchors&=ClearOfHomes(Foes[k].home.Flat(),1.04f);
                for(int k=First;k<=Last;k++)routes[k]=default;
            }
            if(!freeAnchors)return false;
            for(int k=First;k<=Last;k++)
            {
                if(!HarborSpace(Foes[k].home.Flat(),1.04f))return false;
                if(Watch.Visible(k) && !HarborSpace(Fight.enemies[k].pos.Flat(),.79f))return false;
            }
            return true;
        }

        bool CanKeep(Hunter h)
        {
            if(!Able(h) || !OnRidge(h.pos.Flat()))return false;
            var delta=h.pos.y-game.World.field.Height(h.pos.Flat());
            return delta>=-.32f && delta<2.27f && HarborSpace(h.pos.Flat(),1.14f);
        }

        // Damage, focus, lures, ripostes, spells and chain lightning share the same opt-in.
        bool CanMeet(int k,Hunter h)
        {
            if(!Visitor(k))return true;
            if(!Watch.Playing || Watch.Singer!=k || !Watch.Joined(h==Players[0]?0:1))return false;
            return CanKeep(h);
        }

        bool PatrolGround(int k,Vector2 at,out Vector3 p)
        {
            p=default;
            float gap=.28f+Range(k);
            if(!OnRidge(at) || !HarborSpace(at,.83f) || (at-Lamp).sqrMagnitude<gap*gap)return false;
            var profile=Foes[k];
            float y=game.World.field.Ground(at);
            float sea=game.Tides.Level(at);
            float depth=sea-y;
            if(profile.kind==Fauna.Warden && depth>.17f || depth>.68f)return false;
            p=at.Up(profile.kind==Fauna.Claw?Max(y,sea-.07f):profile.kind==Fauna.Veil?Max(y,sea):y);
            return true;
        }

        bool PatrolLane(int k,Vector3 from,Vector3 to)
        {
            if(!OnRidge(to.Flat()) || !HarborSpace(to.Flat(),.83f))return false;
            var length=(to-from).magnitude;
            var previous=from;
            // A cast above a low walkway is not proof that the ground below it is open.
            for(float d=.32f;d<length-.01f;d+=.32f)
            {
                var sample=Vector3.Lerp(from,to,d/length);
                if(!PatrolGround(k,sample.Flat(),out var p) || Abs(p.y-previous.y)>.38f)return false;
                previous=p;
            }
            return Abs(previous.y-to.y)<=.43f;
        }

        Vector3 VisitorStep(int k,QuayEnemy e,Vector3 delta)
        {
            // Clamp only inward travel. Keep sliding around a second hunter or a resting animal.
            var at=e.pos.Flat();
            var moved=delta.Flat();
            void StopAt(Vector3 neighbor,float space)
            {
                Vector2 separation=at-neighbor.Flat();
                if(separation.sqrMagnitude>2.89f || separation.sqrMagnitude<.00001f)return;
                float d=separation.magnitude;
                var normal=separation/d;
                float depth=Vector2.Dot(moved,normal)+Max(0,d-space);
                if(depth<0)moved-=normal*depth;
            }
            foreach(var h in Players)
                if(h.active && !h.boat && Abs(h.pos.y-e.pos.y)<1.51f)
                    StopAt(h.pos,Range(k)+(k==8?.105f:.163f));
            if(!Watch.Awake)
                for(int n=First;n<=Last;n++)
                    if(k!=n)StopAt(Fight.enemies[n].pos,Range(k)+Range(n));
            return moved.Up(0);
        }

        void ClearVisitor(int seat,Vector3 position,ref Vector3 delta)
        {
            if(!Watch.open)return;
            var bank=(position.Flat()-Lamp);
            if(bank.sqrMagnitude<1.44f && bank.sqrMagnitude>.0001f && Abs(Plinth.y-position.y)<1.09f)
            {
                var away=bank.normalized.Up(0);
                float inward=Vector3.Dot(delta,away)+Max(0,bank.magnitude-.54f);
                if(inward<0)delta-=away*inward;
            }
            if(!Watch.Playing || !Watch.Joined(seat))return;
            int k=Watch.Singer;
            var e=Fight.enemies[k];
            var offset=(position-e.pos).Flat();
            float distance=offset.magnitude;
            float clearance=Range(k)+.19f;
            if(e.hp<=0 || distance<.0001f || distance>clearance+delta.magnitude || Abs(position.y-e.pos.y)>1.49f)return;
            var outward=offset.Up(0)/distance;
            float overlap=Vector3.Dot(delta,outward)+Max(0,distance-clearance);
            if(overlap<0)delta-=outward*overlap;
        }
    }
}
