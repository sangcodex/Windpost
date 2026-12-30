using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Progress belongs to the shared voyage. Recorded sounds still belong
    // to the hunter who stood at the reed and used the echo rune.
    [Serializable]
    public struct SeaLetter
    {
        public int seen,reader,singer,keeper;
        public bool piped,letter,answered,lamp,ebb;
        public float fence,opened,recorded,lifted;

        public bool Valid(float time)
        {
            if((uint)seen>=8 || (uint)reader>1 || (uint)singer>1 || (uint)keeper>1 ||
                !(fence>=0 && fence<=1 && recorded>=0 && recorded<=time && opened>=0 && opened<=time &&
                  lifted>=0 && lifted<=time))return false;
            if(piped && (seen&1)==0 || !piped && recorded!=0 || letter && (seen&2)==0)return false;
            if(answered && (!letter || !piped || seen!=7) || !answered && opened!=0)return false;
            return lamp?answered && lifted>=opened:lifted==0;
        }

        internal int Stage=>!piped?0:!letter?1:!lamp?2:3;
        internal bool Heard(Hunter h)=>h.recorded && h.voice==Voice.Whistle;
        internal float Lid(float t)=>answered?Field.Smooth(.04f,1.05f,t-opened):0;
        internal bool Open=>ebb && fence>=.993f;
        internal bool HasPipe=>piped && letter;
    }

    internal sealed partial class Roadstead
    {
        ref SeaLetter Reply=>ref S.reply;
        internal bool ReefOpen=>Reply.Open;
        internal bool InsideArch(Vector3 point)
        {
            var p=Atolls.Local(point.Flat(),Atolls.Eye);
            float threshold=Reply.fence>.015f?.969f:.437f;
            return point.y<1.51f && Abs(p.x)<1.66f && p.y>=-3.89f && p.y<threshold;
        }

        internal void RestoreTideDoor()
        {
            SetTideDoor(Reply.fence);
            ReadLetter();
        }

        void UpdateIslets(float dt)
        {
            ref var note=ref Reply;
            bool occupied=false;
            foreach(var h in S.players)
            {
                if(!h.active || h.pos.y>12)continue;
                int i=Atolls.Near(h.pos.Flat(),11);
                if(i<0)continue;
                note.seen|=1<<i;
                if(i==Atolls.Eye && !h.boat && InsideArch(h.pos))occupied=true;
            }
            float level=g.Tides.Ocean;
            if(level<=-.28f)note.ebb=true;
            else if(level>=-.24f)note.ebb=false;
            // Players already behind the gate can always retreat on a rising
            // tide. A late join or a restore inside the arch also opens it.
            bool hold=occupied || note.ebb;
            note.fence=MoveTowards(note.fence,hold?1:0,dt*(hold?.811f:.614f));
            SetTideDoor(note.fence);
        }

        static bool ByInstrument(Hunter h,int i,out Vector2 p)
        {
            p=Atolls.Local(h.pos.Flat(),i);
            if(h.boat || h.AtRest || h.scrambling || h.swimming || !h.ground || h.hp<=0 || Abs(p.x)>1.07f)return false;
            return i switch
            {
                Atolls.Horn=>Abs(h.pos.y-.6f)<.19f && p.y>=.42f && p.y<=1.668f,
                Atolls.Post=>Abs(h.pos.y-.6f)<.15f && p.y<-.136f && p.y>=-1.289f,
                _=>p.y>=-2.74f && p.y< -1.753f && Abs(h.pos.y-.18f)<.17f
            };
        }

        internal bool ReadAtoll(int seat)
        {
            var h=S.players[seat];
            int i=Atolls.Near(h.pos.Flat(),5);
            if(i<0 || !ByInstrument(h,i,out _) || S.fight.duel[seat].cut!=Cut.Idle)return false;
            ref var note=ref Reply;
            note.seen|=1<<i;
            switch(i)
            {
                case Atolls.Horn:
                    Attend(seat,reed.position,Chore.Reach);
                    g.Notify(seat,note.piped?"cays.pipe":"cays.marks");
                    break;
                case Atolls.Post:
                    Attend(seat,letters.position,Chore.Letter);
                    if(!note.letter)
                    {
                        note.letter=true;
                        note.reader=seat;
                        g.Sound("paper",.821f);
                        g.Notify(seat,"cays.envelope");
                    }
                    else g.Notify(seat,note.piped?"cays.copy":"cays.smudge");
                    break;
                default:
                    if(note.lamp){g.Notify(seat,"cays.reply");return true;}
                    if(!note.Open || g.Tides.Ocean>=-.24f){g.Notify(seat,"cays.wait");return true;}
                    if(!note.HasPipe){g.Notify(seat,note.piped?"cays.incomplete":"cays.missing");return true;}
                    if(note.Lid(Now)<.98f){g.Notify(seat,note.answered?"cays.prompt":"cays.shell");return true;}
                    if(S.oreBank>HuntState.MaxStock-2){g.Notify(seat,"gear.full");return true;}
                    Attend(seat,amber.position,Chore.Gather);
                    note.lamp=true;
                    note.lifted=Now;
                    note.keeper=seat;
                    S.oreBank+=2;
                    g.Notify(seat,"cays.gift");
                    break;
            }
            return true;
        }

        internal bool Pipe(int seat)
        {
            var h=S.players[seat];
            if(h.cooldown>0 || h.hp<=0 || h.rope.hooked || h.pole.Active || S.fight.duel[seat].cut!=Cut.Idle)return false;
            ref var note=ref Reply;
            if(h.boat)
            {
                if(!note.HasPipe || !S.tide.belayed || h.recorded)return false;
                g.Wilds.Record(seat,Voice.Whistle);
                h.cooldown=1.42f;
                return true;
            }
            int i=Atolls.Near(h.pos.Flat(),5);
            if(i<0 || !ByInstrument(h,i,out _))return false;
            if(i<Atolls.Eye)
            {
                if(i==Atolls.Post && !note.HasPipe)return false;
                note.piped=true;
                note.seen|=1<<i;
                note.recorded=Now;
                g.Wilds.Record(seat,Voice.Whistle);
                Attend(seat,i==Atolls.Horn?reed.position:letters.position,Chore.Signal);
                h.cooldown=1.38f;
                g.Notify(seat,note.letter?"cays.full":"cays.kept");
                return true;
            }
            if(note.lamp || note.answered)return false;
            if(!note.Open || g.Tides.Ocean>=-.24f){g.Notify(seat,"cays.wait");return true;}
            if(!note.HasPipe){g.Notify(seat,note.piped?"cays.incomplete":"cays.missing");return true;}
            if(!note.Heard(h)){g.Notify(seat,"cays.wrong");return true;}
            g.Wilds.Play(seat);
            note.answered=true;
            note.singer=seat;
            note.opened=Now;
            Attend(seat,amber.position,Chore.Signal);
            g.Notify(seat,"cays.opened");
            return true;
        }

        string IsletHint(Hunter h)
        {
            int i=Atolls.Near(h.pos.Flat(),9);
            if(i<0 || h.AtRest || h.hp<=0 || h.pos.y>3.1f || h.pole.Active)return null;
            if(h.boat)return S.tide.belayed?g.T("cays.land"):null;
            ref var letter=ref Reply;
            if(ByInstrument(h,i,out var p))
            {
                if(i==Atolls.Horn)return g.T("cays.tune");
                if(i==Atolls.Post)return g.T(!letter.letter?"cays.read":letter.piped?"cays.hook":"cays.again");
                if(letter.lamp)return g.T("cays.end");
                if(!letter.Open)return g.T("cays.back");
                if(!letter.HasPipe)return g.T(letter.piped?"cays.incomplete":"cays.missing");
                if(letter.answered)return g.T(letter.Lid(Now)<.98f?"cays.prompt":"cays.take");
                return g.T(letter.Heard(h)?"cays.sing":"cays.wrong");
            }
            if(Abs(p.x)<1.21f && p.y>-.7f && p.y<=4.22f)
            {
                if(i==Atolls.Post)return g.T("cays.ahead");
                if(i==Atolls.Eye && !letter.Open && !InsideArch(h.pos))return WaitForWater();
                if(i==Atolls.Eye)return g.T(letter.ebb?"cays.pass":"cays.back");
            }
            return null;
        }

        int waitShown=-1;
        string holdOn;
        float projected=-1;
        string WaitForWater()
        {
            if(projected==S.tide.clock && holdOn!=null)return holdOn;
            projected=S.tide.clock;
            int seconds=0;
            while(seconds<253 && g.Tides.ForecastOcean(seconds)>-.28f)seconds++;
            if(waitShown!=seconds)
            {
                waitShown=seconds;
                holdOn=seconds>0?g.T("cays.slow",seconds):g.T("cays.lower");
            }
            return holdOn;
        }
    }
}
