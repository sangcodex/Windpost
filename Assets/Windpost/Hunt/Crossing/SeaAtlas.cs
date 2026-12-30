using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        static readonly string[] Bearings={"cays.guide.0","cays.guide.1","cays.guide.2","cays.guide.3"};
        internal bool OldWay=>State.registry.found || State.reply.seen!=0 || State.reply.letter;

        void SailingCourse(Vector2 place)
        {
            int next=State.reply.Stage;
            if(next>=Atolls.Count)return;
            var approach=Atolls.Berth(next);
            bool nextTo=(Atolls.At[next]-place).sqrMagnitude<12.36f*12.36f;
            if(nextTo)
            {
                var stair=Atolls.World(next,0,.242f,3.831f);
                if(Me.boat || Abs(Atolls.Local(place,next).x)>1.43f ||
                    Atolls.Local(place,next).y>4.2f)
                    Label(stair,T("cays.landing"),Gold);
                return;
            }
            Course(approach,Atolls.Titles[next]);
        }

        void InkRoute()
        {
            ref var note=ref State.reply;
            var route=new Color(.949f,.786f,.524f,.67f);
            for(int i=0;i<Atolls.Count;i++)
            {
                bool seen=(note.seen&(1<<i))!=0;
                if(!seen && !OldWay)continue;
                var target=Atolls.At[i];
                if(i>0 && State.registry.found)
                {
                    var prev=Atolls.At[i-1];
                    Vector2 start=OnMap(prev),end=OnMap(target);
                    int ticks=Max(3,RoundToInt((end-start).magnitude/13));
                    for(int k=1;k<ticks;k++)
                    {
                        var a=Vector2.Lerp(start,end,(k-.334f)/ticks);
                        var b=Vector2.Lerp(start,end,(k+.211f)/ticks);
                        Leader(a,b,route,1.61f);
                    }
                }
                var near=OnMap(Atolls.Berth(i));
                Bar(near.x-2,near.y-2,5,5,Green,3);
                bool taken=i==0?note.piped:i==1?note.letter:note.lamp;
                InkPin(target,T(Atolls.Titles[i]),taken?Green:note.Stage==i?Gold:Paper,true);
            }
        }

        void ReplyPage(float x,float y)
        {
            ref var note=ref State.reply;
            Bar(x+6,y+5,364,239,Dark,7);
            Bar(x+2,y,364,239,Paper,7);
            Bar(x+17,y+7,3,222,Brick);
            Text(T(note.letter?"cays.ink":"cays.note"),x+34,y+9,310,36,23,Brick,false,true);
            Bar(x+32,y+51,303,1,Teal);
            Text(T(note.letter?"cays.envelope":"cays.mute"),x+32,y+59,306,83,17,Teal);
            Text(T(note.lamp?"cays.reply":State.registry.found?"roles.seventh":"cays.copydate"),x+32,y+143,314,60,16,Teal);
            if(note.lamp)Text(T("cays.answer"),x+32,y+197,312,32,15,Brick);
            Text(T("cays.route"),x+397,y,434,33,22,Gold,false,true);
            for(int j=0;j<Atolls.Count;j++)
            {
                bool done=j==0?note.piped:j==1?note.letter:note.lamp;
                bool seen=(note.seen&(1<<j))!=0 || OldWay;
                float px=x+398+j*148;
                Bar(px,y+45,11,11,done?Green:note.Stage==j?Gold:Teal,6);
                Text(T(seen?Atolls.Titles[j]:"cays.unknown"),px+16,y+36,134,28,15,Paper);
            }
            Text(T(OldWay?Bearings[note.Stage]:"cays.lock"),x+398,y+69,441,62,18,Paper);
            Text(T(note.HasPipe?"cays.wake":State.registry.found?"cays.reg":"cays.chase"),x+398,y+134,445,62,17,Green);
            Text(T(State.stage>=7?"cays.ridge":"cays.copydate"),x+4,y+252,831,45,17,Gold);
        }
    }
}
