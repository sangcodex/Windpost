using System;
using UnityEngine;

namespace Windpost
{
    // Individual cell corners also let a closed sluice interrupt the water surface.
    // The outer water is static geometry translated to sea level. Adjacent
    // border samples are identical at all four seams, including vertex swell.
    sealed class TideSurface : IDisposable
    {
        readonly Transform original,water;
        readonly Mesh mesh;
        const int N=TideGrid.N,Near=TideGrid.Count*4;
        readonly Vector3[] points=new Vector3[Near];
        readonly Vector2[] current=new Vector2[Near];
        readonly Transform distant;

        public TideSurface(Transform root,World world)
        {
            original=Art.Find(world.root,"Lake and streams");
            original.gameObject.SetActive(false);
            int[] triangles=new int[TideGrid.Count*6];
            int offset=0;
            for(int i=0;i<TideGrid.Count;i++)
            {
                int j=i*4;
                float x=i%N-Field.Edge,z=i/N-Field.Edge;
                points[j]=new Vector3(x,0,z);
                points[j+1]=new Vector3(x,0,z+1);
                points[j+2]=new Vector3(x+1,0,z);
                points[j+3]=new Vector3(x+1,0,z+1);
                Square(j);
            }
            mesh=new Mesh{name="Harbour and tidal shelf"};
            mesh.MarkDynamic();
            mesh.vertices=points;
            mesh.uv2=current;
            mesh.triangles=triangles;
            mesh.bounds=new Bounds(Vector3.zero,new Vector3(N,16,N));
            water=Art.Surface(root,mesh,Art.Finish("Lake"),false);
            water.gameObject.layer=4;
            var patch=new MaterialPropertyBlock();
            patch.SetFloat("_ShelfSea",1);
            water.GetComponent<Renderer>().SetPropertyBlock(patch);
            distant=Art.Node("Beyond the breakwater",root);
            var axis=Longitude();
            int mid=axis.Length/2,start=mid-N/2,end=mid+N/2,last=axis.Length-1;
            Outer(0,last,0,start);
            Outer(0,last,end,last);
            Outer(0,start,start,end);
            Outer(end,last,start,end);

            void Outer(int west,int east,int south,int north)
            {
                int width=east-west+1,rows=north-south+1;
                var position=new Vector3[rows*width];
                var order=new int[(rows-1)*(width-1)*6];
                int n=0;
                for(int z=0;z<rows;z++)
                for(int x=0;x<width;x++)
                {
                    int k=z*width+x;
                    position[k]=new Vector3(axis[west+x],0,axis[south+z]);
                    if(x==0 || z==0)continue;
                    order[n++]=k-width-1;order[n++]=k-1;order[n++]=k-width;
                    order[n++]=k-width;order[n++]=k-1;order[n++]=k;
                }
                var sheet=new Mesh{name="Outer sea",vertices=position,triangles=order};
                sheet.bounds=new Bounds(sheet.bounds.center,sheet.bounds.size+Vector3.up*1.61f);
                var t=Art.Surface(distant,sheet,Art.Finish("Lake"),false);
                t.GetComponent<Renderer>().SetPropertyBlock(patch);
                t.gameObject.layer=4;
                sheet.UploadMeshData(true);
            }

            void Square(int i)
            {
                triangles[offset++]=i;
                triangles[offset++]=i+1;
                triangles[offset++]=i+2;
                triangles[offset++]=i+2;
                triangles[offset++]=i+1;
                triangles[offset++]=i+3;
            }
        }

        static float[] Longitude()
        {
            // One metre through the navigable water. Relax the spacing
            // towards the far clip plane, outside the shoals and playable rim.
            const int full=134,side=full+10;
            var axis=new float[side*2+1];
            for(int j=1;j<=side;j++)
            {
                float n=Mathf.Max(0,j-full);
                float distance=n==0?j:full+n+n*n*1.23f;
                axis[side+j]=distance;
                axis[side-j]=-distance;
            }
            return axis;
        }

        public void Upload(TideGrid grid)
        {
            grid.Displace(points,current);
            distant.localPosition=Vector3.up*grid.Sea;
            mesh.SetVertices(points,0,points.Length,UnityEngine.Rendering.MeshUpdateFlags.DontRecalculateBounds);
            mesh.uv2=current;
        }

        public void Dispose()
        {
            if(original)original.gameObject.SetActive(true);
            Art.Remove(water);
            Art.Remove(distant);
        }
    }
}
