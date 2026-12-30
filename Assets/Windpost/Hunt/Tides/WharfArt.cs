using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.Carving;

namespace Windpost
{
    // Baked harbour models share the same timber and metals as the procedural lock furniture.
    sealed partial class WharfArt
    {
        static readonly int[] Paints={0x217778,0xae4f40,0xc48d42,0x364967};
        static readonly Color32 bronze=Color(0xc8954f,Brass),oak=Color(0x754125,Timber),iron=Color(0x3e4e50,Brass);
        readonly Transform root;
        Transform blade,wheel,rampPreview;
        internal Transform Root=>root;
        readonly Renderer[] preview;
        Renderer[] surfaces;
        bool hidden;
        internal static UnityEngine.Color DyeTint(int dye)=>Color(Paints[dye],255);
        internal void Conceal(bool value)
        {
            if(hidden==value)return;
            hidden=value;
            surfaces??=root.GetComponentsInChildren<Renderer>(true);
            foreach(var r in surfaces)if(r)r.forceRenderingOff=value;
        }
        readonly MaterialPropertyBlock ghost;
        public readonly Wharf source;
        public readonly float height;

        public static float Top(Field field,Wharf w)
        {
            if(w.Modular)return w.Elevation;
            if(w.type==Works.ChainGate)return w.lift*.18f;
            if(w.type==Works.Arch || w.type==Works.Bench)return field.Ground(w.at)+w.lift*.18f;
            if(w.type==Works.Wall)return Max(.68f,field.Ground(w.at))+w.lift*.18f;
            if(w.Barrier)return w.Crest;
            float floor=Max(.68f,field.Ground(w.at)+.13f);
            if(w.type==Works.Pier)floor=Max(.68f,field.Ground(w.at-w.Forward*2)+.06f);
            if(w.type==Works.Lantern || w.type==Works.Rail)floor=field.Ground(w.at);
            return floor+w.lift*.18f;
        }

        public WharfArt(Transform parent,Field field,Wharf w,bool guide=false)
        {
            source=w;
            root=Art.Node(w.type.ToString(),parent);
            if(!guide)root.gameObject.AddComponent<PlotAnchor>().Art=this;
            height=Top(field,w);
            root.SetPositionAndRotation(w.at.Up(height),Quaternion.Euler(0,w.yaw,0));
            var surface=new Carving();
            Color32 paint=Color(Paints[w.dye],Paint);
            float ground=field.Ground(w.at);
            float depth=Max(.3f,height-Min(ground,field.Ground(w.at+2*w.Axis),field.Ground(w.at-2*w.Axis))+.5f);
            if(w.Part.key!=null)FitModule(surface,paint,field,guide);
            else if((int)w.type>=(int)Works.Shelter)
                BuildHouse(surface,paint,field,Collision);
            else if(w.type==Works.Pier)
            {
                var dock=Art.Model("Harbor/Dock",root);
                dock.localScale=new Vector3(.66f,1,.645f);
                Collision(root,new Vector3(0,-.08f,0),new Vector3(1.9f,.16f,4));
                if(guide)
                {
                    var timber=new Carving();
                    timber.Beam(Vector3.back*.5f,Vector3.forward*.5f,1.36f,.12f,oak);
                    rampPreview=Art.Surface(root,timber.Mesh("Landing preview"),Art.Finish("Enamel"));
                }
                else
                {
                    ExtendPier(surface,field,w,dock.localScale);
                    if(Ramp(field,w,height,out var from,out var to))
                    {
                        surface.Beam(from,to,1.36f,.12f,oak);
                        var ramp=Art.Node("Landing ramp",root);
                        ramp.localPosition=(from+to)*.5f;
                        ramp.localRotation=Quaternion.LookRotation(to-from);
                        Collision(ramp,Vector3.zero,V(1.36f,.12f,(to-from).magnitude));
                    }
                }
                for(int i=-1;i<=1;i+=2)
                    surface.Beam(V(i*.85f,.02f,-2),V(i*.85f,.02f,2),.084f,.056f,paint);
            }
            else if(w.type==Works.Gate)
            {
                for(int i=-1;i<=1;i+=2)
                {
                    float x=i*1.83f;
                    surface.Beam(V(x,-depth,0),V(x,2.54f,0),.46f,.5f,oak,.05f);
                    for(int k=0;k<4;k++)surface.Beam(V(x,k*.78f,0),V(x,k*.78f+.12f,0),.5f,.56f,bronze);
                    surface.Beam(V(x,1.67f,0),V(i*1.2f,2.29f,0),.14f,.15f,paint);
                    Collision(root,V(x,1.26f-depth*.5f,0),V(.4f,2.54f+depth,.52f));
                }
                surface.Beam(V(-2.14f,2.44f,0),V(2.14f,2.44f,0),.54f,.26f,paint);
                surface.Beam(V(-2.23f,2.6f,0),V(2.23f,2.6f,0),.64f,.05f,bronze);
                surface.Tube(V(-1.81f,2.16f,0),V(1.81f,2.16f,0),.087f,iron);
                var gate=new Carving();
                for(int j=0;j<12;j++)
                {
                    float x=-1.54f+j*.28f;
                    gate.Beam(V(x,-depth,0),V(x,0,0),.275f,.16f,Color(j%2==0?0x855231:0x98613b,Timber));
                }
                for(int i=-1;i<=1;i+=2)
                {
                    gate.Beam(V(-1.7f,-.1f,i*.1f),V(1.7f,-.1f,i*.1f),.072f,.17f,paint);
                    gate.Beam(V(-1.58f,-depth+.12f,i*.1f),V(1.58f,-.2f,i*.1f),.054f,.16f,iron);
                    for(int j=-3;j<=3;j++)gate.Tube(V(.46f*j,-.1f,i*.13f),V(.46f*j,-.1f,i*.16f),.036f,bronze);
                }
                blade=Art.Surface(root,gate.Mesh("Sluice leaf"),Art.Finish("Enamel"));
                Collision(blade,V(0,-depth*.5f,0),V(3.38f,depth,.28f));
                var gear=new Carving();
                for(int j=0;j<12;j++)
                {
                    var a=Quaternion.Euler(0,0,j*30)*Vector3.up*.35f;
                    var b=Quaternion.Euler(0,0,(j+1)*30)*Vector3.up*.35f;
                    gear.Tube(a,b,.043f,bronze);
                    if(j%2==0)gear.Tube(Vector3.zero,a*1.23f,.026f,oak);
                }
                gear.Tube(V(0,0,-.02f),V(0,0,.39f),.096f,iron);
                wheel=Art.Surface(root,gear.Mesh("Capstan"),Art.Finish("Enamel"));
                wheel.localPosition=V(1.83f,.78f,-.38f);
                Animate(w.aperture);
            }
            else if(w.type==Works.Walk)
            {
                for(int j=0;j<16;j++)
                {
                    float x=-1.875f+.25f*j;
                    surface.Beam(V(x,-.06f,-.85f),V(x,-.06f,.85f),.241f,.12f,Color(j%2==0?0xab7447:0xc28753,Timber));
                }
                for(int i=-1;i<=1;i+=2)
                {
                    surface.Beam(V(-2,-.19f,i*.62f),V(2,-.19f,i*.62f),.16f,.17f,paint);
                    for(int j=-1;j<=1;j+=2)
                        surface.Tube(V(j*1.8f,-3.6f,i*.62f),V(j*1.8f,-.12f,i*.62f),.135f,oak);
                }
                Collision(root,V(0,-.1f,0),V(4,.2f,1.7f));
            }
            else if(w.type==Works.Rail)
            {
                for(int j=-2;j<=2;j++)surface.Beam(V(j,-.9f,0),V(j,.87f,0),.14f,.14f,oak);
                for(int j=0;j<2;j++)surface.Beam(V(-2,.32f+j*.43f,0),V(2,.32f+j*.43f,0),.16f,.14f,paint);
                Collision(root,V(0,.43f,0),V(4,.87f,.21f));
            }
            else if(w.type==Works.Lantern)
            {
                Art.Model("Scenery/Lamp",root);
                float lift=Max(0,height-ground);
                if(lift>.14f)
                    surface.Tube(V(0,-lift-.15f,0),V(0,-.16f,0),.239f,Color(0x675f58,Stone),8);
                surface.Tube(V(0,.727f,0),V(0,.899f,0),.083f,paint,12);
                for(int i=0;i<2;i++)
                    surface.Tube(V(0,.723f+.168f*i,0),V(0,.738f+.168f*i,0),.089f,bronze,12);
                Collision(root,V(0,1.2f-lift*.5f,0),V(.28f,2.4f+lift,.28f));
            }
            else
            {
                float x=w.Half.x,z=w.Half.y;
                int rows=CeilToInt(depth/.4f);
                float step=depth/rows;
                for(int row=0;row<rows;row++)
                {
                    float y=-step*(row+.5f);
                    for(float j=-x;j<x-.02f;)
                    {
                        float end=Min(x,j+(j==-x && row%2==0?.5f:1));
                        int tint=((int)(j*2+row+8)%3) switch {0=>0x766f68,1=>0x89867b,_=>0x777e7c};
                        surface.Beam(V(j,y,0),V(end-.008f,y,0),z*2,step-.006f,Color(tint,Stone),.026f);
                        j=end;
                    }
                }
                for(int i=-1;i<=1;i+=2)surface.Beam(V(-x,-.05f,i*z),V(x,-.05f,i*z),.05f,.09f,paint);
                Collision(root,V(0,-depth*.5f,0),V(x*2,depth,z*2));
            }
            if(w.Sluice)Gauge(surface,w);
            if(w.Marina)LandingPost(w);
            if(!surface.Empty)
            {
                var mesh=surface.Mesh("Saltworks");
                mesh.UploadMeshData(true);
                Art.Surface(root,mesh,Art.Finish("Enamel"));
            }
            if(guide)
            {
                ghost=new MaterialPropertyBlock();
                ghost.SetVector("_Lacquer",Lacquer(w.dye));
                preview=root.GetComponentsInChildren<Renderer>(true);
                foreach(var r in preview)r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            else if(w.Part.key!=null || w.type==Works.Lantern || w.type==Works.Pier)Finish(w);
            void Collision(Transform parentNode,Vector3 center,Vector3 size)
            {
                if(guide)return;
                var box=parentNode.gameObject.AddComponent<BoxCollider>();
                box.center=center;
                box.size=size;
            }
        }

        static Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);

        // The eight pile anchors are shared with Tools/Harbor/pier.py.
        // Preserve the original profile and splice only below the pile shoe.
        void ExtendPier(Carving surface,Field field,Wharf w,Vector3 scale)
        {
            for(int side=-1;side<=1;side+=2)
            for(int post=-3;post<=3;post+=2)
            {
                float x=side*1.278f*scale.x,z=post*.965f*scale.z;
                float foot=field.Ground(w.at+w.Axis*x+w.Forward*z)-height-.15f;
                if(foot< -3.3f)surface.Tube(V(x,foot,z),V(x,-3.27f,z),.086f,oak,12);
            }
        }

        static bool Ramp(Field field,Wharf w,float deck,out Vector3 from,out Vector3 to)
        {
            float shore=field.Ground(w.at-w.Forward*2.88f)-deck;
            from=V(0,shore,-2.88f);
            to=V(0,-.03f,-1.94f);
            return shore>-.44f && shore<.81f;
        }

        internal static void BootRest(Carving wood,float center,float half,float forward)
        {
            for(int k=-1;k<=1;k+=2)
            {
                float x=center+k*(half-.039f);
                wood.Beam(V(x,.27f,forward*.58f),V(x,.181f,forward),.057f,.058f,bronze,.008f);
                wood.Beam(V(x,.032f,forward*.66f),V(x,.185f,forward),.041f,.041f,oak,.008f);
            }
            wood.Beam(V(center-half,.199f,forward),V(center+half,.199f,forward),.141f,.049f,oak,.009f);
            wood.Beam(V(center-half,.19f,forward+.069f),V(center+half,.19f,forward+.069f),.011f,.017f,bronze,.002f);
        }

        internal float opening {get; private set;}
        public void Animate(float value,bool reverse=false)
        {
            opening=value;
            if(!blade)return;
            if(source.type!=Works.Gate)
            {
                Hinge(value,reverse);
                return;
            }
            blade.localPosition=Vector3.down*(value*source.Drop);
            wheel.localRotation=Quaternion.Euler(0,0,720*value);
        }

        public void Show(Field field,Wharf w,bool valid)
        {
            var y=Top(field,w);
            if(w.Modular)y=Max(y,.47f);
            root.SetPositionAndRotation(w.at.Up(y),Quaternion.Euler(0,w.yaw,0));
            if(rampPreview)
            {
                bool show=Ramp(field,w,y,out var from,out var to);
                if(show!=rampPreview.gameObject.activeSelf)rampPreview.gameObject.SetActive(show);
                if(show)
                {
                    rampPreview.localPosition=(from+to)*.5f;
                    rampPreview.localRotation=Quaternion.LookRotation(to-from);
                    rampPreview.localScale=V(1,1,(to-from).magnitude);
                }
            }
            ghost.SetVector("_Ghost",valid?new Vector4(.14f,1,.74f,.49f):new Vector4(1,.05f,.012f,.88f));
            foreach(var r in preview)r.SetPropertyBlock(ghost);
        }
        public void Dispose()=>Art.Remove(root);
    }
}

namespace Windpost
{
    sealed partial class WharfArt
    {
        // The local origin sits on the walking surface. Footings follow the bed independently.
        void BuildHouse(Carving s,Color32 paint,Field field,System.Action<Transform,Vector3,Vector3> box)
        {
            Color32 pale=Color(0xb7ac93,Stone), ash=Color(0x827f76,Stone), honey=Color(0xb47a48,Timber);
            float Foot(float x,float z)=>Min(-.17f,field.Ground(source.at+source.Axis*x+source.Forward*z)-height-.19f);
            if(source.type==Works.Shelter)
            {
                for(int k=0;k<16;k++)
                {
                    float z=k*.25f-1.875f;
                    s.Beam(V(-2,-.07f,z),V(2,-.07f,z),.245f,.14f,k%3==0?honey:oak);
                }
                box(root,V(0,-.075f,0),V(4,.15f,4));
                for(int side=-1;side<=1;side+=2)
                {
                    float x=side*1.7f;
                    s.Beam(V(x,-.23f,-2),V(x,-.23f,2),.22f,.21f,oak);
                    s.Beam(V(x,2.22f,-2),V(x,2.22f,2),.19f,.21f,paint);
                    for(int end=-1;end<=1;end+=2)
                    {
                        float z=end*1.7f;
                        float low=Foot(x,z);
                        s.Beam(V(x,low,z),V(x,2.34f,z),.2f,.2f,oak);
                        s.Beam(V(x,.05f,z),V(x,.27f,z),.24f,.24f,bronze);
                        s.Beam(V(x,1.66f,z),V(x*.64f,2.23f,z),.135f,.135f,paint);
                        s.Beam(V(x,1.66f,z),V(x,2.23f,z*.64f),.135f,.135f,paint);
                        box(root,V(x,(2.35f+low)*.5f,z),V(.21f,2.35f-low,.21f));
                    }
                    s.Beam(V(-1.84f,2.24f,x),V(1.84f,2.24f,x),.17f,.19f,oak);
                    for(int strip=0;strip<8;strip++)
                    {
                        float t=strip/8f;
                        s.Beam(V(side*t*2,3.18f-.9f*t,0),V(side*(t*2+.275f),3.04f-.9f*t,0),
                            4,.105f,strip%3==0?Color(0x395659,Paint):paint);
                    }
                }
                s.Beam(V(0,3.23f,-2),V(0,3.23f,2),.14f,.16f,bronze);
                s.Tube(V(0,3.11f,0),V(0,2.7f,0),.034f,iron);
                s.Tube(V(0,2.68f,0),V(0,2.38f,0),.125f,Color(0xffbf70,Glow));
                s.Tube(V(0,2.38f,0),V(0,2.33f,0),.145f,bronze);
                box(root,V(0,2.5f,0),V(4,.29f,4));
                return;
            }
            if(source.type==Works.Bench)
            {
                BootRest(s,0,.866f,-.38f);
                for(int i=-1;i<=1;i+=2)
                {
                    float x=i*.77f;
                    s.Beam(V(x,Foot(x,.23f),.23f),V(x,.91f,.23f),.105f,.105f,oak);
                    s.Beam(V(x,Foot(x,-.23f),-.23f),V(x,.42f,-.23f),.105f,.105f,oak);
                    s.Beam(V(-1,.42f,i*.145f),V(1,.42f,i*.145f),.278f,.078f,honey);
                    s.Beam(V(-1,.74f+i*.09f,.26f),V(1,.74f+i*.09f,.26f),.09f,.16f,paint);
                }
                box(root,V(0,.23f,0),V(2,.46f,.59f));
                box(root,V(0,.69f,.25f),V(2,.48f,.09f));
                return;
            }
            if(source.type==Works.Arch)
            {
                for(int side=-1;side<=1;side+=2)
                {
                    float x=side*1.59f;
                    for(int k=0;k<6;k++)
                    {
                        float low=k==0?Foot(x,0):k*.34f;
                        s.Beam(V(x,low,0),V(x,(k+1)*.34f-.005f,0),.82f,.84f,k%2==0?pale:ash,.027f);
                    }
                    s.Beam(V(x,1.92f,0),V(x,2.09f,0),.86f,.92f,paint);
                    box(root,V(x,.95f,0),V(.82f,2.4f,.88f));
                }
                for(int k=0;k<13;k++)
                {
                    Vector3 Ring(int n)=>V(Cos(PI*n/13)*1.42f,2.04f+Sin(PI*n/13),0);
                    s.Beam(Ring(k),Ring(k+1),.88f,k==6?.65f:.5f,k==6?bronze:k%2==0?pale:ash,.025f);
                }
                box(root,V(0,2.92f,0),V(3,.48f,.83f));
                return;
            }
            float baseY=Min(Foot(-2,0),Foot(0,0),Foot(2,0));
            int rows=CeilToInt((2.25f-baseY)/.34f);
            float thickness=(2.25f-baseY)/rows;
            for(int row=0;row<rows;row++)
            {
                float y=baseY+(row+.5f)*thickness;
                for(float a=-2;a<2;)
                {
                    float b=Min(2,a+(row%2==1 && a==-2?.5f:1));
                    s.Beam(V(a,y,0),V(b-.009f,y,0),.82f,thickness-.005f,
                        (row+(int)(a*2)+6)%3==0?pale:ash,.028f);
                    a=b;
                }
            }
            s.Beam(V(-2,2.25f,0),V(2,2.25f,0),.86f,.11f,paint);
            box(root,V(0,(2.3f+baseY)*.5f,0),V(4,2.3f-baseY,.84f));
            for(int k=0;k<4;k++)
            {
                float x=k-1.5f;
                s.Beam(V(x,2.3f,0),V(x,2.93f,0),.6f,.79f,ash,.036f);
                s.Beam(V(x,2.91f,0),V(x,3,0),.65f,.85f,pale);
                box(root,V(x,2.65f,0),V(.61f,.7f,.8f));
            }
        }
    }
}
