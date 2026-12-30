using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        // Session-only observations. Story milestones come from the saved, linear stage.
        readonly List<(int stage,int day,string key)> heard=new(48);
        readonly List<(int stage,int day,string speaker,string body)> pages=new(59);
        bool readingLog,autoRead,largeType;
        int pageIndex,revealed;
        float lineClock;
        string visibleLine,wrappedLine;
        internal bool InStoryLog=>readingLog && inventory && packTab==5;
        internal bool FullLine=>InStoryLog && revealed==wrappedLine.Length;
        internal int StoryPage=>pageIndex;

        void ObserveStory(string msg)
        {
            if(!Running || !ready || string.IsNullOrEmpty(Me.notice))return;
            string key=Me.notice;
            if(!words.TryGetValue(key,out var line) || msg!=line)return;
            bool record=key is "lamp" or "homecoming" or "names" or "dog.after" or "dog.found" or
                "keep.lesson" or "keep.nudge" or "keep.memory" or "keep.archiveAfter" or "lock.left" or
                "lock.noLamp" or "lock.noNotes" or "lock.reunited" or "lock.restored" or "roles.welcome" or
                "roles.assign" or "roles.look" or "roles.remain" or "roles.higher" or "roles.whistle" ||
                key.StartsWith("port.",StringComparison.Ordinal) || key.StartsWith("lock.mark.",StringComparison.Ordinal) ||
                key.StartsWith("roles.done.",StringComparison.Ordinal);
            if(!record)return;
            var entry=(State.stage,PortLedger.Date(State.time)+1,key);
            if(heard.Count>0 && heard[^1]==entry)return;
            if(heard.Count==48)heard.RemoveAt(0);
            heard.Add(entry);
        }

        void AddPage(int stage,int day,string key)
        {
            if(!words.TryGetValue(key,out var line))return;
            string speaker=T(day==0?"echoes.page":"echoes.port");
            int split=line.IndexOf("  /  ",StringComparison.Ordinal);
            if(key is "keep.nudge" or "keep.lesson")split=line.IndexOf(" · ",StringComparison.Ordinal);
            if(split>0)
            {
                speaker=line.Substring(0,split).Trim();
                line=line.Substring(split+(key is "keep.nudge" or "keep.lesson"?3:5)).Trim();
                foreach(string name in new[]{"ferrier","child","keep.teacher","roles.printer"})
                    if(T(name).Contains(speaker)){speaker=T(name);break;}
            }
            pages.Add((stage,day,speaker,line));
        }

        void ReadHistory()
        {
            pages.Clear();
            for(int i=0;i<=Min(State.stage,10);i++)
            {
                AddPage(i,0,i==0?"log.departure":"story."+i);
                foreach(var entry in heard)if(entry.stage==i)AddPage(i,entry.day,entry.key);
            }
            if(pages.Count==0)return;
            readingLog=true;
            largeType=readingSize>0;
            TurnTo(pages.Count-1);
        }

        void EndHistory(bool leave)
        {
            readingLog=autoRead=false;
            if(leave)ClosePack();
            Sound("paper");
        }

        void TurnTo(int index,bool play=false)
        {
            autoRead=play;
            pageIndex=Clamp(index,0,pages.Count-1);
            lineClock=0;
            ComposeLine(ReducedMotion?int.MaxValue:0);
            Sound("paper");
        }

        // Work out line breaks before typing so punctuation never moves an earlier word.
        void ComposeLine(int limit)
        {
            wrappedLine=pages[pageIndex].body;
            int columns=largeType?16:20;
            for(int from=0;from+columns<wrappedLine.Length;)
            {
                int cut=from+columns;
                while(cut>from+1 && (char.IsLowSurrogate(wrappedLine[cut]) ||
                    char.GetUnicodeCategory(wrappedLine[cut]) is UnicodeCategory.ClosePunctuation or UnicodeCategory.OtherPunctuation ||
                    char.GetUnicodeCategory(wrappedLine[cut-1])==UnicodeCategory.OpenPunctuation))cut--;
                wrappedLine=wrappedLine.Insert(cut,"\n");
                from=cut+1;
            }
            revealed=Min(limit,wrappedLine.Length);
            visibleLine=wrappedLine.Substring(0,revealed);
        }

        void ToggleType()
        {
            largeType=!largeType;
            ComposeLine(FullLine?int.MaxValue:revealed);
        }

        void ContinueHistory()
        {
            if(!FullLine)
            {
                visibleLine=wrappedLine;
                revealed=visibleLine.Length;
                lineClock=0;
            }
            else if(pageIndex+1<pages.Count)TurnTo(pageIndex+1,autoRead);
            else TurnTo(pageIndex);
        }

        void ToggleRead()
        {
            if(!autoRead && pageIndex==pages.Count-1 && FullLine){TurnTo(0,true);return;}
            autoRead=!autoRead;
            if(FullLine)lineClock=0;
        }

        bool StoryKeys(float dt)
        {
            if(!inventory || packTab!=5){readingLog=false;return false;}
            if(paused || !ready || CleanFrame)return false;
            var pad=Gamepad.current;
            if(!readingLog)
            {
                if(admiring || !(Press(Key.R) || pad?.buttonWest.wasPressedThisFrame==true))return false;
                ReadHistory();
                return true;
            }
            if(Press(Key.I) || Press(Key.L)){EndHistory(true);return true;}
            if(Press(Key.Escape) || Press(Key.R) || pad?.buttonEast.wasPressedThisFrame==true)
            {EndHistory(false);return true;}
            if(Press(Key.Enter) || Press(Key.Space) || Press(Key.NumpadEnter) || pad?.buttonSouth.wasPressedThisFrame==true)
            {ContinueHistory();return true;}
            if(Press(Key.UpArrow) || pad?.dpad.up.wasPressedThisFrame==true)TurnTo(pageIndex-1);
            else if(Press(Key.DownArrow) || pad?.dpad.down.wasPressedThisFrame==true)TurnTo(pageIndex+1);
            else if(Press(Key.T) || pad?.buttonWest.wasPressedThisFrame==true)ToggleType();
            else if(Press(Key.A) || pad?.buttonNorth.wasPressedThisFrame==true)ToggleRead();
            lineClock+=Min(.1f,dt);
            var body=wrappedLine;
            if(!FullLine)
            {
                int count=Min(body.Length,FloorToInt(lineClock*18));
                if(count<body.Length && count>0 && char.IsHighSurrogate(body[count-1]))count++;
                if(count>revealed)
                {
                    revealed=count;
                    visibleLine=body.Substring(0,count);
                    if(FullLine)lineClock=0;
                }
            }
            else if(autoRead && lineClock>=1.9f+body.Length*.055f)
            {
                if(pageIndex+1<pages.Count)TurnTo(pageIndex+1,true);
                else autoRead=false;
            }
            return true;
        }

        void StoryPaper()
        {
            float x=64,y=(height-561)*.5f;
            var page=pages[pageIndex];
            Bar(x-33,y-24,912,610,Dark,5);
            Bar(x-32,y-24,910,2,Gold);
            Bar(x-32,y+583,910,1,Gold);
            Sigil(x+25,y+26,48,Gold);
            Text(T("echoes.title"),x+64,y,266,52,35,Paper);
            Text(T("echoes.scope"),x+306,y,255,52,17,Green);
            if(Button(T("echoes.back"),x+578,y+3,128,44)){EndHistory(false);return;}
            if(Button(T("echoes.exit"),x+716,y+3,128,44)){EndHistory(true);return;}
            Text(T("echoes.index",pageIndex+1,pages.Count),x,y+69,215,35,18,Gold);
            int first=Clamp(pageIndex-2,0,Max(0,pages.Count-5));
            for(int i=first;i<Min(first+5,pages.Count);i++)
            {
                float top=y+112+(i-first)*62;
                if(Button((i+1).ToString("D2")+"    "+pages[i].speaker,x,top,229,53,i==pageIndex))
                {TurnTo(i);return;}
            }
            float left=x+247;
            Bar(left+4,y+77,597,345,Teal,5);
            Bar(left,y+72,597,345,Paper,5);
            Bar(left+22,y+97,4,51,Brick);
            Text(page.speaker,left+44,y+93,312,56,29,Teal);
            Text(page.day==0?T("sig.stage",page.stage):T("echoes.day",page.day),left+389,y+92,188,58,18,Brick,true);
            Bar(left+25,y+168,546,1,Brick);
            var bodyStyle=Face(largeType?31:25,TextAnchor.UpperLeft);
            bodyStyle.normal.textColor=Teal;
            GUI.Label(new Rect(left+40,y+196,519,201),visibleLine,bodyStyle);
            if(pageIndex>0 && Button(T("echoes.prev"),x,y+447,109,48)){TurnTo(pageIndex-1);return;}
            if(pageIndex+1<pages.Count && Button(T("echoes.next"),x+120,y+447,109,48)){TurnTo(pageIndex+1);return;}
            if(Button(T(autoRead?"echoes.hold":"echoes.auto"),left,y+447,166,48,autoRead)){ToggleRead();return;}
            if(Button(T(largeType?"echoes.small":"echoes.large"),left+177,y+447,168,48)){ToggleType();return;}
            string action=!FullLine?"echoes.reveal":pageIndex+1<pages.Count?"echoes.next":"echoes.reply";
            if(Button(T(action),left+357,y+447,240,48,true)){ContinueHistory();return;}
            Text(T(UsingPad?"echoes.padKeys":"echoes.keys"),x,y+511,844,44,17,Green,true);
        }
    }
}
