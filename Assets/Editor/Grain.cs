using UnityEditor;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost.Editor
{
    // Linear channels carry weathering, growth rings, fibre and cell distance.
    public static class Grain
    {
        const int Size = 768;

        static float Rand(int x, int y, int cells, uint seed)
        {
            uint h = unchecked((uint)((x + cells) % cells * 87191 + (y + cells) % cells * 67451) + seed);
            h = (h ^ h >> 16) * 0x7feb352d;
            h = (h ^ h >> 15) * 0x846ca68b;
            return ((h ^ h >> 16) & 0xffffff) / 16777216f;
        }

        static float Noise(float u, float v, int n)
        {
            float a = u*n, b = v*n;
            int x = FloorToInt(a), y = FloorToInt(b);
            float fx = SmoothStep(0,1,a-x), fy = SmoothStep(0,1,b-y);
            const uint seed = 3199901;
            return Lerp(Lerp(Rand(x,y,n,seed),Rand(x+1,y,n,seed),fx),
                        Lerp(Rand(x,y+1,n,seed),Rand(x+1,y+1,n,seed),fx),fy);
        }

        static float Cells(float u, float v)
        {
            float a = u*11, b = v*11;
            int x = FloorToInt(a), y = FloorToInt(b);
            float d = 4f, d2 = 4f;
            for (int j=y-1;j<=y+1;j++)
            for (int i=x-1;i<=x+1;i++)
            {
                float dx = a-i-.11f-.78f*Rand(i,j,11,7761);
                float dy = b-j-.11f-.78f*Rand(i,j,11,3218);
                float len = dx*dx+dy*dy;
                if (len<d) { d2=d; d=len; }
                else if(len<d2) d2=len;
            }
            return Clamp01((Sqrt(d2)-Sqrt(d))*1.21f);
        }

        public static Texture2D Get(bool force)
        {
            const string path = "Assets/Resources/Materials/Fibres.asset";
            var map = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            if (map && !force) return map;
            bool add = !map;
            if (add)
                map = new Texture2D(Size,Size,TextureFormat.RGBA32,true,true) {name="Fibres",anisoLevel=4,wrapMode=TextureWrapMode.Repeat};
            var pix = new Color32[Size*Size];
            for (int y=0;y<Size;y++)
            for (int x=0;x<Size;x++)
            {
                float u = (x+.5f)/Size, v = (y+.5f)/Size;
                float grain = Rand(x,y,Size,52651);
                float clouds = .34f*Noise(u,v,5)+.27f*Noise(u,v,11)+.16f*Noise(u,v,23)+.12f*Noise(u,v,51)+
                               .065f*Noise(u,v,125)+.045f*Noise(u,v,227);
                float drift = (clouds-.5f)*.085f+.024f*Noise(u,v*2,3);
                float dy = v+drift;
                float grainWave = Sin(6.283185f*(dy*29f+Noise(u,v*8,3)*.68f));
                float rings = .47f*Noise(u,dy*10,17)+.26f*Noise(u,dy*9,6)+.14f*(.5f+grainWave*.5f)+.13f*grain;
                float cloth = Sin(u*6.283185f*160)*Sin(v*6.283185f*144);
                float rough = grain*.65f+Noise(u,v,211)*.35f+cloth*.101f;
                pix[y*Size+x]=new Color(Clamp01((clouds-.5f)*1.72f+.5f),Clamp01((rings-.5f)*1.65f+.5f),Clamp01(rough),Cells(u,v));
            }
            map.SetPixels32(pix);
            map.Apply();
            if(add) AssetDatabase.CreateAsset(map,path);
            else EditorUtility.SetDirty(map);
            return map;
        }
    }
}
