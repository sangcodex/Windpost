using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        readonly GUIContent measure=new GUIContent();
        int shownRole=-1,shownWeapon=-1,shownLevel=-1,shownLife=-1,shownStep=-1,shownGoal=-1;
        string actionKeys,identity,lifeText,goalText,chapterStep;
        float MeasureText(string value,int size)
        {
            measure.text=value;
            return Face(size).CalcSize(measure).x;
        }

        void SyncText()
        {
            UpdateLog();
            if(Me.role!=shownRole || Me.weapon!=shownWeapon || Me.level!=shownLevel)
            {
                shownRole=Me.role;
                shownWeapon=Me.weapon;
                shownLevel=Me.level;
                actionKeys=T("hint",Combat.Skill(Local));
                identity=T("status",T("role."+shownRole),Combat.Weapon(Local),shownLevel-1);
            }
            if(shownLife!=CeilToInt(Me.hp))
            {
                shownLife=CeilToInt(Me.hp);
                lifeText=shownLife.ToString();
            }
            if(State.stage!=shownStep)
            {
                shownStep=State.stage;
                chapterStep=shownStep.ToString("D2")+"   /   "+T("chapter");
            }
            int goal=CurrentLead();
            if(goal!=shownGoal)
            {
                shownGoal=goal;
                goalText=T("goal."+goal);
            }
        }

        int CurrentLead()
        {
            var s=State;
            if(s.stage==7 && !Inside && Tides.Sealed && !Tides.Managed)return 11;
            if(s.stage==8 && !Tides.Managed)return 12;
            if(s.stage==9 && s.keep.under.inlet)return 13;
            if(s.stage<10)return s.stage;
            var u=s.keep.under;
            if(u.delivered)return 10;
            if(u.finds==15)return 18;
            if((u.finds&7)==7)
            {
                if(u.unlatched>0)return 17;
                if(Me.recorded && Me.voice==Voice.Well)return 16;
                return 15;
            }
            if(u.inlet)return 13;
            if(Inside || u.finds!=0)return 14;
            return 10;
        }

        string BoatLog()
        {
            float depth=Tides.BoatDepth;
            var tide=State.tide;
            string tag=depth<-.012f?T("ship.stranded"):tide.belayed?T(Tides.Moored?"ship.moor":"ship.anchor"):
                T("ship.moving",Abs(tide.knots));
            return T("ship.status",tide.hull,Max(0,depth),tag);
        }

        void Aim()
        {
            if(Me.boat || Me.hp<=0 || Me.AtRest || Me.stowed || Me.pole.Active || Building || Inside)return;
            var d=State.fight.duel[Local];
            if(!HuntMoves.Missile(Me.weapon))return;
            bool locked=Combat.Sight(Local,yaw,out var at);
            var point=Eye.WorldToScreenPoint(at);
            if(point.z<0)return;
            float x=point.x/scale,y=height-point.y/scale;
            float gap=d.cut==Cut.Draw?Lerp(13,5,d.charge):10;
            var inkColor=locked?Gold:Paper;
            for(int i=-1;i<=1;i+=2)
            {
                Bar(x+i*gap-4,y-1,8,2,inkColor);
                Bar(x-1,y+i*gap-4,2,8,inkColor);
            }
            if(locked)Bar(x-2,y-2,4,4,Gold,2);
        }
    }
}
