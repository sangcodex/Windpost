using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        // Both sides of the wall use these openings, in metres from the hall floor.
        const float LongWindow=2.99f,WingWindow=7.22f;
        const int Ramparts=9;
        readonly List<Bounds> panes=new List<Bounds>(16);
        readonly Plane[] frustum=new Plane[6];
        Material stained;
        Camera sight;
        RenderTexture view;
        Transform outside;
        internal bool Seaward=>sight && sight.enabled && !inbound;
        internal Vector3 Projection=>sight.transform.position;
        internal int Width=>view?view.width:0;
        internal bool AtWindow(Hunter h,out Vector3 pane,out float direction)
        {
            pane=default;direction=0;
            if(h.pos.y<Origin.y-.17f || h.hp<=0 || h.AtRest || h.boat || !h.ground)return false;
            Vector3 p=h.pos-Origin;
            if(Abs(p.z)<6.957f || Abs(p.z)>8.86f || Abs(p.x)>8.86f)return false;
            bool upper=Abs(p.y-4)<.28f,front=p.z>0;
            bool tall=!upper && front && Abs(Abs(p.x)-LongWindow)<.97f;
            bool rose=upper && !front && Abs(p.x)<1.23f;
            if(!tall && !rose && Abs(Abs(p.x)-WingWindow)>1.13f)return false;
            if(!upper && Abs(p.y)>.25f)return false;
            float x=rose?0:Sign(p.x)*(tall?LongWindow:WingWindow);
            float shift=Clamp((p.x-x)*.29f,-.12f,.12f);
            pane=Origin+V(x+(p.x<x?-.318f:.318f)+shift,
                upper?(rose?5.67f:5.753f):tall?1.382f:1.449f,Sign(p.z)*8.506f);
            direction=front?0:180;
            return true;
        }

        internal void DrawQuay(int level)
        {
            if(!Seaward)return;
            if(level>0)g.World.flora.Draw(sight,0,g.World.town.season);
            g.World.hills.Draw(sight);
        }

        static Transform Fit(string key,Transform host,Vector3 at,float yaw=0,float scale=1)
        {
            var part=Art.Model(key,host);
            part.localPosition=at;
            if(yaw!=0)part.localRotation=Quaternion.Euler(0,yaw,0);
            if(scale!=1)part.localScale=Vector3.one*scale;
            return part;
        }

        void Elevation(Carving c,Carving lenses,int face,bool outer)
        {
            float z=(outer?8.66f:9.06f)*face,outerEdge=outer?11.2f:11.25f;
            float depth=outer?.48f:.42f,baseY=outer?-.45f:0,cap=outer?8.1f:8.8f;
            float frameZ=(outer?8.916f:8.79f)*face;
            bool harbour=face>0;
            float center=harbour?1.64f:1.375f;

            void Wall(float x,float y,float width,float top)
            {
                if(width<.02f || top-y<.02f)return;
                c.Ashlar(V(x,y,z),width,top-y,depth);
            }
            void Opening(float x,float sill,float wid,float height)
            {
                var at=V(x,sill,frameZ);
                Fitting(c,lenses,at,wid,height,face,outer);
            }
            if(harbour)
            {
                // The timber doors sit in the arch. Leave the crown in stone.
                Wall(0,3.13f,center*2,cap);
            }
            else
            {
                Wall(0,baseY,center*2,4.56f);
                Opening(0,4.56f,2.75f,2.37f);
                Wall(0,6.93f,center*2,cap);
            }
            for(int s=-1;s<=1;s+=2)
            {
                void Strip(float left,float right)=>Wall(s*(left+right)*.5f,baseY,right-left,cap);
                if(harbour)
                {
                    Strip(center,LongWindow-.74f);
                    Wall(s*LongWindow,baseY,1.48f,.91f);
                    Opening(s*LongWindow,.91f,1.48f,4.9f);
                    Wall(s*LongWindow,5.81f,1.48f,cap);
                    Strip(LongWindow+.74f,WingWindow-.695f);
                }
                else Strip(center,WingWindow-.695f);
                Wall(s*WingWindow,baseY,1.39f,1.18f);
                Opening(s*WingWindow,1.18f,1.39f,1.65f);
                Wall(s*WingWindow,2.83f,1.39f,4.93f);
                Opening(s*WingWindow,4.93f,1.39f,1.9f);
                Wall(s*WingWindow,6.83f,1.39f,cap);
                Strip(WingWindow+.695f,outerEdge);
            }
        }

        void Fitting(Carving c,Carving lenses,Vector3 p,float width,float height,int face,bool outer)
        {
            float radius=width*.5f;
            bool tall=height>3;
            bool rose=width>2f;
            float lift=rose?.87f:.598f;
            float rim=radius-.052f;
            float spring=height-lift;
            float front=outer?face:-face;
            Vector3 U(float x,float y,float d=0)=>p+V(x,y,d*front);
            void Glaze(Vector3 a,Vector3 b,Vector3 d,Vector3 f,Color32 hue)
            {
                (outer?c:lenses).Quad(a,b,d,f,outer?Glass:hue);
            }
            var clear=Carving.Color(0xfff4de,12);
            var green=Carving.Color(0x5dbab7,12);
            var honey=Carving.Color(0xfbb34f,12);
            c.Block(U(0,-.005f),width+.36f,.158f,.449f,Limestone);
            c.Block(U(0,-.148f),width+.078f,.15f,.272f,Slate);
            Glaze(U(-radius,.035f),U(radius,.035f),U(radius,spring),U(-radius,spring),clear);
            if(!outer)panes.Add(new Bounds(Origin+U(0,height*.5f),V(width+.02f,height+.02f,.17f)));
            foreach(int hand in new[]{-1,1})
            {
                c.Block(U(hand*radius,spring*.5f),.124f,spring+.1f,.276f,Oak);
                c.Block(U(hand*rim,spring*.5f,.06f),.036f,spring,.055f,BrassEdge);
                c.Block(U(hand*(radius+.07f),spring),.33f,.17f,.348f,Limestone);
                c.Block(U(hand*(radius+.049f),.168f),.279f,.3f,.312f,Limestone);
                // Lime fillet behind the crown to close the rectangular cut in the masonry.
                for(int i=0;i<8;i++)
                {
                    float a=PI*i/16,b=PI*(i+1)/16;
                    Vector3 Point(float angle,float d)=>U(hand*radius*Cos(angle),spring+lift*Sin(angle),d);
                    var x=Point(a,-.081f);
                    var y=Point(b,-.081f);
                    c.Quad(x,y,V(y.x,p.y+height+.011f,y.z),V(x.x,p.y+height+.011f,x.z),Mortar);
                    x=Point(a,0);y=Point(b,0);
                    var tint=i==2 || i==4 || i==7?honey:green;
                    (outer?c:lenses).Triangle(U(0,spring),x,y,outer?(i%3==0?Gilt:Glass):tint);
                    var m=Point((a+b)*.5f,0)-U(0,spring);
                    c.Beam(x,y,.27f,.175f,i==7?BrassEdge:Limestone,.014f,m);
                    if(i%2==0 && i>0)c.Tube(U(0,spring,.056f),Point(a,.056f),.024f,BrassEdge,6);
                }
            }
            int bays=rose?4:2;
            for(int n=1;n<bays;n++)c.Block(U(-radius+n*width/bays,spring*.5f,.029f),.058f,spring,.127f,Oak);
            int courses=tall?6:rose?3:2;
            for(int row=1;row<=courses;row++)
                c.Block(U(0,row*spring/courses,.039f),width,row==courses?.079f:.039f,.103f,row==courses?BrassEdge:Oak);
            if(outer)return;
            // A border of blown coppered glass. The central panes keep the view clear.
            for(int s=-1;s<=1;s+=2)
            {
                float x1=s*(rim-.101f),x2=s*rim;
                for(int r=0;r<courses;r++)
                {
                    float a=r*spring/courses,b=(r+1)*spring/courses;
                    Glaze(U(x1,a,.016f),U(x2,a,.016f),U(x2,b,.016f),U(x1,b,.016f),r%3==0?honey:green);
                }
                c.Block(U(x1,spring*.5f,.027f),.021f,spring,.044f,BrassEdge);
            }
        }

        void SeaPanes(Carving lenses)
        {
            stained=new Material(Resources.Load<Shader>("Seaglass"));
            var mesh=lenses.Mesh("Windows over the harbour");
            mesh.UploadMeshData(true);
            Art.Surface(inside,mesh,stained,false).gameObject.layer=GateLens;
            SetDoorWindow();
            sight=Art.Node("Harbour through glass",root).gameObject.AddComponent<Camera>();
            sight.enabled=false;
            sight.nearClipPlane=.079f;sight.farClipPlane=217;
            sight.clearFlags=CameraClearFlags.Skybox;
            sight.cullingMask=~((1<<5)|(1<<Ramparts)|(1<<GateLens));
            sight.allowHDR=false;
            sight.allowMSAA=false;
            sight.depth=g.Eye.depth-1;
            var data=sight.GetUniversalAdditionalCameraData();
            data.renderPostProcessing=data.renderShadows=false;
            data.requiresColorTexture=data.requiresDepthTexture=false;
        }

        internal void Windows(int quality)
        {
            var camera=g.Eye;
            bool visible=false;
            var actor=g.State.players[g.Local];
            inbound=camera.transform.position.y<100;
            bool high=!inbound && (actor.pos.y>426.64f || camera.transform.position.y>427.928f);
            if(g.Running && high)visible=true;
            if(g.Running && inbound && actor.rest!=Resting.Scope && g.State.keep.entrance>0 && (actor.pos.y>100 || CanSeeHall(actor.pos)))
            {
                GeometryUtility.CalculateFrustumPlanes(camera,frustum);
                visible=GeometryUtility.TestPlanesAABB(frustum,Inward);
            }
            if(g.Running && !visible && !inbound && (actor.pos.y>=Origin.y-.56f || actor.pos.y<100))
            {
                GeometryUtility.CalculateFrustumPlanes(camera,frustum);
                for(int k=0;k<panes.Count;k++)
                {
                    if(!GeometryUtility.TestPlanesAABB(frustum,panes[k]))continue;
                    visible=true;
                    break;
                }
            }
            if(sight.enabled!=visible)
            {
                sight.enabled=visible;
                stained.SetFloat("_Lighting",visible?1:0);
            }
            if(!visible)return;
            float aspect=camera.aspect;
            sight.cullingMask=~((1<<5)|(1<<GateLens)|(1<<Tops)|(high?0:1<<Ramparts));
            int w=quality>1?(high?1792:inbound?1152:864):quality==1?(high?992:608):high?768:352;
            int h=Clamp(RoundToInt(w/aspect),174,high?1200:928);
            if(!view || view.width!=w || view.height!=h)
            {
                ReleaseGlass();
                view=new RenderTexture(w,h,16,RenderTextureFormat.ARGB32)
                {
                    name="Live seaglass",useMipMap=false,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp
                };
                view.Create();
                sight.targetTexture=view;
                stained.SetTexture("_Harbour",view);
            }
            Vector3 shift=inbound?Origin-outside.position:outside.position-Origin;
            sight.transform.SetPositionAndRotation(camera.transform.position+shift,camera.transform.rotation);
            sight.fieldOfView=camera.fieldOfView;
            sight.aspect=aspect;
            sight.ResetProjectionMatrix();
            if(inbound && sight.transform.position.z>Sill+.146f)
            {
                // Keep the ceiling of the flooded street behind the near plane
                // when the lookout sits above the north quay.
                Matrix4x4 world=sight.worldToCameraMatrix;
                var p=world.MultiplyPoint(Origin+V(0,0,Sill));
                var n=world.MultiplyVector(Vector3.back);
                sight.projectionMatrix=sight.CalculateObliqueMatrix(new Vector4(n.x,n.y,n.z,-Vector3.Dot(n,p)));
            }
            Matrix4x4 vp=GL.GetGPUProjectionMatrix(sight.projectionMatrix,true)*sight.worldToCameraMatrix;
            stained.SetMatrix("_Through",vp*Matrix4x4.Translate(shift));
        }

        void ReleaseGlass()
        {
            sight.targetTexture=null;
            if(!view)return;
            view.Release();UnityEngine.Object.Destroy(view);view=null;
        }
    }
}
