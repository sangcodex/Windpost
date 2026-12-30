using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        void Survey(int seat,WorksInput c)
        {
            if(!Within(seat,c.corner) || Vector2.Distance(c.corner,c.at)>30)
            {game.Notify(seat,"works.range");return;}
            var lo=Vector2.Min(c.at,c.corner)-Vector2.one*.1f;
            var hi=Vector2.Max(c.at,c.corner)+Vector2.one*.1f;
            var pattern=new System.Collections.Generic.List<Wharf>();
            foreach(var w in State.works)
            {
                if(w.at.x<lo.x || w.at.x>hi.x || w.at.y<lo.y || w.at.y>hi.y)continue;
                if(!Within(seat,w.at)){game.Notify(seat,"works.range");return;}
                var copy=w.Copy();
                copy.id=w.id;
                copy.at-=c.corner;
                pattern.Add(copy);
            }
            if(pattern.Count==0 || pattern.Count>TideState.Sheet)
            {game.Notify(seat,"works.select");return;}
            State.pattern=pattern;
            State.designer=seat+1;
            State.drawing=State.drawing<int.MaxValue?State.drawing+1:1;
            game.Notify(seat,"works.copied");
        }

        string Print(Edit edit,WorksInput c,Wharf[] pool=null)
        {
            if(State.pattern.Count==0 || c.yaw<0 || c.yaw>=360)return "works.select";
            if(c.basis!=State.drawing)return "works.changed";
            int shift=int.MinValue;
            foreach(var b in State.pattern)
            {
                Wharf original=null;
                if(c.command==11 || c.command==14)
                {
                    original=ById(b.id);
                    if(original==null || original.type!=b.type)return "works.changed";
                    if(edit.removed.Contains(original))return "works.changed";
                    edit.removed.Add(original);
                    if(c.command==14)continue;
                }
                var w=b.Copy(pool?[edit.added.Count]);
                if(pool!=null)pool[edit.added.Count]=w;
                w.at=c.at+b.at.Turn(c.yaw);
                w.yaw=(b.yaw+c.yaw)%360;
                if(original!=null)w.Transfer(original);
                if(w.Modular && w.tier==0 && (w.Stilted || w.Appliance && !w.onDeck))
                    shift=Max(shift,w.Natural(Terrain)-w.datum);
                edit.added.Add(w);
            }
            if(shift==int.MinValue)shift=DeckShift(edit);
            if(shift!=int.MinValue && shift!=0)
                foreach(var w in edit.added)if(w.Modular)w.datum+=shift;
            return null;
        }

        // A furnishing-only plan has no foundation to survey. Anchor it to
        // the deepest point on a receiving deck, preferring the interior to
        // a shared edge. Allowed still verifies every foot at the chosen level.
        int DeckShift(Edit edit)
        {
            int offset=int.MinValue;
            float best=.024f;
            foreach(var child in edit.added)
            {
                if(!child.NeedsDeck && !(child.Appliance && child.onDeck))continue;
                bool selfContained=false;
                foreach(var part in edit.added)
                {
                    if(!part.Decking || !part.SupportsHeight(child) || part.Distance(child.at)>=.024f)continue;
                    selfContained=true;
                    break;
                }
                if(selfContained)continue;
                foreach(var deck in State.works)
                {
                    if(!deck.Decking || deck.tier!=child.tier)continue;
                    float gap=deck.Distance(child.at);
                    if(gap>=best || edit.removed.Contains(deck))continue;
                    offset=deck.datum-child.datum;
                    best=gap;
                }
            }
            return offset;
        }
    }
}
