using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    static class Quay
    {
        // The protected promenade ends at z=17. Two natural spits shelter a bay on the east.
        public static Town Coast()
        {
            var town=new Town {hour=15.4f,seed=714,starter=false};
            var original=new Field(town.seed,0);
            town.legacyRock=original.rock;
            for(int k=0;k<Field.Count;k++)
            {
                var p=Field.Pos(k);
                float x=p.x,z=p.y;
                float ledge=1-Max(Field.Smooth(16,23,Abs(x)),Field.Smooth(16,23,-z));
                float h=Lerp(original.rock[k],1.2f,ledge);
                if(z>=17)
                {
                    float sand=Lerp(1.2f,-1.65f,Field.Smooth(17,19.3f,z));
                    float spit=Max(1-Field.Smooth(2,4.4f,Abs(x-1.8f)),1-Field.Smooth(2,4.4f,Abs(x-14.2f)));
                    float head=Lerp(sand,1.12f,spit*(1-Field.Smooth(25.5f,27.4f,z)));
                    h=Lerp(h,head,1-Field.Smooth(16,24,Abs(x)));
                    h=Lerp(h,-2.65f,Field.Smooth(27.5f,32,z));
                }
                town.legacyRock[k]=h;
            }
            town.Mark(Ink.Path,3.5f,1,new Vector2(0,3),new Vector2(0,9),new Vector2(0,16));
            town.Mark(Ink.Path,2.1f,0,new Vector2(-13,12),new Vector2(-5,12),new Vector2(0,14),new Vector2(8,16),new Vector2(14,16));
            town.Mark(Ink.Path,1.9f,0,new Vector2(2,16),new Vector2(2,21),new Vector2(2,25));
            town.Add(Kind.Cottage,-14.5f,8,24);
            town.Add(Kind.Windmill,-18,14,-37);
            town.Add(Kind.PostOffice,19,-4,-76);
            town.Add(Kind.Cottage,-18,-5,82,2);
            town.Add(Kind.Well,-6.2f,7);
            town.Add(Kind.Cherry,-6.4f,15);
            town.Add(Kind.Willow,10.9f,13);
            town.Add(Kind.Birch,7.1f,6);
            town.Add(Kind.Bench,6,14,174);
            town.Add(Kind.Lamp,-3,6);
            town.Add(Kind.Lamp,3,6);
            town.Add(Kind.Lamp,-3,16.5f);
            town.Add(Kind.Lamp,13.5f,22);
            var rng=new System.Random(town.seed);
            for(int i=0;i<270;i++)
            {
                float x=(float)rng.NextDouble()*54-27,z=(float)rng.NextDouble()*48-22;
                if(Abs(x)<16 && (z<5 || z>16 || Abs(x)<5 || Abs(z-12)<1.7f))continue;
                if(z>17 && x>0 && x<19 || (new Vector2(x-16,z-8)).sqrMagnitude<22)continue;
                var what=Abs(x)>20 || z<-18 ? (i%3==1?Kind.Fir:Kind.RockA) :
                    i%5==0?Kind.Hydrangea:i%3==0?Kind.Meadow:Kind.Daisies;
                if(Field.Sample(town.legacyRock,new Vector2(x,z))<.2f)continue;
                if(town.map.lots.Exists(l=>(l.at-new Vector2(x,z)).sqrMagnitude<(l.kind.House()?20:1)))continue;
                town.Add(what,x,z,rng.Next(360),0,i%2,true);
            }
            return town;
        }

        // Keep the original seed draw order and terrain. Re-cutting the raised
        // pad would change lot heights, old player foundations and tidal basins.
        internal static void Refit(World world,HuntState state)
        {
            var lot=world.town.map.lots;
            var mill=lot.Find(o=>o.kind==Kind.Windmill);
            var birch=lot.Find(o=>o.kind==Kind.Birch && !o.natural);
            var move=new Vector2(-19.6f,14.45f);
            var k=state.keep;
            if(k.yard==0)
            {
                k.yard=1;
                foreach(var w in state.tide.works)
                    if(w.Distance(move)<3.28f)k.yard=2;
                foreach(var h in state.players)
                    if((h.pos.Flat()-move).sqrMagnitude<9.2f && h.pos.y<10)k.yard=2;
            }
            Vector2 at=k.yard==1?move:new Vector2(-18,14);
            Vector2 shore=new Vector2(10.7f,7.8f);
            var size=Kind.Windmill.Extent()*(k.yard==1?1:.746f);
            if(mill.at==at && birch.at==shore && mill.size==size)return;
            // Keep the same planted footprint and clear the turning disc.
            for(int index=lot.Count-1;index>=0;index--)
            {
                var o=lot[index];
                if(o.kind!=Kind.Fir || !o.natural)continue;
                var d=(o.at-move).Turn(-mill.yaw);
                if(Abs(d.x)>5.65f || Abs(d.y-3.54f)>2.59f)continue;
                if(Abs(d.x)<1.67f && d.y<4.07f)
                {
                    // There is a stone threshold directly underneath the old trunk.
                    lot.RemoveAt(index);
                    continue;
                }
                o.kind=Kind.Hydrangea;
                o.variant=0;
            }
            mill.at=at;
            mill.size=size;
            birch.at=shore;
            world.field.Occupy(world.town.map);
            world.models.Sync(world.town,world.field,0);
            world.terrain.Update(world.town,false);
            world.flora.Scatter(world.field,world.town.seed);
        }
    }
}
