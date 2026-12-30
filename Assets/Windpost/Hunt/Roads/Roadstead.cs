using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    // X in the port is north along the quay. Positive Z faces the keep.
    internal sealed partial class Roadstead : IDisposable
    {
        internal const float Limit=128,Deck=1.067f,Market=1.244f,Line=11.25f,WharfHead=Line+.341f;
        internal const int Berths=6;
        internal static readonly Vector3 Centre=V(90,0,18);
        readonly HuntGame g;
        readonly Transform port;
        readonly SeaShelf shelf;
        HuntState S=>g.State;
        Hunter Me=>S.players[g.Local];
        float Now=>S.time;

        internal static bool InBounds(Vector2 p,float margin=0)=>Abs(p.x)<=Limit-margin && Abs(p.y)<=Limit-margin;
        internal static bool Mainland(Vector2 p)=>Abs(p.x)<=Field.Edge && Abs(p.y)<=Field.Edge;
        internal static bool Ahead(Vector2 p)=>p.x>68 && p.x<124 && p.y> -23 && p.y<59;
        internal static Vector2 Lane(Vector2 p)=>new Vector2(p.y-Centre.z,Centre.x-p.x);
        internal static Vector3 WorldAt(float x,float y,float z)=>V(Centre.x-z,y,Centre.z+x);
        internal static float Berth(int i)=>(i-2.5f)*9;
        internal static Vector3 BerthAt(int i,float across=0,float reach=3.333f)=>WorldAt(Berth(i)+across,Deck,WharfHead+reach);

        internal Roadstead(HuntGame game)
        {
            g=game;
            shelf=new SeaShelf(g.World);
            port=Art.Node("Wharf of the six guilds",g.Root);
            port.SetPositionAndRotation(Centre,Quaternion.Euler(0,-90,0));
            MakePier();
            Foundations();
            QuayLife();
            PlantIslands();
        }

        internal void Step(float dt)
        {
            TickOffice(dt);
            UpdateIslets(dt);
        }

        internal void Render(float dt)
        {
            var p=Me.pos.Flat();
            float range=Vector2.Distance(p,Centre.Flat());
            ShowPiers(range);
            Machines(range,dt);
            ShowOffice(dt,range);
            ShowIslets(dt);
            if(!g.Running || Me.boat || Me.hp<=0 || Me.AtRest || !Ahead(p))return;
            var tip=AtHand(Me);
            if(tip!=null)g.Prompt=tip;
        }

        static Transform Place(string model,Transform root,Vector3 at,float yaw=0)
        {
            var obj=Art.Model(model,root);
            obj.localPosition=at;
            obj.localRotation=Quaternion.Euler(0,yaw,0);
            return obj;
        }

        public void Dispose()=>shelf.Dispose();
    }
}
