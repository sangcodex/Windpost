using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class Pose
    {
        public readonly Transform root;
        internal Expedition expedition;
        readonly Dictionary<string, Transform> joints = new Dictionary<string,Transform>();
        readonly Vector3 origin;
        readonly float phase;
        readonly string name;
        readonly List<(MeshFilter target,Mesh close,Mesh far)> surfaces=new List<(MeshFilter,Mesh,Mesh)>();
        Camera eye;
        bool distant;
        string costume;
        float stride, swing;

        public Pose(Transform root,string label,float offset=0,bool character=true)
        {
            this.root=root;
            name=label;
            phase=offset;
            foreach(Transform bone in root.GetComponentsInChildren<Transform>(true))
                joints[bone.name]=bone;
            if(joints.TryGetValue("Body",out var hips))origin=hips.localPosition;
            if(!character)return;
            var lower=Resources.Load<GameObject>("Models/Characters/"+label+"_Far");
            if(lower)
            {
                foreach(var part in lower.GetComponentsInChildren<MeshFilter>(true))
                {
                    if(!joints.TryGetValue(part.name,out var original))continue;
                    if(original.TryGetComponent<MeshFilter>(out var target))
                        surfaces.Add((target,target.sharedMesh,part.sharedMesh));
                }
            }
        }

        // Mesh pairs are validated before the current costume changes. Child attachments stay put.
        internal void Dress(string key)
        {
            if(costume==key)return;
            var nearRig=Art.Prefab(key);
            var farRig=Art.Prefab(key+"_Far");
            var close=nearRig.GetComponentsInChildren<MeshFilter>(true);
            var far=farRig.GetComponentsInChildren<MeshFilter>(true);
            if(close.Length!=far.Length || surfaces.Count!=0 && surfaces.Count!=close.Length)
                throw new System.IO.InvalidDataException("Costume rig mismatch "+key);
            var variants=new Dictionary<string,Mesh>(far.Length);
            // A mesh baked directly onto the root inherits the filename.
            // The attachment points below it keep their own names.
            foreach(var filter in far)
                variants.Add(filter.gameObject==farRig?nearRig.name:filter.name,filter.sharedMesh);
            var next=new (MeshFilter target,Mesh close,Mesh far)[close.Length];
            for(int i=0;i<close.Length;i++)
            {
                var part=close[i];
                if(!variants.TryGetValue(part.name,out var lod) || !joints.TryGetValue(part.name,out var joint) ||
                    !joint.TryGetComponent<MeshFilter>(out var target))
                    throw new System.IO.InvalidDataException("Missing costume part "+key+" / "+part.name);
                next[i]=(target,part.sharedMesh,lod);
            }
            surfaces.Clear();
            surfaces.AddRange(next);
            foreach(var part in surfaces)part.target.sharedMesh=distant?part.far:part.close;
            costume=key;
        }

        public static Pose Spawn(string key,Transform parent,float offset=0)
        {
            return new Pose(Art.Model("Characters/"+key,parent),key,offset);
        }

        public void Turn(string joint,float x,float y=0,float z=0)
        {
            if(joints.TryGetValue(joint,out var bone))bone.localRotation=Quaternion.Euler(x,y,z);
        }

        public void Detail(float threshold)
        {
            if(surfaces.Count==0)return;
            if(!eye)eye=Camera.main;
            if(!eye)return;
            float limit=threshold*(distant?.91f:1.06f);
            bool next=(root.position-eye.transform.position).sqrMagnitude>limit*limit;
            if(next==distant)return;
            distant=next;
            foreach(var part in surfaces)part.target.sharedMesh=distant?part.far:part.close;
        }

        public Transform Joint(string key)=>joints.TryGetValue(key,out var t)?t:null;

        public void Stroke(Vector3 contact,float amount)
        {
            Transform shoulder=joints["ArmR"],elbow=joints["ElbowR"],hand=joints["HandR"];
            Vector3 offset=contact-shoulder.position;
            Vector3 direction=offset.normalized;
            float upper=Vector3.Distance(shoulder.position,elbow.position);
            float fore=Vector3.Distance(elbow.position,hand.position);
            float span=Clamp(offset.magnitude-.049f,Abs(upper-fore)+.004f,upper+fore-.002f);
            float projection=(upper*upper-fore*fore+span*span)/(2*span);
            Vector3 bend=Vector3.ProjectOnPlane(-root.right-Vector3.up*.43f,direction).normalized;
            Vector3 socket=shoulder.position+projection*direction+bend*Sqrt(Max(0,upper*upper-projection*projection));
            Vector3 wrist=shoulder.position+direction*span;
            Quaternion arm=Quaternion.FromToRotation(elbow.position-shoulder.position,socket-shoulder.position);
            shoulder.rotation=Quaternion.Slerp(shoulder.rotation,arm*shoulder.rotation,amount);
            Quaternion forearm=Quaternion.FromToRotation(hand.position-elbow.position,wrist-elbow.position);
            elbow.rotation=Quaternion.Slerp(elbow.rotation,forearm*elbow.rotation,amount);
            var palm=Quaternion.FromToRotation(-hand.up,(contact-hand.position).normalized);
            hand.rotation=Quaternion.Slerp(hand.rotation,palm*hand.rotation,amount*.87f);
        }

        void Blink(float t)
        {
            if(!joints.TryGetValue("Blink",out var eyes))return;
            float v=Abs(Repeat(t+phase,4.15f)-2.56f);
            eyes.localScale=new Vector3(1,Lerp(.055f,1,Clamp01(v/.089f)),1);
        }

        internal void PreviewStride(float t,float speed,float cycle)
        {
            stride=cycle*PI*2;
            swing=Clamp01(speed/1.08f);
            Person(t,0,speed);
        }

        public void Person(float t,float dt,float speed,float seated=0,float pet=0,bool airborne=false,bool wave=false)
        {
            Detail(19f);
            t+=phase;
            Blink(t);
            float run=Clamp01((speed-2.9f)*.45f);
            stride+=dt*Lerp(5.52f,14.2f,Clamp01(speed/5.25f));
            swing=MoveTowards(swing,Clamp01(speed/1.08f),dt*7);
            float moving=swing*(1-seated)*(1-pet);
            float sin=Sin(stride), left=sin*moving, right=-left;
            float breath=Sin(t*2.7f);
            float bob=Abs(sin)*moving*(.008f+.061f*run);
            if(joints.TryGetValue("Body",out var body))
            {
                float bend=.024f*pet+.126f*pet*pet;
                body.localPosition=origin+new Vector3(left*.024f,bob+breath*.008f*(1-pet)-.021f*seated-bend,0);
                body.localRotation=Quaternion.Euler(0,6*left+7*pet,-2.6f*left);
            }
            Turn("Spine",2+run*9+pet*32.5f-seated*7,-13*left+pet*7,left*3+pet*4);
            Turn("Head",breath*2+11*pet-run*5+2*seated,4*left+Sin(t*.74f)*4,2*Sin(t*1.47f)-pet*6);
            Turn("Scarf",Sin(t*4)*6+moving*18,10*Sin(t*2.3f)+left*7,Sin(t*7)*5);
            Turn("Bag",moving*Cos(stride)*7,-left*6,4*right);
            float thighL=left*(25+run*6)-5*moving-84*seated-57*pet-(airborne?17:0);
            float thighR=right*(25+run*6)-5*moving-84*seated-33*pet+(airborne?11:0);
            Turn("LegL",thighL,0,3*seated);
            Turn("LegR",thighR,0,-3*seated);
            Turn("CoatL",thighL*.82f);
            Turn("CoatR",thighR*.82f);
            float kneeL=Max(0,-Cos(stride))*moving*(26+23*run)+79*seated+78*pet+(airborne?37:0);
            float kneeR=Max(0,Cos(stride))*moving*(26+23*run)+79*seated+85.35f*pet+(airborne?35:0);
            Turn("KneeL",kneeL);
            Turn("KneeR",kneeR);
            float floor=Lerp(.56f,1,pet);
            Turn("FootL",-floor*(kneeL+thighL));
            Turn("FootR",-floor*(kneeR+thighR));
            Turn("ArmL",-left*(name=="Baker"?9:21)-23*seated-9*pet,0,2+3*moving);
            Turn("ArmR",-right*(name=="Florist"?9:21)-23*seated-86*pet,0,-2-3*moving+pet*9);
            Turn("HandR",0);
            Turn("HandL",0);
            Turn("ElbowL",-5-15*run-15*seated-23*pet);
            Turn("ElbowR",-5-15*run-15*seated-15*pet);
            if(wave)
            {
                Turn("ArmL",-50,0,65);
                Turn("ElbowL",-43,15,54+Sin(t*8)*17);
            }
        }

        public void Cat(float t,float dt,float speed,float love,bool sleep=false)
        {
            Detail(14.5f);
            Blink(t);
            swing=MoveTowards(swing,Clamp01(speed*1.15f),dt*9);
            stride+=dt*(8.3f+speed*2.21f);
            float a=Sin(stride)*swing;
            float b=Cos(stride)*swing;
            float low=sleep?.22f:1;
            if(joints.TryGetValue("Body",out var body))
            {
                body.localPosition=origin+Vector3.up*(Abs(a)*.016f+Sin(t*3.45f)*.004f);
                body.localRotation=Quaternion.Euler(b*3,0,a*3);
            }
            Turn("ForeL",a*27);
            Turn("ForeR",-a*27);
            Turn("HindL",-a*29);
            Turn("HindR",a*29);
            Turn("WristL",Max(0,b)*28); Turn("WristR",Max(0,-b)*28);
            Turn("HockL",-Max(0,b)*29); Turn("HockR",-Max(0,-b)*29);
            Turn("Head",low*(Sin(t*2.5f)*4-love*17),low*(7*Sin(t*1.4f)+love*14*Sin(t*6)),Sin(t*5)*love*9);
            Turn("EarL",-love*11,0,7*Pow(Max(0,Sin(t*2.73f)),12));
            Turn("EarR",-love*9,0,-7*Pow(Max(0,Sin(t*2.73f-.52f)),12));
            Turn("Bell",b*19,0,-a*11);
            Turn("Tail",Sin(t*2.7f)*7,-11+18*Sin(t*1.71f),Sin(t*2)*14);
            Turn("Tip",Cos(t*2.91f)*12,Sin(t*3.42f)*18,0);
            if(love>0 && joints.TryGetValue("Blink",out var eyes))eyes.localScale=new Vector3(1,Lerp(1,.088f,love),1);
        }
    }

    public sealed class Shadow
    {
        public readonly Transform plane;
        public Shadow(Transform parent,float width,float length)
        {
            var mesh=new Mesh { name="Contact" };
            mesh.vertices=new[]{new Vector3(-width,0,-length),new Vector3(-width,0,length),new Vector3(width,0,length),new Vector3(width,0,-length)};
            mesh.uv=new[]{Vector2.zero,Vector2.up,Vector2.one,Vector2.right};
            mesh.triangles=new[]{0,1,2,0,2,3};
            plane=Art.Surface(parent,mesh,Art.Finish("Contact"),false);
            plane.gameObject.layer=8;
        }

        public void Follow(Vector3 pos,Field field,float yaw=0,float air=0,bool inside=false)
        {
            var at=pos.Flat();
            float h=inside?pos.y:field.Height(at);
            Vector3 n=Vector3.up;
            if(!inside)
            {
                float x=field.Height(at-Vector2.right*.26f)-field.Height(at+Vector2.right*.26f);
                float z=field.Height(at-Vector2.up*.26f)-field.Height(at+Vector2.up*.26f);
                n=new Vector3(x,.52f,z).normalized;
            }
            plane.position=at.Up(h+.036f);
            plane.rotation=Quaternion.FromToRotation(Vector3.up,n)*Quaternion.Euler(0,yaw,0);
            plane.localScale=Vector3.one*Clamp01(1f-air*.55f);
        }
    }
}
