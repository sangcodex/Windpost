using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // One spring per world. Repeated impacts add velocity at the existing
    // displacement, so a second wrist cannot snap the post back upright.
    [Serializable]
    public struct PracticeSpring
    {
        public Vector2 lean,velocity;
        internal bool Valid=>lean.sqrMagnitude<17*17 && velocity.sqrMagnitude<340*340;
        internal static Vector3 Fulcrum=>Vector3.up*.408f;
        internal static Vector3 Handle=>new Vector3(0,.545f,.26f);
        internal Quaternion Body=>Quaternion.Euler(lean.y,lean.x*.48f,-lean.x);
        internal Quaternion Shield=>Quaternion.Euler(lean.y*.69f,-lean.x*.87f,-lean.x*.43f);

        // Joint 2 belongs to the training shield. Construction sockets use
        // 0 and 1 on a positive mounting id, so neither path can take the other.
        internal const int ShieldSocket=2;

        void Mount(QuayEnemy rack,out Vector3 at,out Quaternion rotation)
        {
            var torso=Quaternion.Euler(0,rack.yaw,0)*Body;
            at=rack.pos+Fulcrum+torso*Handle;
            rotation=torso*Shield;
        }

        internal Vector3 Bullseye(QuayEnemy rack)
        {
            Mount(rack,out var at,out var rotation);
            return at+rotation*Vector3.forward*.145f;
        }

        internal void Lodge(QuayEnemy rack,Dart arrow)
        {
            Mount(rack,out var at,out var rotation);
            var inverse=Quaternion.Inverse(rotation);
            var surface=inverse*(arrow.pos-at);
            if(surface.z<-.07f || surface.z>.23f ||
               surface.x*surface.x+surface.y*surface.y>.374f*.374f)return;
            Vector3 shaft=inverse*arrow.velocity.normalized;
            arrow.joint=ShieldSocket;
            arrow.stuck=1.53f;
            arrow.shaft=shaft;
            arrow.stud=surface+shaft*.118f;
        }

        internal void Carry(QuayEnemy rack,Dart arrow)
        {
            Mount(rack,out var at,out var rotation);
            arrow.pos=at+rotation*arrow.stud;
            arrow.velocity=rotation*arrow.shaft;
        }

        internal void Strike(Vector2 push,float force)
        {
            if(push.sqrMagnitude<.001f)push=Vector2.down;
            velocity=Vector2.ClampMagnitude(velocity+push.normalized*Lerp(114,278,force/72),336);
        }

        // Closed form for a damped oscillator. The rack's foot never moves.
        internal void Step(float dt)
        {
            if(velocity.sqrMagnitude+lean.sqrMagnitude<.0004f)
            {
                lean=velocity=default;
                return;
            }
            const float Drag=5.47f,Frequency=14.4f;
            float damp=Exp(-Drag*dt),c=Cos(Frequency*dt),s=Sin(Frequency*dt);
            var speed=(velocity+lean*Drag)/Frequency;
            var swing=(lean*c+speed*s)*damp;
            velocity=Vector2.ClampMagnitude((speed*c-lean*s)*(Frequency*damp)-swing*Drag,336);
            lean=Vector2.ClampMagnitude(swing,16);
        }
    }
}
