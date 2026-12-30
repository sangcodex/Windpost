using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Windpost
{
    public sealed class Models
    {
        readonly Dictionary<int,Transform> objects=new Dictionary<int,Transform>();
        readonly Dictionary<int,int> signatures=new Dictionary<int,int>();
        readonly Dictionary<int,Light> lamps=new Dictionary<int,Light>();
        readonly MaterialPropertyBlock properties=new MaterialPropertyBlock();
        readonly List<Transform> moving=new List<Transform>();
        readonly List<Transform> smoke=new List<Transform>();
        readonly List<int> stale=new List<int>();
        readonly Transform parent;
        public IReadOnlyDictionary<int,Transform> Objects=>objects;
        public readonly List<(Transform node,float t)> growth=new List<(Transform,float)>();
        public static readonly Color[] glaze={
            Color.white,new Color32(67,125,129,255),new Color32(161,60,46,255),
            new Color32(83,108,143,255),new Color32(186,120,48,255),new Color32(115,84,94,255)
        };

        public Models(Transform parent) { this.parent=Art.Node("Gardens",parent); }
        public Transform Get(int id)=>objects.TryGetValue(id,out var t)?t:null;

        public static string PathFor(Kind k,int variant)
        {
            string label=k.ToString();
            if (k.House() || k==Kind.Waterwheel) return "Architecture/"+label;
            if (k==Kind.Dock)return "Harbor/Dock";
            if (k.Botanical())
            {
                if(k==Kind.RockA)label=variant%3==2?"RockC":variant%3==1?"RockB":"RockA";
                if((k==Kind.Fir || k==Kind.Birch || k==Kind.Cherry) && variant%2==1)label+="B";
                return "Botany/"+label;
            }
            return k==Kind.Pot && variant%2==1?"Scenery/Posy":"Scenery/"+label;
        }

        static Transform Plant(string path,Kind kind,Transform owner,bool preview)
        {
            if(preview)return Art.Model(path+"_Mid",owner);
            var t=Art.Node(kind.ToString(),owner);
            var group=t.gameObject.AddComponent<LODGroup>();
            bool web=Application.platform==RuntimePlatform.WebGLPlayer;
            List<LOD> levels=new List<LOD>();
            void Add(string suffix,float height)
            {
                var item=Art.Model(path+suffix,t);
                var renderers=item.GetComponentsInChildren<Renderer>();
                if(suffix=="_Far" && !kind.Tree())
                    foreach(var renderer in renderers)renderer.shadowCastingMode=ShadowCastingMode.Off;
                levels.Add(new LOD(height,renderers));
            }
            if(!web)Add("",kind.Tree()?.43f:.187f);
            Add("_Mid",kind.Tree()?.146f:.067f);
            Add("_Far",.002f);
            group.SetLODs(levels.ToArray());
            group.RecalculateBounds();
            return t;
        }

        public Transform Create(Lot o,bool preview)
        {
            string path=PathFor(o.kind,o.variant);
            var node=Art.Node(o.kind+" "+o.id,parent);
            var model=o.kind.Botanical()?Plant(path,o.kind,node,preview):Art.Model(path,node);
            var ratio=o.Scale;
            if(o.kind.House())
            {
                var main=o.MainSize;
                Vector2 factor=main/o.kind.Extent();
                float h=Mathf.Clamp(Mathf.Sqrt(factor.x*factor.y),.83f,1.225f);
                model.localScale=new Vector3(factor.x,h,factor.y);
                model.localPosition=o.MainOffset.Up(0);
                if(!preview)
                {
                    var far=Art.Model(path+"_Far",node);
                    far.localScale=model.localScale;
                    far.localPosition=model.localPosition;
                    var lod=node.gameObject.AddComponent<LODGroup>();
                    lod.SetLODs(new[]{
                        new LOD(Application.platform==RuntimePlatform.WebGLPlayer?.43f:.29f, model.GetComponentsInChildren<Renderer>()),
                        new LOD(.001f,far.GetComponentsInChildren<Renderer>())
                    });
                    lod.RecalculateBounds();
                }
                if(o.HasWing)
                {
                    string name=o.kind==Kind.Cottage?"Conservatory":"Workshop";
                    var annex=Art.Model("Architecture/"+name,node);
                    float native=name=="Conservatory"?2.7f:3.1f;
                    annex.localScale=new Vector3((o.SideSpace+.175f)/native,Mathf.Min(1.16f,h),Mathf.Clamp(main.y/4.38f,.83f,1.22f));
                    annex.localPosition=new Vector3((-o.size.x+o.SideSpace+.175f)*.5f,0,o.MainOffset.y+main.y*.04f);
                }
                if(o.HasPorch)
                {
                    var terrace=Art.Model("Architecture/Pergola",node);
                    terrace.localPosition=new Vector3(o.MainOffset.x,0,-o.size.y*.5f+o.BackSpace*.5f);
                    terrace.localRotation=Quaternion.Euler(0,180,0);
                    terrace.localScale=new Vector3(Mathf.Clamp(main.x/5.65f,.8f,1.44f),1,o.BackSpace/2.5f);
                }
            }
            else model.localScale=new Vector3(ratio.x,(ratio.x+ratio.y)*.5f,ratio.y);
            node.localPosition=o.at.Up(o.altitude);
            node.localRotation=Quaternion.Euler(0,o.yaw,0);
            if(!preview) Colliders(node,o);
            if(o.dye!=0) Recolor(node,o.dye);
            return node;
        }

        public void Recolor(Transform obj,int dye,bool ghost=false,bool legal=true)
        {
            properties.Clear();
            Color color=glaze[Math.Abs(dye)%glaze.Length].linear;
            properties.SetVector("_Pigment",new Vector4(color.r,color.g,color.b,dye==0?0:1));
            if(ghost)
                properties.SetVector("_Ghost",legal?new Vector4(.14f,1f,.74f,.51f):new Vector4(1,.064f,.032f,1));
            foreach(var r in obj.GetComponentsInChildren<Renderer>()) r.SetPropertyBlock(properties);
        }

        static void Colliders(Transform node,Lot o)
        {
            if(o.kind.Soft())return;
            void Box(float x,float z,float w,float d,float height,float off=-.32f)
            {
                var box=node.gameObject.AddComponent<BoxCollider>();
                box.center=new Vector3(x,(height+off)*.5f,z);
                box.size=new Vector3(w,height-off,d);
            }
            if(o.kind==Kind.Court)
            {
                var s=o.MainSize/o.kind.Extent();
                var c=o.MainOffset;
                Box(c.x,c.y-1.3f*s.y,s.x*7,s.y*3.4f,5.93f);
                Box(c.x+2*s.x,c.y+1.7f*s.y,s.x*3,s.y*2.6f,5.2f);
                Box(c.x-1.5f*s.x,c.y+.72f*s.y,s.x*3.4f,s.y*.68f,3.3f);
            }
            else if(o.kind==Kind.Windmill)
            {
                var cap=node.gameObject.AddComponent<CapsuleCollider>();
                cap.radius=Mathf.Max(o.MainSize.x,o.MainSize.y)*.5f;
                cap.height=8.65f;
                cap.center=o.MainOffset.Up(2.65f);
            }
            else if(o.kind.House())
            {
                Box(o.MainOffset.x,o.MainOffset.y,o.MainSize.x,o.MainSize.y,5.85f);
                if(o.kind==Kind.PostOffice)
                    Box(o.MainOffset.x,o.MainOffset.y,o.MainSize.x*.74f,o.MainSize.y*.57f,8f);
            }
            else if(o.kind==Kind.Dock)
            {
                Box(0,0,o.size.x,o.size.y,.015f,-.24f);
                for(int i=-1;i<=1;i+=2)Box(i*1.265f,0,.17f,6.04f,.85f,.02f);
            }
            else
            {
                float height=o.kind.Tree()?3.53f:o.kind==Kind.Lamp?2.83f:o.kind==Kind.Bench?.82f:
                    o.kind==Kind.Waterwheel?3.93f:o.kind==Kind.Well?2.4f:o.kind==Kind.Postbox?1.54f:.96f;
                Box(0,0,o.size.x,o.size.y,height);
                if(o.kind==Kind.Bench)Box(0,-.315f,o.size.x,.109f,1.165f,.6f);
            }
            if(o.HasWing)Box((-o.size.x+o.SideSpace)*.5f,o.MainOffset.y,o.SideSpace,o.MainSize.y*.9f,3.12f);
            if(o.HasPorch)Box(o.MainOffset.x,-o.size.y*.5f+o.BackSpace*.5f,o.MainSize.x*.86f,o.BackSpace,2.4f);
            node.gameObject.AddComponent<LotId>().number=o.id;
        }

        public void Sync(Town town,Field grid,int pulse)
        {
            moving.Clear();
            smoke.Clear();
            var seen=new HashSet<int>();
            foreach(Lot o in town.map.lots)
            {
                if(o.kind!=Kind.Dock && o.kind!=Kind.Waterwheel && o.altitude<.062f)continue;
                if(o.kind.Soft() && (grid.OnPath(o.at) || grid.interior[Field.Index(o.at)]))continue;
                seen.Add(o.id);
                int code=HashCode.Combine(o.kind,o.size,o.variant,o.dye);
                if(!signatures.TryGetValue(o.id,out int old) || old!=code || !objects[o.id])
                {
                    Remove(o.id);
                    var root=Create(o,false);
                    objects[o.id]=root;
                    signatures[o.id]=code;
                    if(o.kind.House() || o.kind==Kind.Lamp || o.kind==Kind.Dock)
                    {
                        var point=Art.Node("Warm light",root);
                        Transform marker=Art.Find(root,o.kind.House()?"Door":"Lens");
                        point.position=marker?marker.position:root.position;
                        if(o.kind.House())point.localPosition+=new Vector3(0,2.05f,1.12f);
                        var warm=point.gameObject.AddComponent<Light>();
                        warm.color=new Color(1,.592f,.237f);
                        warm.type=LightType.Point;
                        warm.range=o.kind.House()?6.6f:5.85f;
                        warm.shadows=LightShadows.None;
                        warm.enabled=false;
                        lamps[o.id]=warm;
                    }
                }
                var obj=objects[o.id];
                obj.localPosition=o.at.Up(o.altitude);
                obj.localRotation=Quaternion.Euler(0,o.yaw,0);
                if(pulse==o.id) growth.Add((obj,0));
                if(o.kind.House() || o.kind==Kind.Waterwheel)
                {
                    foreach(var t in obj.GetComponentsInChildren<Transform>())
                    {
                        switch(t.name)
                        {
                            case "Smoke":if(!t.parent.name.EndsWith("_Far"))smoke.Add(t);break;
                            case "Sails": case "Vane": case "Hour": case "Minute": case "Bell": case "Wheel":
                                moving.Add(t);break;
                        }
                    }
                }
            }
            stale.Clear();
            foreach(int id in objects.Keys)if(!seen.Contains(id))stale.Add(id);
            for(int i=0;i<stale.Count;i++)Remove(stale[i]);
        }

        void Remove(int id)
        {
            if(objects.TryGetValue(id,out var obj))Art.Remove(obj);
            objects.Remove(id);
            signatures.Remove(id);
            lamps.Remove(id);
        }

        public void Update(float dt,float time,float hour,float night)
        {
            for(int j=growth.Count-1;j>=0;j--)
            {
                var (obj,t)=growth[j];
                if(!obj){growth.RemoveAt(j);continue;}
                t=Mathf.Min(1,t+dt*2.5f);
                float h=1f+Mathf.Pow(t-1,3)*2.42f+Mathf.Pow(t-1,2)*1.42f;
                obj.localScale=new Vector3(.76f+.24f*h,.072f+.928f*h,.76f+.24f*h);
                if(t==1)growth.RemoveAt(j);
                else growth[j]=(obj,t);
            }
            bool lit=night>.076f;
            foreach(var lamp in lamps.Values)
            {
                lamp.enabled=lit;
                if(lit)lamp.intensity=night*(3.76f+.096f*Mathf.Sin(time*5.2f+lamp.transform.position.x));
            }
            foreach(var t in moving)
            {
                if(!t)continue;
                float roll=0, yaw=0;
                switch(t.name)
                {
                    case "Sails":roll=time*19.4f+Mathf.Sin(time*.71f)*6;break;
                    case "Wheel":roll=-time*11.6f;break;
                    case "Vane":yaw=Mathf.Sin(time*.32f)*26+Mathf.Sin(time*1.3f)*4;break;
                    case "Hour":roll=hour*30;break;
                    case "Minute":roll=hour*360;break;
                    case "Bell":roll=Mathf.Sin(time*4.3f)*Mathf.Pow(1-Mathf.Repeat(hour,1),35)*19;break;
                }
                t.localRotation=Quaternion.Euler(0,yaw,roll);
            }
        }

        public IReadOnlyList<Transform> Chimneys=>smoke;
    }

    public sealed class LotId : MonoBehaviour
    {
        public int number;
    }
}
