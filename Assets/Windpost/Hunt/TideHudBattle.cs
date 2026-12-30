using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        void TideSkills(Duel d)
        {
            int tick=CeilToInt(d.cool*10);
            if(lastSpellTick!=tick)
            {
                if(tick==0 && lastSpellTick>0)restoredAt=State.time;
                lastSpellTick=tick;
                castLabel=tick>0?(tick*.1f).ToString("F1"):"";
            }
            int activeSkill=Me.role+(UsingPad?HuntMoves.Spells.Length:0);
            if(lastSkill!=activeSkill)
            {
                lastSkill=activeSkill;
                lastFood=-1;
                skillLabel=T(UsingPad?"tidehud.padRune":"tidehud.rune",Combat.Skill(Local));
            }
            if(lastFood!=Me.supplies)
            {
                lastFood=Me.supplies;
                foodLabel=T(UsingPad?"tidehud.padCount":"tidehud.count",lastFood);
            }
            float weight=SmoothStep(0,1,combatWeight);
            float y=height-61;
            float x=width-HudInset-35;
            bool spell=d.cut==Cut.Cast;
            bool ready=d.cool<=0;
            bool flash=!ReducedMotion && State.time>=restoredAt && State.time-restoredAt<.26f;
            if(!CompactHud && weight>.001f)
            {
                var before=GUI.color;
                GUI.color=new Color(before.r,before.g,before.b,before.a*weight);
                float slide=ReducedMotion?0:(1-weight)*19;
                bool guard=d.cut==Cut.Guard;
                bool striking=HuntMoves.Swing(d.cut) && !spell;
                bool step=d.cut==Cut.Step || d.cut==Cut.Roll;
                TideKey(x-225+slide,y,13,foodLabel,Me.hp<100 && Me.supplies>0?Green:CoolLine,false);
                TideKey(x-151+slide,y,12,UsingPad?"B":"Shift",d.retry>0?CoolLine:Paper,step);
                TideKey(x-81+slide,y,guard?11:Me.weapon,guard?T("fight.brace"):T(UsingPad?"tidehud.padEquip":"tidehud.equip"),
                    guard?Green:Paper,guard || striking);
                GUI.color=before;
            }
            if(CompactHud && weight<=0 && ready)return;
            float radius=CompactHud?23:30+weight*3;
            float center=y-(CompactHud?0:8+weight*6);
            float press=spell && !ReducedMotion?1-Clamp01(d.age/PressTime):0;
            radius-=press*3;
            Color edge=flash || spell?Paper:ready?Gold:CoolLine;
            Bar(x-radius-3,center-radius-3,radius*2+6,radius*2+6,Midnight,radius+3);
            Bar(x-radius,center-radius,radius*2,radius*2,edge,radius);
            Bar(x-radius+2,center-radius+2,radius*2-4,radius*2-4,Midnight,radius-2);
            TideIcon(6+Me.role,x,center,1.47f*radius,ready?edge:CoolLine);
            if(!ready)
            {
                float progress=Clamp01(1-d.cool/HuntMoves.Cooldown);
                Bar(x-radius+3,center-13,2*radius-6,26,Midnight,4);
                Text(castLabel,x-radius,center-16,radius*2,30,19,Paper,true);
                Bar(x-radius+7,center+10,(radius-7)*2*progress,3,Gold);
            }
            if(!CompactHud && !HidePrompts)
            {
                Bar(x-38,y+15,76,25,Midnight,3);
                Text(skillLabel,x-38,y+14,76,26,15,Paper,true);
            }
            if(d.silk>0 || d.ward>0 || d.grace>0)
            {
                string message=T(d.grace>0?"tidehud.riposte":d.silk>0?"fight.web":"tidehud.ward");
                float w=MeasureText(message,16)+32;
                Bar(width-HudInset-w,y-104,w,32,Midnight,3);
                Text(message,width-HudInset-w,y-104,w,32,16,d.grace>0?Gold:Green,true);
            }
        }

        void TideKey(float x,float y,int icon,string key,Color tint,bool active)
        {
            if(active && !ReducedMotion)y-=4;
            if(active)Bar(x-27,y-34,54,54,Gold,27);
            Bar(x-25,y-32,50,50,Midnight,25);
            TideIcon(icon,x,y-8,36,active?Gold:tint);
            if(HidePrompts)return;
            float w=Max(37,MeasureText(key,15)+14);
            Bar(x-w*.5f,y+15,w,25,Midnight,3);
            Text(key,x-w*.5f,y+14,w,26,15,Paper,true);
        }

        internal void TideBoss(QuayEnemy foe,EnemyProfile spec)
        {
            bool small=CompactHud;
            float w=small?268:385;
            float x=(width-w)*.5f,y=online && !HideIdentity && !small?75:29;
            float hp=Clamp01(foe.hp/spec.life);
            Bar(x-10,y,w+20,small?43:65,Midnight,3);
            Sigil(x+11,y+17,27,Gold);
            if(!HideNames)Text(T(spec.name),x+32,y+1,w-138,31,20,Paper,false,true);
            Text(T("tidehud.hp",CeilToInt(foe.hp),CeilToInt(spec.life)),x+w-108,y+2,108,30,16,Paper,true);
            Bar(x,y+33,w,6,Teal);
            Bar(x,y+33,w*hp,6,Saltspray);
            if(!small)
            {
                string status=foe.wind>0?T("fight.warn"):foe.stun>0?T("fight.reef"):foe.rooted>0?
                    T("tidehud.locked"):foe.burning>0?T("tidehud.burn"):foe.armor>0?T("fight.armor"):T("tidehud.cracked");
                bool winding=foe.wind>0;
                Color tint=winding?Saltspray:Gold;
                Text(status,x,y+40,74,24,15,tint);
                float fill=winding?1-foe.wind/spec.prepare:foe.armor/spec.armor;
                Bar(x+70,y+51,w-70,3,Teal);
                Bar(x+70,y+51,(w-70)*Clamp01(fill),3,tint);
            }
            if(badgeCount<badges.Length)badges[badgeCount++]=new Rect(x-13,y-4,w+26,small?51:73);
        }

        internal void TideImpact(Vector3 at,string message,Impact effect,Color tint,float t)
        {
            if(HideDamage || string.IsNullOrEmpty(message))return;
            bool guard=effect==Impact.Parry || effect==Impact.Dodge || effect==Impact.Block;
            bool heavy=effect==Impact.Break || effect==Impact.Finish || effect==Impact.Weak;
            Color hue=guard?Green:heavy?Gold:effect==Impact.Hurt?Saltspray:tint;
            float u=Clamp01(t/.61f);
            Color prior=GUI.color;
            GUI.color=new Color(prior.r,prior.g,prior.b,prior.a*SmoothStep(0,1,u*4));
            WorldTag(at,message,hue,-1,true,heavy?23:guard?19:18);
            GUI.color=prior;
        }

        void WorldTag(Vector3 point,string text,Color tint,float ratio,bool impact,int size)
        {
            if(string.IsNullOrEmpty(text) || badgeCount>=badges.Length)return;
            var p=Eye.WorldToScreenPoint(point);
            if(p.z<.1f || p.z>42)return;
            if(p.z>4.5f && Combat.Covered(Eye.transform.position,Vector3.MoveTowards(point,Eye.transform.position,.13f)))return;
            float x=p.x/scale,y=height-p.y/scale;
            if(ratio>=0 && y>=-105)y=Max(y,122);
            if(y<106 || y>height-78 || x<16 || x>width-16)return;
            float w=Clamp((impact?18:28)+MeasureText(text,size),ratio>=0?107:43,440);
            x=Clamp(x,8+w*.5f,width-8-w*.5f);
            if(impact)
            {
                float side=x<width*.5f?-1:1;
                x=Clamp(x+side*(56+w*.5f),w*.5f+8,width-w*.5f-8);
                y-=32;
            }
            for(int attempt=0;attempt<9;attempt++)
            {
                int row=attempt%2==0?attempt/2:-(attempt+1)/2;
                float yy=y+row*36;
                if(yy<119 || yy>height-(Building?207:148))continue;
                var box=new Rect(x-w*.5f-2,yy-17,w+4,35);
                if(Reserved(box))continue;
                badges[badgeCount++]=box;
                if(impact)
                {
                    Bar(x-w*.5f,yy-15,w,31,Midnight,5);
                    Text(text,x-w*.5f,yy-17,w,34,size,tint,true);
                    return;
                }
                Bar(x-w*.5f,yy-15,w,30,Dark,3);
                Text(text,x-w*.5f+2,yy-16,w-4,29,size,tint,true);
                if(ratio>=0)
                {
                    Bar(x-w*.5f+3,yy+11,w-6,4,Teal,1);
                    Bar(x-w*.5f+3,yy+11,(w-6)*Clamp01(ratio),4,tint,1);
                }
                else Bar(x-2,yy+13,4,4,Gold,2);
                return;
            }
        }

        bool Reserved(Rect box)
        {
            if(!HideNotifications && toastTime>0 && box.Overlaps(new Rect(HudInset,ToastY,435,85)))return true;
            if(!HideNotifications && Reading && !HudLight && box.Overlaps(new Rect(HudInset,ToastY,350,198)))return true;
            if((Me.boat || Building) && box.xMin<380 && box.yMin<185)return true;
            if((Me.recorded || Me.tide) && box.xMin<316 && box.yMin<148)return true;
            if(!HudLight && InsetVisible && box.xMax>width-156 && box.yMin<152)return true;
            if(Building && box.xMax>width-374 && box.yMin<241)return true;
            if(!Building && !cutaway)
            {
                Vector3 head=Eye.WorldToScreenPoint(Me.pos+Vector3.up*1.46f);
                if(head.z>.1f && box.Overlaps(new Rect(head.x/scale-50,height-head.y/scale-45,100,93)))return true;
            }
            for(int i=0;i<badgeCount;i++)if(box.Overlaps(badges[i]))return true;
            return false;
        }
    }
}
