using System;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        readonly VoyageHeader[] voyages=new VoyageHeader[HuntArchive.Slots];
        bool checkingGuest;
        internal bool freeChoice;

        static string VoyageFolder(BayGame game)
        {
            string data=Application.persistentDataPath;
            if(game.Trial && game.Has("--hunt-cast"))return Path.Combine(data,"Proofs","TideCast");
            if(game.Trial && game.Has("--hunt-director"))return Path.Combine(data,"Proofs","TideDirectorTest");
            if(game.Trial && game.Has("--hunt-portraits"))return Path.Combine(data,"Proofs","Portraits");
            if(game.Trial && game.Has("--hunt-tidepad"))return Path.Combine(data,"Proofs","TidePad");
            if(game.Trial && game.Has("--tide-reel"))return game.TakeFolder;
            if(game.Has("--tide-director"))return Path.Combine(data,"Proofs","TideDirector");
            if(game.Trial && game.Has("--tide-proof"))return Path.Combine(data,"Proofs","Tidebound");
            if(!game.Trial && !game.Has("--hunt-preview"))return Path.Combine(data,"RuneHunters");
            string group="Hunt";
            if(game.Has("--hunt-host") || game.Has("--hunt-guest") ||
                game.Has("--hunt-host-reload") || game.Has("--hunt-guest-reload"))group="Pair";
            else if(game.Has("--hunt-preview") || game.Has("--hunt-tools") ||
                    game.Has("--hunt-coast") || game.Has("--hunt-meter"))group="Meter";
            else if(game.Has("--hunt-voyages") || game.Has("--hunt-owner") || game.Has("--hunt-contender"))group="Voyages";
            else if(game.Has("--hunt-crew") || game.Has("--hunt-successor"))group="Crew";
            else if(game.Has("--hunt-starfall"))group="Starfall";
            else if(game.Has("--hunt-outfits"))group="Outfits";
            else if(game.Has("--hunt-gear"))group="Gear";
            else if(game.Has("--hunt-host-housing") || game.Has("--hunt-guest-housing"))group="PairHousing";
            else if(game.Has("--hunt-host-voyagers") || game.Has("--hunt-guest-voyagers"))group="PairVoyagers";
            else if(game.Has("--hunt-host-netters") || game.Has("--hunt-guest-netters"))group="PairNetters";
            else if(game.Has("--hunt-host-market") || game.Has("--hunt-guest-market"))group="PairMarket";
            else if(game.Has("--hunt-host-lamps") || game.Has("--hunt-guest-lamps"))group="PairLamps";
            else if(game.Has("--hunt-host-survey") || game.Has("--hunt-guest-survey"))group="PairSurvey";
            else if(game.Has("--hunt-host-nightmeal") || game.Has("--hunt-guest-nightmeal"))group="PairMeal";
            else if(game.Has("--hunt-host-flood") || game.Has("--hunt-guest-flood"))group="PairFlood";
            else if(game.Has("--hunt-host-sluice") || game.Has("--hunt-guest-sluice"))group="PairSluice";
            else if(game.Has("--hunt-host-quarters") || game.Has("--hunt-guest-quarters"))group="PairQuarters";
            else if(game.Has("--hunt-host-keepcheck") || game.Has("--hunt-guest-keepcheck"))group="PairKeep";
            else if(game.Has("--hunt-host-aisle") || game.Has("--hunt-guest-aisle"))group="PairAisle";
            else if(game.Has("--hunt-host-dockfix") || game.Has("--hunt-guest-dockfix"))group="PairDockFix";
            else if(game.Has("--hunt-host-spire") || game.Has("--hunt-guest-spire"))group="PairSpire";
            else if(game.Has("--hunt-host-strike") || game.Has("--hunt-guest-strike"))group="PairStrike";
            else if(game.Has("--hunt-host-stormtide") || game.Has("--hunt-guest-stormtide"))group="PairStormTide";
            else if(game.Has("--hunt-host-roads") || game.Has("--hunt-guest-roads"))group="PairRoads";
            else if(game.Has("--hunt-host-threat") || game.Has("--hunt-guest-threat"))group="PairThreat";
            else if(game.Has("--hunt-host-forge") || game.Has("--hunt-guest-forge"))group="PairForge";
            else if(game.Has("--hunt-motion"))group="Motion";
            else if(game.Has("--hunt-threat"))group="Threat";
            else if(game.Has("--hunt-porters"))group="Porters";
            else if(game.Has("--hunt-berths"))group="Berths";
            else if(game.Has("--hunt-stormtide"))group="StormTide";
            else if(game.Has("--hunt-guilds"))group="Roads";
            else if(game.Has("--hunt-wayback"))group="Roads";
            else if(game.Has("--hunt-roads"))group="Roads";
            else if(game.Has("--hunt-strike"))group="Strike";
            else if(game.Has("--hunt-spindles"))group="Spindles";
            else if(game.Has("--hunt-rigback"))group="Spindles";
            else if(game.Has("--hunt-dockfix"))group="DockFix";
            else if(game.Has("--hunt-spire"))group="BellWalk";
            else if(game.Has("--hunt-lookout"))group="Lookout";
            else if(game.Has("--hunt-keepback"))group="KeepCheck";
            else if(game.Has("--hunt-keepcheck"))group="KeepCheck";
            else if(game.Has("--hunt-table"))group="Table";
            else if(game.Has("--hunt-nightcaps"))group="Nightcaps";
            else if(game.Has("--hunt-quarters"))group="Quarters";
            else if(game.Has("--hunt-floodcheck"))group="FloodProof";
            else if(game.Has("--hunt-sluice"))group="Sluice";
            else if(game.Has("--hunt-counter"))group="Counter";
            else if(game.Has("--hunt-anvil"))group="Anvil";
            else if(game.Has("--hunt-kitchen"))group="Kitchen";
            else if(game.Has("--hunt-survey"))group="Chart";
            else if(game.Has("--hunt-daywatch"))group="Daywatch";
            else if(game.Has("--hunt-sky"))group="Sky";
            else if(game.Has("--hunt-seal"))group="Seal";
            else if(game.Has("--hunt-lamps"))group="Lamps";
            else if(game.Has("--hunt-trade"))group="Market";
            else if(game.Has("--hunt-rod"))group="Rod";
            else if(game.Has("--hunt-sailing"))group="Sailing";
            else if(game.Has("--hunt-locks"))group="Locks";
            else if(game.Has("--hunt-estate"))group="Estate";
            else if(game.Has("--hunt-album"))group="Album";
            else if(game.Has("--hunt-foundry"))group="Foundry";
            else if(game.Has("--hunt-craft"))group="Craft";
            else if(game.Has("--hunt-house"))group="Homestead";
            else if(game.Has("--hunt-gesture"))group="Gesture";
            else if(game.Has("--hunt-knot"))group="Knot";
            else if(game.Has("--hunt-marsh"))group="Marsh";
            else if(game.Has("--hunt-wilds"))group="Wilds";
            else if(game.Has("--hunt-land"))group="Land";
            else if(game.Has("--hunt-tempo"))group="Tempo";
            return Path.Combine(data,"Proofs",group);
        }

        internal void SelectSlot(int index)
        {
            if(Running)return;
            for(int i=0;i<voyages.Length;i++)
            {
                book.Choose(i);
                voyages[i]=book.Inspect();
                var path=book.FileName;
                var source=File.Exists(path)?path:path+".bak";
                voyageDates[i]=File.Exists(source)?File.GetLastWriteTime(source).ToString("yyyy.MM.dd  HH:mm"):"";
            }
            book.Choose(index);
            freeChoice=confirm=false;
            var existing=voyages[index].world;
            var traveller=existing?.players[0];
            if(traveller==null)ChooseHunter(StarfallWardrobe.Drift);
            else Select(traveller.role,traveller.appearance,traveller.weapon);
        }

        bool TryQuit()
        {
            if(!Running || !Host || Exit || bay.Trial || quitting)return true;
            quitting=Save();
            if(!quitting)
            {
                paused=true;
                about=inventory=false;
                SetMouse();
            }
            return quitting;
        }

        internal void Focus(bool active)
        {
            focused=active;
            if(!active && DirectorEnabled)DirectorReturn();
            if(!Running)return;
            guardClick=.18f;
            if(!focused && !online && !Tides.Naming)
            {
                paused=true;
                Save();
            }
            SetMouse();
        }

        void Lobby()
        {
            Wardrobe(voyages[book.Slot].Present && !confirm);
            float x=width*.065f,y=(height-796)*.5f;
            Impression(west,new Rect(0,0,x+741,height),NightInk);
            Bar(x-25,y-9,553,816,Dark,4);
            Bar(x-23,y-4,1,804,Gold);
            Bar(x+5,y+128,492,1,Gold);
            Sigil(x+458,y+61,83,Gold);
            Text(T(duoPage?"sig.lan":"sig.wardrobe"),x,y+5,425,65,37,Paper,false,true);
            Text(T("intro"),x+2,y+73,435,49,17,Green);
            for(int i=0;i<voyages.Length;i++)
            {
                var summary=voyages[i];
                var caption=summary.newer?"voyage.future":summary.invalid?"voyage.invalid":
                    summary.Present?"voyage.resume":"voyage.start";
                if(Button(T(caption,i+1),x+170*i,y+153,160,43,book.Slot==i))
                {
                    GUI.FocusControl(null);
                    SelectSlot(i);
                }
            }
            var active=voyages[book.Slot];
            var saved=active.world;
            string status=saved==null?T(active.newer?"voyage.newer":active.invalid?"voyage.check":"voyage.blank"):
                T("voyage.brief",saved.stage,T("role."+saved.players[0].role),FloorToInt(saved.time/60),
                    T(saved.guestKnown?"voyage.duo":"voyage.solo"));
            if(saved!=null)
            {
                var actor=saved.players[0];
                var portrait=Headshot(actor.appearance);
                if(portrait)GUI.DrawTexture(new Rect(x+2,y+201,36,36),portrait,ScaleMode.ScaleAndCrop);
                else Sigil(x+20,y+219,33,Gold);
                int region=actor.pos.y>100?1:Roadstead.Mainland(actor.pos.Flat())?0:2;
                status=T("sig.save",T("sig.area."+region),actor.level-1,FloorToInt(saved.time/60),voyageDates[book.Slot]);
                if(saved.freeCraft)status+=T("craft.freeSaved");
            }
            if((!active.Present || confirm) && freeChoice)status=T("craft.freeNew");
            float pad=saved!=null?47:0;
            Text(status,x+pad,y+198,507-pad,42,16,active.invalid || freeChoice?Gold:Green);
            Bar(x,y+242,500,1,Gold);
            Text(T("outfit.school"),x,y+250,213,31,17,Gold);
            Text(T("outfit.recommend"),x+261,y+250,223,31,16,Gold,true);
            for(int n=0;n<5;n++)
            {
                float row=y+288+n*42;
                var rect=new Rect(x,row,500,39);
                bool hot=rect.Contains(Event.current.mousePosition);
                if(role==n || hot)Bar(x,row,500,39,role==n?Paper:Teal,4);
                Text("0"+(n+1)+"     "+T("role."+n),x+15,row,236,39,20,n==role?Teal:Paper);
                Text(T(HuntMoves.Spells[n])+"    /    "+T(HuntMoves.Labels[n]),
                    x+261,row,223,39,17,n==role?Brick:Gold,true);
                if(GUI.Button(rect,GUIContent.none,GUIStyle.none))
                {
                    GUI.FocusControl(null);
                    Select(n);
                }
            }
            Text(T("outfit.skill."+role),x,y+500,510,43,17,Gold);
            if(confirm)
            {
                Text(T(active.newer?"voyage.newer":"voyage.confirm",book.Slot+1),x,y+555,500,69,19,Paper);
                if(Button(T("voyage.cancel"),x,y+638,222,48,!acceptReplacement))freeChoice=confirm=false;
                if(!active.newer && Button(T(duoPage?"voyage.startDuo":"voyage.startSolo"),x+232,y+638,268,48,acceptReplacement))
                    RequestDeparture(false,duoPage,false);
                if(!active.newer)Text(T("sig.replace"),x,y+717,296,51,16,Green);
                if(!active.newer)CraftChoice(x+305,y+720);
                return;
            }
            bool exists=active.Present;
            if(!duoPage)
            {
                Text(T("role."+role+".info"),x,y+552,500,45,18,Green);
                if(Button(T(exists?"continue":"sig.solo"),x,y+626,500,59,true))RequestDeparture(exists,false,false);
            }
            else
            {
            if(Button(T(exists?"resume":"host"),x,y+554,500,50,true))RequestDeparture(exists,true,false);
            Text(T("voyage.inviteTip"),x,y+611,510,29,16,Paper);
            Bar(x,y+647,217,43,Paper,6);
            Bar(x+228,y+647,135,43,Paper,6);
            var field=Face(19,TextAnchor.MiddleCenter);field.normal.textColor=Teal;
            GUI.SetNextControlName("hostAddress");
            ip=GUI.TextField(new Rect(x+5,y+647,207,43),ip,15,field);
            GUI.SetNextControlName("entryCode");
            Invitation=GUI.TextField(new Rect(x+232,y+647,127,43),Invitation,6,field);
            string focus=GUI.GetNameOfFocusedControl();
            editingIp=focus=="hostAddress" || focus=="entryCode";
            if(focus!="hostAddress" && ip.Length==0)Text(T("voyage.address"),x,y+647,217,43,17,Teal,true);
            if(focus!="entryCode" && Invitation.Length==0)Text(T("voyage.invite"),x+228,y+647,135,43,17,Teal,true);
            if(Button(T("join"),x+374,y+647,126,43))RequestDeparture(false,true,true);
            }
            if(Button(T("sig.back"),x,y+728,138,42))ReplayOpening(true);
            if(Button(T("sig.menu.3"),x+149,y+728,145,42))comfort=true;
            if(!exists)CraftChoice(x+305,y+728);
            if(exists && Button(T(UsingPad?"sig.newPad":"sig.newKey"),x+305,y+728,195,42))
            {
                ConfirmNewVoyage();
            }
        }

        void CraftChoice(float x,float y)
        {
            if(!Button(T(freeChoice?"craft.freeYes":"craft.freeNo"),x,y,195,42,freeChoice))return;
            freeChoice=!freeChoice;
            GUI.FocusControl(null);
        }

        void AwaitHost()
        {
            float x=width*.5f-260,y=height*.5f-128;
            Bar(0,0,width,height,new Color(.05f,.12f,.15f,.63f));
            Bar(x-32,y-22,584,300,Dark,12);
            Text(T("voyage.connect"),x,y,520,58,34,Gold,true,true);
            Text(ip+"    /    "+config.port,x,y+64,520,34,20,Paper,true);
            string notice=Link.Refused switch
            {
                HuntLink.VersionMismatch=>"voyage.mismatch",
                HuntLink.WrongCode=>"voyage.invalidCode",
                HuntLink.Reserved=>"voyage.reserved",
                _=>"voyage.retry"
            };
            Text(T(notice),x,y+106,520,61,17,Paper,true);
            if(Button(T("voyage.disconnect"),x+120,y+193,280,48,true))Leave();
        }
    }
}
