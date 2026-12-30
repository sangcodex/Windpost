using System;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class TideState
    {
        public StormWatch storm;
    }

    // One integer tick is one water step. Host, joiners and tape restores use
    // this same clock to interpret the wave front, warnings and final receipt.
    [Serializable]
    public struct StormWatch
    {
        internal const int Hz=(int)(1/TideGrid.Step),Warning=84*Hz,Crest=Warning+17*Hz,
            Blow=Crest+8*Hz,Fall=Crest+22*Hz,End=Fall+18*Hz,Rest=240*Hz,Goal=16;
        internal const float Limit=1.05f,Chop=.24f;
        public int serial,settled,tick,rest,severity,cut;
        public bool bell,broken;
        public int sampled,basins,berths,pens,wear,strike,nets;
        public int grade,timber,fish;
        public int natural,needed,rain;

        internal bool Active=>serial>settled;
        internal bool WarningOnly=>Active && tick<Warning;
        internal bool AtCrest=>Active && tick>=Crest && tick<Fall;
        internal bool Diverted=>broken && cut<=Warning;
        internal bool ShowResult=>rest>Rest-11*Hz;
        internal float ETA=>WarningOnly?(Warning-tick)*TideGrid.Step:0;
        internal float Peak=>severity switch {1=>.58f,2=>.75f,3=>.95f,_=>0};
        int Score=>pens>=Goal?3:berths>=Goal?2:sampled>=11 && (bell || basins>=11)?1:0;
        int TimberGrant=>grade>=2?severity+(bell?2:1):0;
        int FishGrant=>grade>=3?severity==3?2:1:0;
        static float Rise(int at)=>SmoothStep(0,1,(at-Warning)/(float)(Crest-Warning));

        internal float Envelope
        {
            get
            {
                if(!Active || tick<Warning)return 0;
                if(tick<Fall)return Rise(tick);
                return SmoothStep(broken?Rise(cut):1,0,(tick-Fall)/(float)(End-Fall));
            }
        }

        internal float Power=>Clamp01(Envelope*(.46f+.18f*severity));
        internal float Surface(float clock)
        {
            float tide=TideGrid.Ocean(clock);
            if(!Active || tick<Warning)return tide;
            // A small secondary pulse lets a marginal crest spill intermittently.
            float top=Peak-.012f+.012f*Cos(clock*1.19f);
            return Lerp(tide,top,Envelope);
        }

        internal bool Begin(int level)
        {
            if(level<1 || level>3 || Active || rest>0 || serial==int.MaxValue)return false;
            serial++;
            tick=rain=sampled=basins=berths=pens=wear=strike=nets=0;
            severity=level;
            cut=0;
            bell=broken=false;
            return true;
        }

        internal bool Break()
        {
            if(!Active || tick>=Fall)return false;
            cut=tick;
            broken=true;
            tick=Fall;
            return true;
        }

        internal void Advance()
        {
            if(Active)
            {
                if(tick<End)tick++;
                if(AtCrest && tick%Hz==0)sampled++;
            }
            else if(rest>0)rest--;
        }

        // The reward is one ledger entry per event, however many piers, bells,
        // occupants or rebuilds happen to contribute to each of its samples.
        internal bool Settle(HuntState state)
        {
            if(!Active || tick!=End)return false;
            settled=serial;
            rest=Rest;
            grade=Score;
            timber=Min(TimberGrant,HuntState.MaxStock-state.wood);
            fish=Min(FishGrant,HuntState.MaxStock-state.catchBank);
            state.wood+=timber;
            for(int j=0;j<fish;j++)state.catchLot.Put(ref state.catchBank,CatchKind.Copper);
            return true;
        }

        internal bool Valid()
        {
            if(serial<0 || settled<0 || serial<settled || serial-settled>1 ||
               (uint)tick>End || (uint)rest>Rest || (uint)severity>3 ||
               (uint)cut>=Fall || (uint)strike>3*severity || (uint)wear>TideState.Limit ||
               (uint)nets>TideState.Limit-wear || bell && nets>0 ||
               (uint)sampled>22 || (uint)basins>sampled || (uint)berths>basins || (uint)pens>berths ||
               (uint)grade>3 || (uint)timber>5 || (uint)fish>2 ||
               (uint)natural>3 || (uint)needed>300*Hz || (uint)rain>needed ||
               (natural>0?needed<8*Hz:needed!=0) || rest>0 && rain>0)return false;
            if(settled==0 && grade+timber+fish!=0)return false;
            if(broken?tick<Fall:cut!=0)return false;
            if(serial==0)return severity==0 && tick==0 && rest==0 && !bell && !broken &&
                strike+wear+nets+sampled==0;
            if(severity==0)return false;
            if(Active && (rest!=0 || rain!=0 || tick>=End))return false;
            if(!Active && (tick!=End || grade!=Score || timber>TimberGrant || fish>FishGrant))return false;
            int last=broken?cut:tick;
            if(last<Blow && strike+wear+nets!=0)return false;
            return sampled==(last<Crest?0:1+(Min(last,Fall-1)-Crest)/Hz);
        }
    }
}
