using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // All coordinates are in the same logical space used by the chart and build cursors.
    public sealed partial class HuntGame
    {
        static readonly Color Saltspray=new Color32(255,146,107,255);
        static readonly Color BrassLine=new Color32(198,164,106,217);
        static readonly Color Midnight=new Color32(10,26,43,237);
        static readonly Color CoolLine=new Color32(105,154,177,158);
        static readonly Color Etching=new Color32(142,190,197,32);
        const float HudInset=28,ReadoutWidth=343;
        const float PressTime=.11f,ExpandTime=.21f,RetainTime=2.75f;
        Texture2D tideMarks;
        bool marksChecked;
        float fightingUntil=-1,combatWeight,priorHealth=-1,recoveryAt=-10;
        string recoveryLabel,castLabel,foodLabel,skillLabel,actionSource,actionKey,actionLine;
        int lastSkill=-1,lastFood=-1,lastSpellTick=-1;
        float restoredAt=-10;
        bool HudCombat=>!Inside && !Building && !Me.boat && Me.hp>0 && !Me.swimming &&
            !Me.scrambling && !Me.AtRest && !Me.pole.Active;
        bool HudLight=>CompactHud || HideObjectives;

        void TideIcon(int index,float cx,float cy,float diameter,Color tint)
        {
            if(Event.current.type!=EventType.Repaint || diameter<=0 || (uint)index>=16)return;
            if(!marksChecked)
            {
                tideMarks=Resources.Load<Texture2D>("Hunt/TideMarks");
                marksChecked=true;
                if(!tideMarks)Debug.LogError("Missing TideMarks atlas");
            }
            if(!tideMarks)return;
            Color before=GUI.color;
            GUI.color=before*tint.linear;
            GUI.DrawTextureWithTexCoords(new Rect(cx-diameter*.5f,cy-diameter*.5f,diameter,diameter),tideMarks,
                new Rect(index%4*.25f,(3-index/4)*.25f,.25f,.25f),true);
            GUI.color=before;
        }

        void TideReadout()
        {
            badgeCount=0;
            if(Me.rest==Resting.Scope){WatchPaper();return;}
            SyncText();
            if(arriving && State.time<3)
            {
                if(!HudLight)ArrivalTitle();
                if(State.time<2.56f)return;
            }
            Duel d=State.fight.duel[Local];
            if(HudCombat && (d.cut!=Cut.Idle || d.chain>0 || d.grace>0 || UnderThreat()))
                fightingUntil=State.time+RetainTime;
            bool battling=HudCombat && State.time<fightingUntil && fightingUntil-State.time<=RetainTime+.1f;
            float target=battling?1:0;
            combatWeight=ReducedMotion?target:MoveTowards(combatWeight,target,
                Time.unscaledDeltaTime/(battling?ExpandTime:ExpandTime*2));
            if(!Tides.Instructions && !CompactHud)Tides.Draw();
            if(!Building)
            {
                Combat.Draw();
                if(!CompactHud && !HideNames){keep.Draw();port.Draw();Wilds.Draw();}
                if(!HudLight)PassageMarks();
            }
            Hunter mate=State.players[1-Local];
            if(mate.active && !HideIdentity && !HideNames)
                Label(mate.pos+Vector3.up*2.12f,T("mate",T("role."+mate.role)),Green,mate.hp*.01f);
            if(!HudLight && State.markOwner>=0 && (!Me.boat || (State.marker-Me.pos).sqrMagnitude>4))
                Label(State.marker+Vector3.up*1.6f,T(State.markOwner==Local?"mine":"marker"),Gold);
            TideVitals(d);
            if(HudCombat)Aim();
            if(online && !HideIdentity && !CompactHud)
            {
                string status=Host && !Link.Connected?T("voyage.inviting"):T(Link.Status)+(Host?"   /   "+config.port:"    "+Link.Ping+" ms");
                Bar(width*.5f-130,29,260,34,Dark,3);
                Text(status,width*.5f-130,29,260,34,16,Paper,true);
            }
            if(!HudLight && !Tides.Instructions && !Tides.Album)TideObjective(mate);
            if(!CompactHud)TideStores();
            if(Building)
            {
                if(Tides.Building && !Tides.Naming && !HidePrompts)BuildPalette();
                return;
            }
            if(!HudLight && !HideNotifications && toastTime<=0)ShowTicket();
            if(HudCombat)TideSkills(d);
            if(!HidePrompts)TideHints(battling);
        }

        void TideVitals(Duel d)
        {
            bool simple=CompactHud || HideIdentity;
            float x=HudInset+(simple?0:40);
            float y=simple?HudInset+11:HudInset+38;
            float length=simple?165:208;
            float start=simple?x+12:x+43;
            float fill=Clamp01(Me.hp*.01f);
            Color health=Me.hp<30?Saltspray:Green;
            Bar(x,simple?y-10:y-36,start+length+54-x,simple?37:67,Midnight,3);
            if(!simple)
            {
                Impression(soundings,new Rect(x+2,y-36,164,67),Etching);
                Bar(start,y-35,length+33,1,BrassLine);
                Text(identity,start,y-33,length+46,29,17,Paper);
                Vector2 c=new Vector2(x,y-3);
                Bar(c.x-40,c.y-40,80,80,Midnight,40);
                Sigil(c.x,c.y,85,Gold);
                Bar(c.x-32,c.y-32,64,64,BrassLine,32);
                Bar(c.x-30,c.y-30,60,60,Teal,30);
                var head=Headshot(Me.appearance);
                if(head)GUI.DrawTexture(new Rect(c.x-29,c.y-29,58,58),head,ScaleMode.ScaleAndCrop,
                    true,0,Color.white,0,29);
                else TideIcon(6+Me.role,c.x,c.y,44,Paper);
            }
            Bar(start,y,length,9,Teal,2);
            Bar(start,y,length*fill,9,health,2);
            for(int k=1;k<4;k++)Bar(start+k*length*.25f,y,2,9,Midnight);
            Text(lifeText,start+length+2,y-10,48,29,18,Paper,true);
            if(HudCombat)
            {
                Bar(start,y+14,length,3,CoolLine);
                Bar(start,y+14,length*Clamp01(1-d.cool/HuntMoves.Cooldown),3,Gold);
            }
            if(!HideDamage && ShowNumbers && priorHealth>0 && Me.hp>priorHealth)
            {
                recoveryAt=State.time;
                recoveryLabel="+"+CeilToInt(Me.hp-priorHealth);
            }
            priorHealth=Me.hp;
            float elapsed=State.time-recoveryAt;
            if(!HideDamage && ShowNumbers && elapsed>=0 && elapsed<.85f && recoveryLabel!=null)
            {
                float lift=ReducedMotion?0:elapsed*12;
                Bar(start+length+58,y-14-lift,55,28,Teal,3);
                Text(recoveryLabel,start+length+58,y-14-lift,55,28,18,Green,true);
            }
        }

        void TideStores()
        {
            if(Building || Me.boat)
            {
                Bar(HudInset,110,ReadoutWidth,72,Midnight,3);
                if(Building)TideIcon(15,HudInset+22,130,28,Gold);
                float pad=Building?46:15;
                Text(Me.boat?BoatLog():State.freeCraft?T("craft.budget",State.tide.works.Count,TideState.Limit):T("wood",State.wood),
                    HudInset+pad,114,ReadoutWidth-pad-8,30,18,Gold);
                Text(T("tide",Tides.Ocean,Tides.PoolLevel),HudInset+15,144,ReadoutWidth-20,30,17,Paper);
                return;
            }
            if(!Me.recorded && !Me.tide)return;
            string voice=Me.recorded?T("wild.stored."+(int)Me.voice):"";
            string water=Me.tide?T("wild.stored.tide"):"";
            Bar(HudInset,109,Me.tide && Me.recorded?282:151,33,Dark,3);
            Text(Me.tide && Me.recorded?voice+"      "+water:voice+water,HudInset+16,109,289,31,16,Gold);
        }

        void TideHints(bool battling)
        {
            if(!CompactHud && !Inside && Tides.MarketHint() is string price)
            {
                float span=Clamp(MeasureText(price,17)+39,215,615);
                Bar((width-span)*.5f,height-175,span,35,Dark,3);
                Text(price,(width-span)*.5f,height-175,span,35,17,Gold,true);
            }
            if(!Me.AtRest && !CompactHud)
            {
                string hint=UsingPad && !Me.pole.Active?T(Me.boat?
                    Local==State.tide.pilot?"tidehud.padBoat":"tidehud.padPartner":
                    battling?"tidehud.padCombat":State.time<10?"tidehud.padNav":"tidehud.padExplore"):
                    Me.pole.Active?T("rod.cancel"):Me.boat?T(Local==State.tide.pilot?"ship.helm":"ship.partner"):
                    Inside?T("inside"):Roadstead.Ahead(Me.pos.Flat())?T("roles.keys"):
                    Atolls.Near(Me.pos.Flat(),10)>=0?T("cays.arc"):battling?T("tidehud.combat"):
                    Tides.FishingBank?T("rod.near"):State.time<10?T("tidehud.nav"):T("tidehud.explore");
                float w=Min(width-(HudCombat?652:48),MeasureText(hint,16)+42);
                float x=(width-w)*.5f;
                Bar(x,height-58,w,35,Dark,4);
                Bar(x,height-47,2,13,Gold);
                Bar(x+w-2,height-47,2,13,Gold);
                Text(hint,x+5,height-58,w-10,35,16,Paper,true);
            }
            string action=PilotPrompt(Me.hp<=0?T("down"):Prompt);
            if(string.IsNullOrEmpty(action))return;
            if(actionSource!=action)
            {
                actionSource=action;
                bool key=action.Length>2 && action[1]==' ' && action[0]>='A' && action[0]<='Z';
                actionKey=key?action.Substring(0,1):null;
                actionLine=key?action.Substring(2).TrimStart():action;
            }
            float indent=actionKey!=null?52:19;
            float natural=MeasureText(actionLine,19);
            float spanX=Clamp(natural+indent+24,195,Min(width-680,990));
            float h=natural>spanX-indent-18 || actionLine.Contains("\n")?63:42;
            float py=height-(Me.AtRest || CompactHud?32:78)-h;
            float px=(width-spanX)*.5f;
            Bar(px,py,spanX,h,Midnight,4);
            Bar(px+6,py+h-1,spanX-12,1,BrassLine);
            if(actionKey!=null)
            {
                Bar(px+7,py+h*.5f-15,34,30,Paper,3);
                Text(actionKey,px+7,py+h*.5f-16,34,31,19,Teal,true);
            }
            Text(actionLine,px+indent,py,spanX-indent-18,h,19,Paper,true);
            if(Me.pole.phase==CastPhase.Bite)
            {
                Bar(px,py-10,spanX,7,Teal,3);
                Bar(px,py-10,spanX*Me.pole.Bait,7,Gold,3);
            }
        }
    }
}
