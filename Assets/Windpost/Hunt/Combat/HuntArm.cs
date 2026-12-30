using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed class HuntArm
    {
        readonly Transform shoulder,elbow,hand,body;
        readonly HuntGlove glove;
        readonly float a,b,sign;
        readonly Vector3 offset;

        public HuntArm(Pose pose,bool right)
        {
            string suffix=right?"R":"L";
            body=pose.root;
            shoulder=pose.Joint("Arm"+suffix);
            elbow=pose.Joint("Elbow"+suffix);
            hand=pose.Joint("Hand"+suffix);
            if(pose.Joint("Digit"+suffix+"0"))glove=new HuntGlove(pose,suffix);
            a=elbow.localPosition.magnitude;
            b=hand.localPosition.magnitude;
            sign=right?-1:1;
            offset=HuntGrip.Palm(right);
        }

        public Vector3 Center=>hand.TransformPoint(offset);
        public Vector3 Shoulder=>body.InverseTransformPoint(shoulder.position);
        public void Relax(float amount=.26f)=>glove?.Close(amount);

        public Vector3 Reach(Vector3 target,Vector3 axis,bool pinch=false,float weight=1,float twist=0)
        {
            glove?.Close(Lerp(.24f,1,weight),pinch);
            var wrist=body.rotation*HuntGrip.Wrist(axis);
            if(twist!=0)wrist*=Quaternion.AngleAxis(twist,Vector3.forward);
            return Solve(body.TransformPoint(target),wrist,weight,1);
        }

        // Blend the hand's path in space, then solve the two links. Blending
        // shoulder and elbow separately can send the hand through the bow.
        internal void Guide(Vector3 target,Vector3 axis,float amount)
        {
            var at=Vector3.Lerp(Center,body.TransformPoint(target),amount);
            var rotation=Quaternion.Slerp(hand.rotation,body.rotation*HuntGrip.Wrist(axis),amount);
            Solve(at,rotation,1,amount);
        }

        // Pole points outwards and backwards, keeping the elbow clear of the belt.
        Vector3 Solve(Vector3 at,Quaternion wrist,float weight,float poleWeight)
        {
            var upper=shoulder.localRotation;
            var lower=elbow.localRotation;
            var rest=hand.localRotation;
            var diff=at-wrist*offset-shoulder.position;
            float length=Clamp(diff.magnitude,Abs(a-b)+.003f,a+b-.002f);
            var dir=diff.sqrMagnitude<.000001f?-body.up:diff.normalized;
            float along=(a*a-b*b+length*length)/(2*length);
            var pole=body.right*sign-body.up*.83f-body.forward*.43f;
            var bend=Vector3.ProjectOnPlane(pole,dir);
            if(bend.sqrMagnitude<.00001f)bend=Vector3.ProjectOnPlane(-body.forward,dir);
            if(poleWeight<1)
            {
                var origin=Vector3.ProjectOnPlane(elbow.position-shoulder.position,dir);
                if(origin.sqrMagnitude>.00001f)bend=Vector3.Slerp(origin.normalized,bend.normalized,poleWeight);
            }
            var socket=dir*along+bend.normalized*Sqrt(Max(0,a*a-along*along));
            shoulder.rotation=Quaternion.FromToRotation(elbow.position-shoulder.position,socket)*shoulder.rotation;
            elbow.rotation=Quaternion.FromToRotation(hand.position-elbow.position,
                shoulder.position+dir*length-elbow.position)*elbow.rotation;
            hand.rotation=wrist;
            if(weight<1)
            {
                shoulder.localRotation=Quaternion.Slerp(upper,shoulder.localRotation,weight);
                elbow.localRotation=Quaternion.Slerp(lower,elbow.localRotation,weight);
                hand.localRotation=Quaternion.Slerp(rest,hand.localRotation,weight);
            }
            return Center;
        }
    }
}
