using UnityEngine;

namespace Windpost
{
    public sealed class World
    {
        public readonly Transform root;
        public readonly Town town;
        public readonly Field field;
        public readonly Models models;
        public readonly Understory flora;
        public readonly TerrainView terrain;
        public readonly Estuary hills;
        public readonly History edits=new History();
        public int revision{get;private set;}
        public event System.Action Changed;
        public World(Transform host,Town state,bool openSea=false)
        {
            root=Art.Node("Lake town",host);
            town=state;
            field=new Field(town.seed,town.layout);
            if(state.legacyRock?.Length==Field.Count)System.Array.Copy(state.legacyRock,field.rock,Field.Count);
            models=new Models(root);
            terrain=new TerrainView(field,root);
            hills=new Estuary(root,openSea);
            flora=new Understory();
            Rebuild();
        }
        public void Rebuild(int pulse=0,bool geometry=true)
        {
            field.Build(town.map);
            terrain.Update(town,geometry);
            models.Sync(town,field,pulse);
            flora.Scatter(field,town.seed);
            Physics.SyncTransforms();
            revision++;
            Changed?.Invoke();
        }
        public void Dispose()
        {
            terrain.Dispose();
            Art.Remove(root);
        }
    }
}
