using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class Exhibit
    {
        readonly List<string> list=new List<string>();
        readonly Transform stage;
        readonly Camera cam;
        public bool Active=>stage.gameObject.activeSelf;
        public int Index {get;private set;}
        public string Label=>list[Index].Split('/')[1];
        public int Count=>list.Count;
        public string NameAt(int index)=>list[(index+Count)%Count].Split('/')[1];
        public int Triangles{get;private set;}
        public bool Clay{get;private set;}
        public float Turn=28, Tilt=17, Zoom=1;
        public bool Auto=true;
        Transform body, rotor, minute, clock;
        Pose pose;
        float floor;
        Vector3 aim;
        public Exhibit(Transform owner,Camera eye)
        {
            cam=eye;
            stage=Art.Node("Model cabinet",owner);
            stage.position=new Vector3(0,740,0);
            stage.gameObject.SetActive(false);
            void Add(string folder,string names)
            {
                foreach(string key in names.Split(' '))list.Add(folder+"/"+key);
            }
            Add("Architecture","PostOffice Cottage Court Windmill Waterwheel Beacon Conservatory Workshop Pergola");
            Add("Characters","Courier Cat CatSit CatNap Baker Florist Keeper Tern Trout");
            Add("Harbor","Ferry Skiff Dock PaperBoat");
            Add("Scenery","Bench Postbox Lamp Well Fence Pot Posy BridgePost Garland");
            Add("Botany","Cherry CherryB Willow Birch BirchB Fir FirB Bush Nest MossStone Hydrangea Lupine Daisies Meadow Lotus Rush");
            var plinth=new Carving();
            plinth.Tube(new Vector3(0,-.48f,0),Vector3.down*.06f,3.83f,Carving.Color(0x975b36,Carving.Timber),104);
            plinth.Tube(new Vector3(0,-.21f,0),new Vector3(0,-.14f,0),3.89f,Carving.Color(0xc98839,Carving.Brass),104);
            plinth.Tube(Vector3.up*-.145f,Vector3.up*-.028f,3.912f,Carving.Color(0x24525a,9),104);
            plinth.Tube(Vector3.down*.028f,Vector3.up*.0f,3.84f,Carving.Color(0xbfae8d,4),104);
            for(int i=0;i<64;i++)
            {
                float t=i*360f/64;
                float span=360f/64;
                Vector3 a=Vector2.up.Turn(t).Up(0), b=Vector2.up.Turn(t+span).Up(0);
                plinth.Beam(a*3.511f,b*3.511f,.019f,.012f,Carving.Color(0xb4874e,10),.001f);
                plinth.Beam(a*3.31f,b*3.31f,.016f,.01f,Carving.Color(0x885835,10),.001f);
                if(i%4==0)
                {
                    var mid=a*3.414f;
                    plinth.Tube(mid,mid+Vector3.up*.009f,.042f,Carving.Color(0xcd8e38,10),8);
                    Vector3 c=a*(i%8==0?1.985f:2.57f)+Vector3.up*.008f;
                    var side=Vector3.Cross(a,Vector3.up)*.158f;
                    Vector3 o=a*3.31f+Vector3.up*.008f;
                    plinth.Triangle(o,o+side,c,Carving.Color(0xe8cf9d,10));
                    plinth.Triangle(c,o-side,o,Carving.Color(0x815c3e,10));
                }
            }
            for(int i=0;i<96;i++)
            {
                var v=Vector2.up.Turn(i*3.75f);
                plinth.Beam(v.Up(0)*3.85f,v.Up(0)*(i%8==0?3.54f:3.734f),.017f,.006f,Carving.Color(0x7c5a32,10),.002f);
            }
            Art.Surface(stage,plinth.Mesh("Lathe"),Art.Finish("Enamel"));
        }
        public void Show(int index=0)
        {
            stage.gameObject.SetActive(true);
            Index=(index+Count)%Count;
            if(body)Art.Remove(body);
            var file=list[Index];
            body=Art.Node("Turntable",stage);
            Transform item=Art.Model(file,body);
            var renderers=item.GetComponentsInChildren<Renderer>();
            var bounds=renderers[0].bounds;
            foreach(var r in renderers)bounds.Encapsulate(r.bounds);
            Triangles=0;
            foreach(var mf in item.GetComponentsInChildren<MeshFilter>())
                Triangles+=(int)(mf.sharedMesh.GetIndexCount(0)/3);
            float width=Max(bounds.size.x,bounds.size.z);
            float height=bounds.size.y;
            float size=Min(5.98f/width,4.59f/height);
            Vector3 offset=bounds.center-stage.position;
            floor=bounds.min.y-stage.position.y+.11f;
            item.localScale=Vector3.one*size;
            item.localPosition=-new Vector3(offset.x,floor,offset.z)*size;
            aim=stage.position+Vector3.up*Max(.39f,height*size*.472f);
            Turn=26f;
            Tilt=file.Contains("Botany")?13:16;
            Zoom=Clamp(Max(height*size, .64f*width*size)/4.04f,.8f,1.28f);
            pose=file.StartsWith("Characters/")?new Pose(item,Label):null;
            rotor=Art.Find(item,"Sails")??Art.Find(item,"Wheel");
            clock=Art.Find(item,"Hour");
            minute=Art.Find(item,"Minute");
            Auto=true;
        }
        public void ToggleClay()
        {
            Clay=!Clay;
            Shader.SetGlobalFloat("_ModelClay",Clay?1:0);
        }
        public void Close()
        {
            stage.gameObject.SetActive(false);
            Shader.SetGlobalFloat("_ModelClay",0);
            Clay=false;
            cam.clearFlags=CameraClearFlags.Skybox;
        }
        public void Rotate(Vector2 delta)
        {
            Turn-=delta.x*.43f;
            Tilt=Clamp(Tilt-delta.y*.32f,-3,78);
            Auto=false;
        }
        public void Scroll(float value)=>Zoom=Clamp(Zoom*value,.23f,1.64f);
        public void Tick(float t,float dt)
        {
            if(Auto)Turn+=dt*6.2f;
            body.localRotation=Quaternion.Euler(0,Turn,0);
            var offset=Quaternion.Euler(-Tilt,0,0)*Vector3.forward;
            cam.fieldOfView=32;
            cam.clearFlags=CameraClearFlags.SolidColor;
            cam.backgroundColor=new Color(.117f,.257f,.282f);
            float r=10.66f*Zoom;
            cam.transform.position=aim+offset*r;
            cam.transform.LookAt(aim);
            cam.transform.position-=cam.transform.right*(r*.067f);
            if(rotor)rotor.localRotation=Quaternion.Euler(0,0,t*11);
            if(clock)clock.localRotation=Quaternion.Euler(0,0,308);
            if(minute)minute.localRotation=Quaternion.Euler(0,0,49);
            if(pose!=null)
            {
                if(Label.StartsWith("Cat"))pose.Cat(t,dt,0,0,Label=="CatNap");
                else if(Label!="Tern" && Label!="Trout")pose.Person(t,dt,0);
                else if(Label=="Trout")pose.Turn("Tail",0,Sin(t*4)*14);
                else { pose.Turn("WingL",0,0,Sin(t*3)*14);pose.Turn("WingR",0,0,-Sin(t*3)*14); }
            }
        }
    }
}
