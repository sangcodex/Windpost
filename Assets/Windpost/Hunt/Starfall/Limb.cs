using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed class Limb
    {
        readonly Transform arm,fore,wrist,palm,leg,knee,foot,skirt,driver,shin,boot,upper,lower,hand,root;
        readonly float sign;
        readonly Transform chest,roll;
        readonly Vector3 baseShoulder;
        readonly Transform[] fingers=new Transform[8];
        public float SocketTravel=>Vector3.Distance(baseShoulder,arm.localPosition);
        public float HandAngle=>Vector3.Angle(wrist.position-fore.position,palm.position-wrist.position);
        public float AnkleHeight=>root.InverseTransformPoint(foot.position).y;
        public Limb(Dictionary<string,Transform> bones,Pose pose,string side,float s)
        {
            root=pose.root;
            chest=bones["Chest"];
            bones.TryGetValue("ForearmRoll"+side,out roll);
            sign=s;
            arm=bones["UpperArm"+side];fore=bones["LowerArm"+side];
            wrist=bones["Hand"+side];palm=bones["Weapon_"+side];
            baseShoulder=arm.localPosition;
            leg=bones["UpperLeg"+side];knee=bones["LowerLeg"+side];foot=bones["Foot"+side];
            skirt=bones["Skirt"+side];
            driver=pose.Joint("Leg"+side);shin=pose.Joint("Knee"+side);boot=pose.Joint("Foot"+side);
            upper=pose.Joint("Arm"+side);lower=pose.Joint("Elbow"+side);hand=pose.Joint("Hand"+side);
            for(int i=0;i<4;i++)
            {
                fingers[i*2]=bones["Finger"+side+i];
                fingers[i*2+1]=bones["Tip"+side+i];
            }
        }

        static void Solve(Transform a,Transform b,Transform c,Vector3 target,Vector3 pole,Vector3 grip=default)
        {
            var span=target-a.position;
            var axis=span.normalized;
            float p=(b.position-a.position).magnitude,q=(c.position-b.position).magnitude;
            float d=Clamp(span.magnitude,Abs(p-q)+.0001f,p+q-.0001f);
            float along=(p*p+d*d-q*q)/(2*d);
            var side=Vector3.ProjectOnPlane(pole,axis);
            if(side.sqrMagnitude<.000001f)side=Vector3.ProjectOnPlane(a.right,axis);
            if(side.sqrMagnitude<.000001f)side=Vector3.ProjectOnPlane(a.up,axis);
            side.Normalize();
            float radius=Sqrt(Max(0,p*p-along*along));
            if(grip.sqrMagnitude>0)
            {
                // Move the elbow around the two-bone solution circle, leaving the grip fixed.
                var toward=grip.normalized;
                var away=Vector3.ProjectOnPlane(-toward,axis);
                float spanAlong=(d-along)*Vector3.Dot(axis,toward);
                float radiusAcross=radius*away.magnitude;
                if(radiusAcross>.00001f)
                {
                    float limit=(q*Cos(72*Deg2Rad)-spanAlong)/radiusAcross;
                    float arc=Acos(Clamp(limit,-1,1))*Rad2Deg;
                    float turn=Vector3.SignedAngle(side,away,axis);
                    if(Abs(turn)>arc)side=Quaternion.AngleAxis(turn-Sign(turn)*arc,axis)*side;
                }
            }
            var elbow=axis*along+side*radius;
            a.rotation=Quaternion.FromToRotation(b.position-a.position,elbow)*a.rotation;
            b.rotation=Quaternion.FromToRotation(c.position-b.position,target-b.position)*b.rotation;
        }

        public void Leg(bool planted,float power)
        {
            leg.localRotation=driver.localRotation;
            knee.localRotation=shin.localRotation;
            foot.localRotation=boot.localRotation;
            if(planted)
            {
                var target=root.InverseTransformPoint(boot.position);
                target.y=Max(.081f,target.y-.015f);
                target.x+=sign*(.016f+.038f*power);
                target.z-=sign*.064f*power;
                Solve(leg,knee,foot,root.TransformPoint(target),root.forward+root.right*(sign*.21f));
                foot.rotation=Quaternion.Slerp(boot.rotation,root.rotation,power*.64f);
            }
            skirt.localRotation=Quaternion.Slerp(Quaternion.identity,leg.localRotation,.62f)*
                Quaternion.Euler(5+power*11,0,sign*(3+power*4));
        }

        public void Free(bool inherit)
        {
            arm.localPosition=baseShoulder;
            if(roll)roll.localRotation=Quaternion.identity;
            if(!inherit)return;
            arm.localRotation=upper.localRotation;
            fore.localRotation=lower.localRotation;
            wrist.localRotation=hand.localRotation;
        }

        public void Settle(Transform model,float amount,bool seated,float ledge=0)
        {
            var ankle=model.InverseTransformPoint(foot.position);
            float neutral=Abs(leg.localPosition.x)+.033f;
            ankle.x=sign*(neutral+(seated?.022f:.054f)*amount);
            ankle.y=.101f+ledge*amount/model.lossyScale.y;
            ankle.z=seated?.394f*amount:0;
            Solve(leg,knee,foot,model.TransformPoint(ankle),model.forward+model.right*(sign*.18f));
            foot.rotation=model.rotation;
            skirt.localRotation=Quaternion.Slerp(Quaternion.identity,leg.localRotation,.78f);
        }

        public void Recline(float weight,float support)
        {
            // The longer shins need a smaller bend to keep the heel on the bedding.
            var ankle=foot.position;
            ankle.y=Lerp(ankle.y,support,weight);
            var flat=foot.rotation;
            Solve(leg,knee,foot,ankle,root.forward+root.right*(sign*.132f));
            foot.rotation=flat;
            skirt.localRotation=Quaternion.Slerp(skirt.localRotation,leg.localRotation,.69f*weight);

            // Fold the wrists across the ribs while leaving room for shoulder plates.
            var target=root.TransformPoint(sign*.128f,.937f+sign*.052f,.158f);
            var rest=Vector3.Lerp(wrist.position,target,weight);
            Solve(arm,fore,wrist,rest,root.right*(sign*.68f)-root.up*.84f-root.forward*.22f);
            var across=-sign*root.right-root.up*.23f-root.forward*.13f;
            var curl=Quaternion.FromToRotation(palm.position-wrist.position,across);
            wrist.rotation=Quaternion.Slerp(wrist.rotation,curl*wrist.rotation,weight);
            if(roll)roll.localRotation=Quaternion.Slerp(Quaternion.identity,wrist.localRotation,.47f);
        }

        public void Weave(float raise,float release,float beat)
        {
            Free(true);
            var start=wrist.position;
            var toward=Vector3.Lerp(new Vector3(.28f,.998f,.244f),new Vector3(.186f,1.126f,.456f),release);
            toward.y+=.018f*Sin(beat*3.3f);
            Solve(arm,fore,wrist,Vector3.Lerp(start,root.TransformPoint(toward),raise),
                root.right*.83f-root.up*1.3f-root.forward*.26f);
            // Roll the palm from facing the star to facing the target, then fan the fingers.
            var normal=Vector3.Slerp(root.up,root.forward,release);
            var point=Vector3.Slerp(root.forward,-root.up,release);
            point=Quaternion.AngleAxis(145*release,normal)*point;
            var turn=Quaternion.LookRotation(Vector3.Cross(normal,point),-point);
            wrist.rotation=Quaternion.Slerp(wrist.rotation,turn,raise);
            var finger=palm.position-wrist.position;
            var forearm=wrist.position-fore.position;
            var relaxed=Vector3.RotateTowards(forearm.normalized,finger.normalized,72*Deg2Rad,0);
            wrist.rotation=Quaternion.FromToRotation(finger,relaxed)*wrist.rotation;
            for(int i=0;i<4;i++)
            {
                float spread=(i-1.5f)*8;
                float curl=raise*(.82f+.18f*release-.06f*i+.043f*Sin(beat*5-i*.65f));
                fingers[2*i].localRotation=Quaternion.Euler(spread*raise,0,73*curl);
                fingers[2*i+1].localRotation=Quaternion.Euler(0,0,76*curl);
            }
        }

        Vector3 Socket(Vector3 point,Vector3 axis,out Quaternion rotation)
        {
            arm.localPosition=baseShoulder;
            var up=Vector3.ProjectOnPlane(arm.position-point,axis);
            if(up.sqrMagnitude<.0001f)up=Vector3.ProjectOnPlane(root.forward,axis);
            if(up.sqrMagnitude<.0001f)up=root.up;
            rotation=Quaternion.LookRotation(axis,up);
            return point-rotation*(palm.localPosition*wrist.lossyScale.x);
        }

        float Reach=>(fore.position-arm.position).magnitude+(wrist.position-fore.position).magnitude-.002f;

        // Project the carried object, not the clavicle. Both fingers and
        // elbow follow the shared rigid object after both sides converge.
        internal Vector3 Shortfall(Vector3 handle,Vector3 axis)
        {
            var wristAt=Socket(handle,axis,out _);
            var span=wristAt-arm.position;
            return Vector3.ClampMagnitude(span,Reach-.004f)-span;
        }

        public Vector3 Lean(Transform spine,Vector3 point,Vector3 axis)
        {
            var ray=Socket(point,axis,out _)-arm.position;
            float need=ray.magnitude-Reach-.008f;
            if(need<=0)return Vector3.zero;
            // Share excess reach with the rib cage before moving the clavicle.
            var lever=Vector3.Cross(arm.position-spine.position,ray.normalized);
            return lever*(need/(lever.sqrMagnitude+.0016f));
        }

        public float Hold(Vector3 point,Vector3 axis)
        {
            arm.localRotation=fore.localRotation=Quaternion.identity;
            foreach(var finger in fingers)finger.localRotation=Quaternion.identity;
            var target=Socket(point,axis,out var rotation);
            var ray=target-arm.position;
            float correction=ray.magnitude-Reach;
            if(correction>0)arm.position+=ray.normalized*correction;
            var pole=root.right*sign-root.up*1.3f-root.forward*.48f;
            float across=InverseLerp(.167f,-.064f,chest.InverseTransformPoint(target).x*sign);
            pole=Vector3.Lerp(pole,chest.right*sign*.72f-chest.up*.74f+chest.forward*1.29f,across);
            Solve(arm,fore,wrist,target,pole,point-target);
            wrist.rotation=rotation;
            if(roll)roll.localRotation=Quaternion.Slerp(Quaternion.identity,wrist.localRotation,.57f);
            return Vector3.Distance(palm.position,point);
        }
    }
}
