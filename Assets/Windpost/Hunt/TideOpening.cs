using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    // A set of six bronze leading marks above a single, uncharted track.
    // Its local sea datum follows the same tide as the skiff and the ferry.
    public sealed partial class HuntGame
    {
        Transform seaSet,yawl;
        Material lightPath;
        readonly Transform[] terns=new Transform[5];
        float divided,current;
        static readonly int voyageId=Shader.PropertyToID("_Voyage");
        internal bool OpeningRain=>atSea && seaLight==3;
        float OpeningHour=>seaLight switch
        {
            1=>17.67f,2=>21.4f,3=>9.14f,_=>Lerp(5.47f,6.99f,Field.Smooth(0,4.72f,seaTime))
        };

        void PrepareLeadingLights()
        {
            seaSet=Art.Node("The seventh reflection",Root);
            lightPath=new Material(Resources.Load<Shader>("Tidebound/Beacon"));
            var vertices=new List<Vector3>();
            var uv=new List<Vector2>();
            var marks=new List<Vector2>();
            var order=new List<int>();
            void Plane(Vector3 p,Vector3 right,Vector3 forward,int n,int kind)
            {
                int k=vertices.Count;
                vertices.Add(p-right);vertices.Add(p+right);vertices.Add(p+right+forward);vertices.Add(p-right+forward);
                uv.Add(Vector2.zero);uv.Add(Vector2.right);uv.Add(Vector2.one);uv.Add(Vector2.up);
                for(int j=0;j<4;j++)marks.Add(new Vector2(n,kind));
                order.AddRange(new[]{k,k+1,k+2,k,k+2,k+3});
            }
            var c=new Carving();
            for(int n=0;n<6;n++)
            {
                int row=n/2;
                float side=n%2==0?-1:1;
                var basePoint=V(7.5f+side*(1.81f+row*1.83f),0,35-row*3.34f);
                var crown=basePoint+Vector3.up*(1.91f+row*.42f);
                c.Tube(basePoint-Vector3.up*2,basePoint+Vector3.up*.34f,.46f,Slate,12);
                c.Tube(basePoint,crown,.177f,Tar);
                for(int j=0;j<3;j++)
                    c.Tube(crown-Vector3.up*(.44f+j*.39f),crown-Vector3.up*(.37f+j*.39f),.205f,BrassEdge);
                c.Tube(crown-Vector3.up*.24f,crown-Vector3.up*.16f,.333f,Iron);
                c.Tube(crown+Vector3.up*.19f,crown+Vector3.up*.25f,.356f,BrassEdge);
                c.Tube(crown+Vector3.up*.25f,crown+Vector3.up*.49f,.059f,BrassEdge);
                c.Tube(crown-Vector3.up*.16f,crown+Vector3.up*.19f,.162f,Glass);
                Plane(crown+V(0,-1.63f,.205f),Vector3.right*1.63f,Vector3.up*3.26f,n,0);
                Plane(basePoint+V(0,.09f,.12f),Vector3.right*1.38f,Vector3.forward*6.2f,n,1);
            }
            Bake(c,seaSet,"Pilot posts");
            Plane(V(7.5f,.109f,24.1f),Vector3.right*5.24f,Vector3.forward*23,0,2);
            var patch=new Mesh{name="Sundog"};
            patch.SetVertices(vertices);patch.SetUVs(0,uv);patch.SetUVs(1,marks);patch.SetTriangles(order,0);
            Art.Surface(seaSet,patch,lightPath,false).gameObject.layer=4;
            yawl=Art.Model("Seafolk/LanternYawl",seaSet);
            for(int i=0;i<terns.Length;i++)
            {
                var bird=new Carving();
                for(int sign=-1;sign<=1;sign+=2)
                {
                    var tip=V(sign*.51f,.113f,-.21f);
                    var joint=V(sign*.216f,.15f,.074f);
                    bird.Triangle(Vector3.zero,joint,tip,Ivory);
                    bird.Triangle(tip,joint,Vector3.zero,Slate);
                    bird.Triangle(Vector3.zero,tip,Vector3.back*.146f,Slate);
                    bird.Triangle(Vector3.back*.146f,tip,Vector3.zero,Ivory);
                }
                terns[i]=Bake(bird,seaSet,"Arctic tern",false);
            }
        }

        void OpeningLens()
        {
            if(!seaSet)PrepareLeadingLights();
            if(!seaSet.gameObject.activeSelf)seaSet.gameObject.SetActive(true);
            float t=seaTime;
            float drift=ReducedMotion?0:t;
            float rise=Field.Smooth(1.03f,4.83f,t);
            float push=1-Pow(1-Clamp01(t/6),2);
            float sea=Tides.Ocean;
            seaSet.localPosition=Vector3.up*sea;
            float portrait=Clamp01((1.47f-Eye.aspect)*1.17f);
            Vector3 dock=V(8.2f+Sin(drift*.137f)*.51f,sea+5.88f+.09f*Sin(drift*.47f),51.35f+Cos(drift*.155f)*.51f);
            Vector3 from=V(8.1f,sea+.45f,62);
            Vector3 place=V(Lerp(from.x,dock.x,push),Lerp(from.y,dock.y,rise),Lerp(from.z,dock.z,push));
            float onward=Field.Smooth(0,.38f,departure);
            place+=V(0,-.81f,-5.9f)*onward;
            var aim=V(Lerp(11.87f,4.3f,portrait)+Sin(drift*.08f)*.64f,5.44f,3.1f);
            var centre=Quaternion.LookRotation(aim-place);
            Eye.fieldOfView=Lerp(50,39,push)+portrait*13;
            Eye.transform.SetPositionAndRotation(place,Quaternion.Slerp(Quaternion.Euler(30,180,0),centre,Field.Smooth(.21f,3.78f,t)));
            yawl.localPosition=V(-.65f,.026f+.051f*Sin(drift*1.43f),35.5f+.23f*Sin(drift*.46f));
            yawl.localRotation=Quaternion.Euler(1.06f*Sin(drift),42+3*Sin(drift*.32f),2.21f*Sin(1.3f*drift));
            for(int i=0;i<terns.Length;i++)
            {
                float a=drift*.103f+i*.071f-.67f;
                terns[i].localPosition=V(8+Sin(a)*29,11+i*.48f+.85f*Sin(a*7+i),Cos(a)*15+6+i);
                terns[i].localRotation=Quaternion.Euler(7,98+a*Rad2Deg,14*Sin(a*5+i));
                terns[i].localScale=V(1,1+.86f*Sin(6*drift+i),1);
            }
            float response=ReducedMotion?1:.16f;
            divided=Lerp(divided,menuIndex==2?1:0,response);
            float home=voyages[book.Slot].world?.players[0].pos.x??0;
            current=Lerp(current,menuIndex==0?Clamp((7.8f-home)*.1f,-1,1):menuIndex==1?-.61f:0,response);
            lightPath.SetVector(voyageId,new Vector4(t,divided,current,onward));
        }

        void ReleaseOpening()
        {
            if(lightPath)Object.Destroy(lightPath);
        }
    }
}
