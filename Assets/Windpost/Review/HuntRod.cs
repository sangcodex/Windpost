using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntRod()
        {
            Tap("hunt");
            hunt.Select(1,1,1);
            hunt.Begin(false,false,false);
            yield return Wait(15);
            var s=hunt.State;
            var h=Traveler;
            var water=hunt.Tides;
            float gap=0,loose=0;
            int held=0;
            void Sample()
            {
                if(!h.pole.Active)return;
                held++;
                gap=Max(gap,water.CrankGap(0));loose=Max(loose,water.MouthGap(0));
            }
            IEnumerator Bite()
            {
                for(int j=0;j<198 && h.pole.phase!=CastPhase.Bite;j++)
                {
                    Sample();
                    yield return Wait(1);
                }
                Check(h.pole.phase==CastPhase.Bite,"No bite "+h.notice+" at "+h.pole.hook+" phase "+h.pole.phase);
            }
            IEnumerator Catch(CatchKind kind,string picture)
            {
                int fish=h.fish;
                yield return Stroke(Key.Z);
                yield return Bite();
                Check(h.pole.kind==kind,"Species "+h.pole.kind+" at "+h.pole.hook+" time "+hunt.World.town.hour);
                if(fish==0)yield return Still("02-strike",4);
                yield return Stroke(Key.Z);
                for(int j=0;j<28;j++){Sample();yield return Wait(1);}
                yield return Still(picture,2);
                Debug.Log($"RUNE_FISH hook={h.pole.hook} type={h.pole.kind} size={h.pole.size} stage={h.pole.phase} palm={gap:F5} mouth={loose:F5}");
                Check(h.fish==fish+1 && h.pole.phase==CastPhase.Show && h.basket.Valid(h.fish),"Missing catch");
                yield return Stroke(Key.Z);
                Check(h.fish==fish+1 && !h.pole.Active,"Extra catch");
            }
            PlugIn();
            hunt.CameraYaw=180;
            yield return Stroke(Key.Z);
            Check(!h.pole.Active && h.notice=="rod.shore","Casting on dry land");
            Unplug();
            yield return WalkTo(7,16.44f);
            hunt.CameraYaw=0;hunt.CameraPitch=17;
            PlugIn();
            yield return Stroke(Key.Z);
            Check(h.pole.Active,"Uncastable at inlet "+h.notice);
            yield return Wait(24);
            var bob=water.FloatAt(0);
            yield return Still("01-bob",3);
            Check((bob.Flat()-h.pole.hook).magnitude<.012f && Abs(bob.y-water.Level(h.pole.hook))<.063f,"Floating on dry ground");
            yield return Stroke(Key.Z);
            Check(!h.pole.Active && h.fish==0 && h.notice=="rod.early","Early lift");
            yield return Stroke(Key.Z);
            yield return Bite();
            yield return Wait(54);
            Check(!h.pole.Active && h.fish==0 && h.notice=="rod.lost","Escaped fish");
            yield return Stroke(Key.Z);
            yield return Wait(17);
            yield return Stroke(Key.A);
            Check(!h.pole.Active && h.fish==0,"Cancellation");
            yield return Catch(CatchKind.Dart,"03-silver");
            yield return Catch(CatchKind.Copper,"04-copper");
            Check(h.pole.caught==2 && h.basket.copper==1 && h.fish==2,"Count after fishing");
            Unplug();
            yield return Design(Part(Dam,6,24));
            yield return Design(Part(Gate,10,24));
            yield return Design(Part(Pier,6,20));
            yield return WalkTo(6,16);
            yield return WalkTo(6,19.97f,.68f);
            yield return ActionAt();
            Check(h.boat && water.Sealed && water.Moored,"Stationary angling");
            Debug.Log("RUNE_TEST_NIGHT Set world clock after dusk");
            s.time=272;
            yield return Wait(14);
            hunt.CameraYaw=15;
            PlugIn();
            yield return Stroke(Key.Z);
            yield return Wait(43);
            Check(h.pole.phase==CastPhase.Waiting && hunt.Save(),"No waiting line "+h.pole.phase+" "+h.notice);
            Vector2 hook=h.pole.hook;
            yield return Still("05-lantern",3);
            Unplug();
            hunt.Leave();
            yield return Wait(10);
            Tap("hunt");hunt.Begin(true,false,false);
            s=hunt.State;h=Traveler;water=hunt.Tides;
            Check(h.boat && h.fish==2 && h.pole.Active && (hook-h.pole.hook).magnitude<.01f,"Lost cast");
            yield return Wait(12);PlugIn();
            yield return Bite();
            yield return Stroke(Key.Z);
            yield return Wait(74);
            yield return Stroke(Key.Z);
            yield return Bite();
            Check(h.pole.kind==CatchKind.Seventh && water.Sealed,"Seventh light "+h.pole.kind);
            yield return Stroke(Key.Z);
            yield return Wait(27);Sample();
            yield return Still("06-seventh",5);
            yield return Wait(52);
            Check(h.pole.seen==7 && h.pole.caught==4 && h.basket.lights==1 && h.fish==4 && h.pole.longest>=60,"Lantern fish");
            Check(s.Valid() && hunt.Save(),"Basket state");
            yield return Stroke(Key.E);
            yield return Wait(8);
            yield return Stroke(Key.I);
            for(int k=0;k<4;k++)yield return Stroke(Key.Tab);
            yield return Still("07-lot",4);
            yield return Stroke(Key.I);
            Unplug();
            yield return WalkTo(6,15.97f);
            yield return WalkTo(-2.03f,16.79f);
            yield return ActionAt(1);
            int wood=s.wood;
            yield return ActionAt();
            Check(s.wood==wood+14 && h.basket.lights==0 && h.fish==3 && s.Valid(),"Premium sale");
            Check(held>290 && gap<.005f && loose<.002f,"Tackle binding "+gap+" mouth "+loose);
            Debug.Log($"RUNE_ROD_OK fish={h.fish} kinds={h.pole.seen} earned=14 longest={h.pole.longest} held={held} crank={gap:F5} loose={loose:F5} reload=1");
        }
    }
}
