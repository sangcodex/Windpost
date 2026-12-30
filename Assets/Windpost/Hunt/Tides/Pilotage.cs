using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        float DeckLevel=>Level(Boat)+Max(0,-BoatDepth);
        float creak;
        public Vector2 YawlVelocity=>Vector2.up.Turn(State.heading)*State.knots;
        internal int Hull=>State.hull;
        internal Vector3 Prow=>skiff?bowPin.position:default;
        internal bool Moored=>Docked && State.belayed && Mooring(2.94f);

        void Sail(float dt,HuntInput[] inputs)
        {
            State.fishing=Max(0,State.fishing-dt);
            State.impact=Max(0,State.impact-dt);
            State.exchange=Max(0,State.exchange-dt);
            Tow(dt);
            if(!Docked)return;
            CheckCrew();
            if(State.pilot<0)return;
            int i=State.pilot;
            var helm=inputs[i];
            if(helm.share)RepairKeel(i);
            if(helm.switchWeapon)
            {
                Exchange();
                if(State.pilot!=i)helm=default;
            }
            if(helm.jump || helm.block)
            {
                if(!State.belayed || helm.jump)
                    game.Notify(i,Mooring(2.94f)?"ship.slung":"ship.dropped");
                State.belayed=true;
                State.knots=State.steering=0;
            }
            else if(helm.move.sqrMagnitude>.01f)State.belayed=false;
            if(!State.belayed)
            {
                if(helm.stroll)WarpAlongside(helm.move,dt);
                else Scull(helm.move,dt);
            }
            float rate=Clamp01(Abs(State.knots)/4+Abs(State.steering)*.002f);
            State.stroke=Repeat(State.stroke+dt*(3.1f+2.63f*rate),PI*2);
            BoardPoint(State.pilot);
            BoardPoint(State.passenger);
        }

        // Drawing against an oarlock moves sideways without swinging the bow.
        void WarpAlongside(Vector2 direction,float dt)
        {
            State.steering=0;
            State.knots=MoveTowards(State.knots,0,dt*19);
            Vector2 impulse=direction*1.19f+YawlVelocity+Current(Boat)*.21f+Leeway(Boat);
            if(!Push(impulse*dt,0))State.knots=0;
        }

        Vector2 LockGuide(Vector2 oar)
        {
            if(oar.sqrMagnitude<.095f)return default;
            Wharf w=Nearest(Boat,4.3f,Works.Gate);
            if(w==null || !Passage(w) || Abs(Vector2.Dot(oar.normalized,w.Forward))<.947f)return default;
            Vector2 rel=w.at-Boat;
            float side=Vector2.Dot(rel,w.Axis);
            // Only trim small alignment errors in an already open fairway.
            if(Abs(side)>1.16f || Vector2.Dot(rel,oar.normalized)<-1.73f)return default;
            float pull=Clamp01((4.5f-Abs(Vector2.Dot(rel,w.Forward)))*.69f);
            return w.Axis*(Clamp(side*2.8f,-.86f,.86f)*pull);
        }

        void Scull(Vector2 direction,float dt)
        {
            float speed=direction.magnitude;
            float turn=0;
            float cruising=0;
            if(speed>.05f)
            {
                float want=Atan2(direction.x,direction.y)*Rad2Deg;
                turn=DeltaAngle(State.heading,want);
                // Pull both oars back for a stern-first return through a narrow lock.
                bool reverse=Abs(turn)>122;
                if(reverse)turn=DeltaAngle(State.heading,want+180);
                float power=reverse?-3.42f:4.42f;
                cruising=power*speed*Clamp01(1.22f-Abs(turn)*.009f)*(.58f+State.hull*.0042f);
            }
            float desired=Clamp(turn*8,-201,201);
            State.steering=MoveTowards(State.steering,desired,dt*1030);
            float yaw=Clamp(State.steering*dt,Min(0,turn),Max(0,turn));
            State.knots=MoveTowards(State.knots,cruising,dt*(speed>.05f?8.6f:11.6f));
            if(Abs(turn)>52 && Abs(State.knots)<.45f)State.knots=0;
            Vector2 oar=Vector2.up.Turn(State.heading+yaw*.62f)*State.knots;
            var displacement=(oar+LockGuide(oar)+Current(Boat)*.48f+Leeway(Boat))*dt;
            float before=State.heading;
            bool advanced=Push(displacement,yaw);
            if(Abs(DeltaAngle(before,State.heading))<.001f)State.steering=0;
            if(advanced || displacement.sqrMagnitude<.0000001f)return;
            if(Abs(State.knots)>2.05f && State.impact<=0)
            {
                State.impact=1.52f;
                State.hull=Max(0,State.hull-CeilToInt(Abs(State.knots)*1.6f));
                game.Notify(State.pilot,"ship.bump");
                game.Sound("wood",.61f);
            }
            else if(game.State.time>=creak)
            {
                creak=game.State.time+2.61f;
                game.Notify(State.pilot,Aground || Terrain.Ground(Boat+oar.normalized*1.7f)>Level(Boat)-.29f?
                    "ship.shallows":"ship.impeded");
            }
            State.knots=0;
        }
    }
}
