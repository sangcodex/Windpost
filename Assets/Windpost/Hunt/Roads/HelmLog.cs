using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    internal sealed partial class Roadstead
    {
        internal string Record(int j)=>g.T(Records[j]);
        internal bool LedgerVisible=>AtCounter(Local(Me.pos)) && InOffice(Me.pos);
        internal string ParcelTip(int j)=>goods[j];
        internal static Vector3 SaltPoint(int which=1,float reach=1.78f)=>WorldAt(which*9,0,WharfHead+reach);
        internal static readonly Vector2 Approach=new(67,26);
    }

    public sealed partial class HuntGame
    {
        string roadStep,roadGoal,navText;
        int roadPage=-1,navMeters=-1;
        string bearingKey;
        static int ImpressionCount(int mask)
        {
            int n=0;
            while(mask>0){n++;mask&=mask-1;}
            return n;
        }

        void UpdateLog()
        {
            var b=State.registry;
            var p=Me.pos.Flat();
            bool here=Roadstead.Ahead(p) && !Me.boat;
            bool off=!Roadstead.Mainland(p);
            if(Inside || Building || Me.AtRest || !off && (!Me.boat || State.stage<7))
            {
                roadPage=-1;
                roadStep=roadGoal=null;
                return;
            }
            int load=b.Cargo(Local);
            int page=(here?7:0)+load+(b.met?28:0)+(b.found?56:0)+b.sealedAt*128;
            if(!here && OldWay)page+=(1+State.reply.Stage)*8192;
            if(roadPage==page)return;
            roadPage=page;
            roadStep=here?T("roles.island",ImpressionCount(b.sealedAt)):T("roles.fierce");
            if(!here)
            {
                if(OldWay)
                {
                    roadStep=T("cays.signal",State.reply.Stage);
                    roadGoal=T("cays.seek."+State.reply.Stage);
                }
                else roadGoal=T(b.met?"roles.west":"roles.aboard");
                return;
            }
            if(load>0)roadGoal=T("roles.gauntlet",Roads.Record(load-1));
            else roadGoal=T(b.found?"roles.master":b.sealedAt==63?"roles.lower":b.met?"roles.track":"roles.search");
        }

        static Color Pennant(int j)=>j switch
        {
            0=>new Color32(255,175,143,255),1=>new Color32(255,215,129,255),
            2=>new Color32(177,238,124,255),3=>new Color32(234,175,248,255),
            4=>new Color32(255,195,109,255),_=>new Color32(129,220,251,255)
        };

        void BillOfLading(float x,float y)
        {
            var b=State.registry;
            int held=b.Cargo(Local);
            for(int j=0;j<Roadstead.Berths;j++)
            {
                int mask=1<<j;
                bool filled=(mask&b.sealedAt)!=0;
                bool local=j==held-1;
                bool read=(mask&b.drawers)!=0;
                float row=y-11+j*39;
                var color=Pennant(j);
                Bar(x+4,row+6,4,24,color,2);
                Text(Roads.Record(j),x+19,row,123,36,17,color);
                Text(T(filled?"roles.landed":local?"roles.here":b.Cargo(1-Local)==j+1?
                    "roles.together":read?"roles.inspection":"roles.future"),x+146,row,116,36,16,filled?Green:local?Gold:Paper);
                string result=filled?T("roles.file."+j):T("roles.job."+j);
                Text(result,x+256,row,592,36,16,Paper);
            }
            Bar(x+4,y+228,837,1,Green);
            Text(T(b.found?"roles.seventh":b.sealedAt==63?"roles.last":b.met?"roles.clue":"roles.plan"),x+6,y+234,840,37,17,Gold);
            Text(T("roles.already",ImpressionCount(b.sealedAt)*3),x+6,y+275,840,28,16,Green);
        }

        void PassageMarks()
        {
            if(Me.hp<=0 || Inside || Me.AtRest || Me.pole.Active)return;
            var b=State.registry;
            var p=Me.pos.Flat();
            bool here=Roadstead.Ahead(p);
            if(Me.boat || !here && !Roadstead.Mainland(p))
            {
                bool pins=State.markOwner>=0 && State.marker.y<10 && (State.marker.Flat()-p).sqrMagnitude>25;
                if(pins)Course(State.marker.Flat(),"roles.wanted");
                else if(OldWay && State.reply.Stage<3)SailingCourse(p);
                else if(!b.met && State.stage>=7 && !here)Course(Roadstead.Approach,"roles.isles");
                else if(!Roadstead.Mainland(p) && b.met)Course(new Vector2(6,24),"roles.home");
            }
            if(!here)return;
            if(Roads.InOffice(Me.pos))
            {
                if(b.met && !b.found && !Roads.LedgerVisible)
                    Label(Roadstead.OfficeAt(Roadstead.CabinetX,Roadstead.CabinetZ+.42f)+Vector3.up*2.46f,T("roles.draw"),Gold);
                return;
            }
            if(Me.boat)
            {
                int j=Roadstead.Closest(Roadstead.Lane(p).x);
                if((Roadstead.BerthAt(j).Flat()-p).sqrMagnitude>16)
                    Label(Roadstead.BerthAt(j)+Vector3.up*1.149f,T("roles.pier",Roads.Record(j)),Pennant(j));
                return;
            }
            int load=b.Cargo(Local)-1;
            if(load>=0)
            {
                bool low=load==2 && !Me.tide;
                if(low)
                {
                    Vector3 stair=Roadstead.SaltPoint(Roadstead.Lane(p).x<0?-1:1);
                    if((p-stair.Flat()).sqrMagnitude>3.37f)Label(stair+Vector3.up*1.56f,T("roles.dry"),Green);
                }
                var table=Roadstead.CounterAt(load);
                if(!low && (p-table.Flat()).sqrMagnitude>3.81f)
                    Label(Roads.Shop(load).position+Vector3.up*3.37f,T("roles.station",Roads.Record(load)),Pennant(load));
            }
            else if(!b.met || b.sealedAt==63 && !b.found)
                Label(Roadstead.OfficeAt(0,4.98f)+Vector3.up*3.7f,T("roles.printer"),Gold);
            else if(b.sealedAt<63)
            {
                int nearest=-1;
                float best=21*21;
                for(int i=0;i<Roadstead.Berths;i++)
                {
                    if((b.sealedAt&(1<<i))!=0 || b.Cargo(1-Local)==i+1)continue;
                    float sq=(p-Roadstead.StackAt(i).Flat()).sqrMagnitude;
                    if(sq>best)continue;
                    nearest=i;best=sq;
                }
                if(nearest>=0 && best>1.75f)
                    Label(Roadstead.Sheaf(nearest)+Vector3.up*1.44f,T("roles.pack",Roads.Record(nearest)),Pennant(nearest));
            }
        }

        void Course(Vector2 p,string name)
        {
            Vector2 delta=p-Me.pos.Flat();
            int metres=RoundToInt(delta.magnitude);
            if(metres<4)return;
            if(bearingKey!=name || metres!=navMeters)
            {
                bearingKey=name;navMeters=metres;
                navText=T("roles.direction",T(name),metres);
            }
            float heading=Atan2(delta.x,delta.y)*Rad2Deg;
            float turn=DeltaAngle(yaw,heading)*Deg2Rad;
            float text=MeasureText(navText,16);
            float x=width*.5f-(text+63)*.5f;
            float y=online?71:29;
            Bar(x,y,text+63,34,Dark,8);
            Text(navText,x+44,y,text+6,34,16,Paper);
            var center=new Vector2(x+21,y+17);
            var direction=new Vector2(Sin(turn),-Cos(turn));
            var wing=new Vector2(-direction.y,direction.x)*5;
            var tip=center+direction*10;
            var back=center-direction*4;
            var ink=Abs(turn)<.16f?Green:Gold;
            Leader(back-wing,tip,ink,2.56f);
            Leader(back+wing,tip,ink,2.56f);
            Leader(tip,center-direction*10,ink,2.56f);
        }
    }
}
