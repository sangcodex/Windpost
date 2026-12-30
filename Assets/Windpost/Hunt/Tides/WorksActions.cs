using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        sealed class Edit
        {
            public int seat,revision,oldDock,oldWinch;
            public readonly List<Wharf> added=new List<Wharf>();
            public readonly List<Wharf> removed=new List<Wharf>();
            public int[] places,fittings;
            public Vector2 boat,berth;
            public float heading,committed;
            public bool belayed;
            public Edit prior;
            public int cost
            {
                get
                {
                    int n=0;
                    foreach(var w in added)n+=w.Cost;
                    foreach(var w in removed)n-=w.Cost;
                    return n;
                }
            }
            public void Reset(int index)
            {
                seat=index;
                added.Clear();
                removed.Clear();
            }
        }
        Edit undo;

        static Wharf Piece(WorksInput c)=>new Wharf
        {
            at=c.at,type=(Works)c.kind,yaw=c.yaw,dye=c.dye,lift=c.lift,
            datum=c.datum,tier=c.tier,onDeck=c.onDeck
        };

        void Execute(int i,WorksInput c)
        {
            if(!c.Safe){game.Notify(i,"works.invalid");return;}
            if(game.State.players[i].pos.y>64 || game.State.players[i].boat && c.command!=3 && c.command!=17)return;
            if(c.command==4){Undo(i);return;}
            if(c.command==15 || c.command==16){Leaf(i,c);return;}
            if(!Within(i,c.at)){game.Notify(i,"works.range");return;}
            if(c.command==5){Name(i,c.at,null);return;}
            if(c.command==9)
            {
                if(WaterName.Valid(c.title))Name(i,c.at,c.title);
                else game.Notify(i,"works.badname");
                return;
            }
            if(c.command==10){Stock(i,c.at);return;}
            if(c.command==7){Survey(i,c);return;}
            var edit=new Edit{seat=i};
            if(c.command==8 || c.command==11 || c.command==14)
            {
                string problem=Print(edit,c);
                if(problem!=null){game.Notify(i,problem);return;}
                CommitIfSound(edit);
                return;
            }
            var existing=c.target>0?ById(c.target):null;
            if(c.command==3 || c.command==17)
            {
                if(existing==null || !existing.Hinged || existing.Distance(c.at)>1.5f || !Within(i,existing.at))
                {game.Notify(i,"works.nogate");return;}
                if(Rider(i).boat && !existing.Sluice && existing.type!=Works.Drawbridge)
                {game.Notify(i,"works.pilot");return;}
                if(c.command==17)
                {
                    if(!existing.Sluice || existing.Setting!=c.basis)
                    {game.Notify(i,"locks.already");return;}
                    Switch(i,existing,c.kind);
                }
                else Switch(i,existing);
                return;
            }
            if(c.command==13)
            {
                if(existing==null || existing.Distance(c.at)>1.5f || !Within(i,existing.at))
                {game.Notify(i,"works.empty");return;}
                if(!existing.Serviceable){game.Notify(i,"works.sound");return;}
                if(!game.State.freeCraft && game.State.wood<1){game.Notify(i,"works.cost");return;}
                existing.wear=0;
                if(!game.State.freeCraft)game.State.wood--;
                State.Changed();
                undo=null;
                game.State.players[i].Act(Chore.Hammer);
                game.Sound("build",1.17f);
                game.Notify(i,game.State.freeCraft?"craft.repaired":"works.patched");
                return;
            }
            if(c.command==2 || c.command==6 || c.command==12)
            {
                if(existing==null || c.command!=6 && existing.Distance(c.at)>1.5f)
                {game.Notify(i,"works.empty");return;}
                if(c.command==6 && c.target<=0)return;
                edit.removed.Add(existing);
            }
            if(c.command==1 || c.command==6 || c.command==12)
            {
                var w=Piece(c);
                if(c.command!=1)
                {
                    if(!ConvertTo(existing.type,w.type))return;
                    if(c.command==12)
                    {
                        w=existing.Copy();
                        w.dye=c.dye;w.type=(Works)c.kind;
                    }
                    w.Transfer(existing);
                }
                edit.added.Add(w);
            }
            if(edit.removed.Count!=0 || edit.added.Count!=0)CommitIfSound(edit);
        }

        void CommitIfSound(Edit edit)
        {
            string error=Allowed(edit);
            if(error!=null){game.Notify(edit.seat,error);return;}
            edit.oldDock=State.dock;
            edit.oldWinch=State.winch;
            edit.boat=Boat;
            edit.heading=State.heading;
            edit.belayed=State.belayed;
            edit.committed=game.State.time;
            if(undo!=null && undo.seat==edit.seat && undo.revision==State.revision)
            {
                edit.prior=undo;
                Edit cursor=undo;
                for(int n=1;n<15 && cursor.prior!=null;n++)cursor=cursor.prior;
                cursor.prior=null;
            }
            bool wasSealed=Sealed;
            if(edit.removed.Count!=0)edit.places=new int[edit.removed.Count];
            for(int k=0;k<edit.removed.Count;k++)
            {
                var item=edit.removed[k];
                if(edit.added.Count==0)State.Refit(item,true,ref edit.fittings);
                if(edit.added.Count==0 || item.at!=edit.added[k].at)State.Vacate(item);
                edit.places[k]=State.works.IndexOf(item);
                State.works.RemoveAt(edit.places[k]);
                if(State.dock==item.id)State.dock=0;
                if(State.winch==item.id)State.winch=0;
            }
            // Replacements preserve their order through Print, including
            // when a whole port is moved or two piers exchange positions.
            for(int i=0;i<edit.added.Count;i++)
            {
                var w=edit.added[i];
                w.id=State.next++;
                State.works.Add(w);
                if(edit.removed.Count==0)
                {
                    State.Refit(w,false,ref edit.fittings);
                    continue;
                }
                var old=edit.removed[i];
                bool same=w.SameBerth(old);
                if(old.id==edit.oldWinch && same && w.Sluice)State.winch=w.id;
                if(old.id!=edit.oldDock || !w.Marina)continue;
                State.dock=w.id;
                if(same)continue;
                State.boat=edit.berth;
                State.heading=w.yaw;
                State.belayed=true;
            }
            ReconcileBoat();
            if(!game.State.freeCraft)game.State.wood-=edit.cost;
            edit.revision=State.Changed();
            undo=edit;
            grid.Rebuild(State);
            Refresh();
            game.State.players[edit.seat].Act(Chore.Hammer);
            game.Sound("build",edit.cost<0?.7f:1);
            game.Notify(edit.seat,!wasSealed && Sealed?"works.sealed":edit.cost<0?
                game.State.freeCraft?"craft.reclaimed":"works.remove":"works.complete");
        }

        void Undo(int i)
        {
            if(undo==null || undo.revision!=State.revision || undo.seat!=i ||
               State.pilot>=0 || State.towing>0 || !game.State.freeCraft && (uint)(game.State.wood+undo.cost)>HuntState.MaxStock)
            {game.Notify(i,"works.noundo");return;}
            bool returnBoat=State.dock!=undo.oldDock && undo.oldDock!=0;
            bool Free(List<Wharf> parts,bool leavingBerth=false)
            {
                foreach(var w in parts)if(!Within(i,w.at) || Occupied(w,leavingBerth))return false;
                return true;
            }
            if(!Free(undo.added) || !Free(undo.removed,returnBoat)){game.Notify(i,"works.obstructed");return;}
            proposal.Clear();
            proposal.AddRange(State.works);
            foreach(var w in undo.added)
                if(!proposal.Remove(w)){game.Notify(i,"works.noundo");return;}
            for(int k=undo.removed.Count-1;k>=0;k--)
            {
                var index=undo.places[k];
                if((uint)index>proposal.Count){game.Notify(i,"works.noundo");return;}
                proposal.Insert(index,undo.removed[k]);
            }
            if(!Wharf.Sound(proposal)){game.Notify(i,"works.bearing");return;}
            if(returnBoat && (!Channel(undo.boat,undo.heading,proposal) || !SwimmersClear(undo.boat,undo.heading)))
            {game.Notify(i,"works.harbour");return;}
            if(undo.fittings!=null)State.fittings=undo.fittings;
            float elapsed=Max(0,game.State.time-undo.committed);
            foreach(var w in undo.removed)w.netDelay=Max(0,w.netDelay-elapsed);
            State.works.Clear();
            State.works.AddRange(proposal);
            if(State.dock!=undo.oldDock)
            {
                State.dock=undo.oldDock;
                State.boat=undo.boat;
                State.heading=undo.heading;
                State.belayed=undo.belayed;
            }
            ReconcileBoat();
            State.winch=undo.oldWinch;
            if(!game.State.freeCraft)game.State.wood+=undo.cost;
            State.Changed();
            grid.Rebuild(State);
            Refresh();
            undo=undo.prior;
            if(undo!=null)undo.revision=State.revision;
            game.Notify(i,"works.undo");
        }

        WaterName Named(int basin)
        {
            foreach(var n in State.names)if(grid.Basin(n.at)==basin)return n;
            return null;
        }

        void Name(int i,Vector2 at,string title)
        {
            if(!grid.Inside(at)){game.Notify(i,"works.notsealed");return;}
            var entry=Named(grid.Basin(at));
            if(entry==null)
            {
                if(State.names.Count==64)State.names.RemoveAt(0);
                entry=new WaterName{at=at};
                State.names.Add(entry);
            }
            else if(title==null)entry.name=(entry.name+1)%8;
            entry.title=title;
            game.Notify(i,"works.named");
        }
    }
}
