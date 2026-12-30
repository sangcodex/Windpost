#if UNITY_EDITOR
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // The workshop cards are miniature orthographic studies of the actual finished parts.
    public static class HarbourCatalogue
    {
        const int Wide=192,Tall=124;

        public static void Capture(string path)
        {
            var cam=new GameObject("Workbench").AddComponent<Camera>();
            cam.clearFlags=CameraClearFlags.SolidColor;
            cam.backgroundColor=new Color(.095f,.211f,.229f,0);
            cam.orthographic=true;
            cam.nearClipPlane=.02f;
            cam.farClipPlane=42;
            var key=new GameObject("Raking light").AddComponent<Light>();
            key.type=LightType.Directional;
            key.transform.rotation=Quaternion.LookRotation(new Vector3(.62f,-.86f,-.85f));
            key.color=new Color(1,.94f,.83f);
            key.intensity=1.83f;
            key.shadows=LightShadows.Soft;
            RenderSettings.sun=key;
            Shader.SetGlobalVector("_BaySky",new Vector4(.62f,.67f,.79f,1));
            Shader.SetGlobalVector("_BayGround",new Vector4(.35f,.269f,.18f,1));
            Shader.SetGlobalVector("_BayClimate",Vector4.zero);
            Shader.SetGlobalVector("_BayWeather",new Vector4(69,0,0,0));
            var texture=new Texture2D(Wide*8,Tall*Wharf.Pages,TextureFormat.RGBA32,false,false);
            var rt=new RenderTexture(Wide,Tall,24,RenderTextureFormat.ARGB32){antiAliasing=4};
            var old=RenderTexture.active;
            cam.targetTexture=rt;
            var site=new Field(714,0);
            try
            {
                for(int i=0;i<Wharf.KitSize;i++)
                {
                    var w=new Wharf{type=(Works)i,datum=68};
                    var art=new WharfArt(null,site,w);
                    var aim=Quaternion.Euler(w.Tower?25:w.type==Works.OakStair?29:21,w.type==Works.OakStair?32:149,0);
                    var local=Quaternion.Inverse(aim);
                    Vector3 a=Vector3.one*100,b=-a;
                    void Sample(Vector3 point)
                    {
                        var q=local*point;
                        a=Vector3.Min(a,q);b=Vector3.Max(b,q);
                    }
                    foreach(var filter in art.Root.GetComponentsInChildren<MeshFilter>())
                    {
                        var mesh=filter.sharedMesh;
                        if(mesh.isReadable)
                        {
                            foreach(var p in mesh.vertices)Sample(filter.transform.TransformPoint(p));
                            continue;
                        }
                        var bounds=mesh.bounds;
                        for(int j=0;j<8;j++)
                        {
                            var sign=new Vector3((j&1)==1?1:-1,(j&2)==2?1:-1,(j&4)==4?1:-1);
                            Sample(filter.transform.TransformPoint(bounds.center+Vector3.Scale(bounds.extents,sign)));
                        }
                    }
                    var size=b-a;
                    cam.orthographicSize=Max(size.x*Tall/Wide,size.y)*.543f;
                    cam.transform.SetPositionAndRotation(aim*((a+b)*.5f+Vector3.back*14),aim);
                    cam.Render();
                    RenderTexture.active=rt;
                    texture.ReadPixels(new Rect(0,0,Wide,Tall),i%8*Wide,(Wharf.Pages-1-i/8)*Tall,false);
                    RenderTexture.active=old;
                    art.Dispose();
                }
                texture.Apply(false);
                File.WriteAllBytes(path,texture.EncodeToPNG());
                Debug.Log($"RUNE_CATALOGUE_OK modules={Wharf.KitSize} path={path}");
            }
            finally
            {
                RenderTexture.active=old;
                cam.targetTexture=null;
                rt.Release();
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(texture);
                Object.DestroyImmediate(cam.gameObject);
                Object.DestroyImmediate(key.gameObject);
            }
        }
    }
}
#endif
