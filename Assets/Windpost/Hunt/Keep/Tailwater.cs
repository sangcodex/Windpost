using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        Material tailwater;
        static readonly int Spill=Shader.PropertyToID("_Spill");
        float audibleAt,lastHead;
        internal float SheetY=>sheet.localPosition.y;

        void Water(Carving c)
        {
            tailwater=new Material(Resources.Load<Shader>("Understreet"));
            tailwater.SetTexture("_Detail",Art.Finish("Lake").GetTexture("_Detail"));
            var river=new Carving();
            void Tile(float a,float b,float z,float end)
            {
                int n=CeilToInt((b-a)*2.4f),m=CeilToInt((end-z)*2.4f);
                Vector3 P(int i,int j)=>V(Lerp(a,b,(float)i/n),0,Lerp(z,end,(float)j/m));
                for(int i=0;i<n;i++)for(int j=0;j<m;j++)
                    river.Quad(P(i,j),P(i,j+1),P(i+1,j+1),P(i+1,j),Sea);
            }
            Tile(-2.738f,2.738f,-2.887f,9.025f);
            Tile(-10.966f,10.966f,9.025f,20.486f);
            var mesh=river.Mesh("Harbour cistern");
            mesh.UploadMeshData(true);
            sheet=Art.Surface(inside,mesh,tailwater,false);
            sheet.localPosition=Vector3.up*Underflow.Full;
            for(int s=-1;s<=1;s+=2)
            {
                var p=V(2.168f*s,-4.565f,-.825f);
                c.Tube(p-V(0,.158f,0),p+V(0,.077f,0),.415f,Iron,12);
                c.Ring(p+V(0,.097f,0),.392f,.047f,BrassEdge,false,12);
                for(int k=-2;k<=2;k++)
                {
                    var offset=V(.129f*k,.101f,0);
                    float r=Sqrt(.129f-.016641f*k*k);
                    c.Beam(p+offset-V(0,0,r),p+offset+V(0,0,r),.044f,.027f,Slate);
                }
            }
        }

        void CurrentBelow(float t,KeepState k)
        {
            float level=Waterline;
            sheet.localPosition=Vector3.up*level;
            var u=k.under;
            float speed=g.State.stage<9?0:u.inlet?u.opening==0 && k.drain>0?.97f:0:k.drain<1?-1:0;
            float current=(1-k.drain)*2.994f;
            tailwater.SetVector(Spill,new Vector4(current,speed,
                InverseLerp(Underflow.Dry,Underflow.Full,level),t));
            if(lastHead!=level && speed!=0 && t>audibleAt)
            {
                float pitch=.732f+.034f*Sin(t*2);
                LocalSound("splash",Origin+V(0,level,-1.396f),pitch,.323f,10.736f);
                audibleAt=t+.53f+.11f*Cos(t*4);
            }
            lastHead=level;
            var me=g.State.players[g.Local];
            if(speed==0 || me.pos.y>419)return;
            for(int s=-1;s<=1;s+=2)
            {
                var center=Origin+V(2.167f*s,level+.039f,-.82f);
                if((me.pos-center).sqrMagnitude>72)continue;
                float phase=Repeat(t*1.322f,1);
                var fx=g.Combat.Glint;
                fx.Ring(center,s*270*t,234,.35f+.11f*speed*phase,.038f,Cool,.516f*(1-phase),13);
                fx.Ring(center,90-s*210*t,104,.206f+.072f*Sin(9*t),.029f,Color.white,.376f,8);
            }
        }
    }
}
