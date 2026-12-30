using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntKnot()
        {
            Tap("hunt");hunt.Select(1);
            hunt.Begin(false,false,false);
            yield return Wait(14);
            var s=hunt.State;
            var h=Traveler;
            var field=hunt.World.field;
            var d=s.fight.duel[0];
            var boar=s.fight.enemies[3];
            boar.pos=field.Place(new Vector2(-13.53f,-10.75f));
            boar.yaw=0;
            Vector3 lure=field.Place(new Vector2(-13.53f,-6.62f));
            Check(hunt.Combat.Covered(boar.pos+Vector3.up*.655f,lure+Vector3.up*.655f),"False path test setup");
            hunt.Combat.Echo(lure);
            float best=20,widest=0;
            for(int j=0;j<110;j++)
            {
                yield return Wait(1);
                best=Min(best,(boar.pos-lure).magnitude);
                widest=Max(widest,Abs(boar.pos.x-lure.x));
                if(j%20==19)Debug.Log($"RUNE_TRACK frame={j} at={boar.pos:F3} goal={lure:F2} min={best:F2}");
            }
            Check(best<.56f && widest>1.32f && !s.salvage.Gone(Repair.Barricade),"No detour "+best+" via "+widest);
            yield return Wait(143);
            Check((boar.pos-Foes[3].home).Flat().sqrMagnitude<.39f,"Return after lure "+boar.pos);
            yield return AtCoast(-13.57f,-6.73f,180);
            boar.pos=field.Place(new Vector2(-13.56f,-10.03f));
            boar.wind=boar.track=0;
            boar.yaw=0;
            for(int i=0;i<15;i++)
            {
                yield return Wait(1);
                Check(boar.wind<=0 && boar.track<=0,"Detected through solid cover");
            }
            yield return AtCoast(0,16.68f,180);
            h.weapon=Bow;
            h.gear.patterns=5;h.gear.marks[Bow]=Engraving.Ember;
            var crab=s.fight.enemies[0];
            hunt.Driven=new HuntInput{attack=true,yaw=180};
            yield return Wait(10);
            hunt.Driven=new HuntInput{switchWeapon=true};
            yield return Wait(3);
            Check(h.weapon==Staff && crab.burning<=0,"Switch while arrow in flight");
            yield return Wait(8);
            Check(crab.burning>0 && h.gear.edge[Bow]==99 && h.gear.edge[Staff]==100,"Projectile kept original weapon");
            yield return AtCoast(8,16,0);
            h.weapon=Bow;
            yield return PlaceAt(1,8,24);
            var gate=s.tide.works[0];
            const float target=.632f;
            float angle=-9;
            for(int j=0;j<5;j++)
            {
                var muzzle=h.pos+HuntGrip.Launch(Cut.Slash,Bow,0,angle);
                float distance=gate.at.y-.14f-muzzle.z;
                float time=distance/(19*Cos(angle*Deg2Rad));
                angle=Atan2(target-muzzle.y+2.15f*time*(time+1/60f),distance)*Rad2Deg;
            }
            hunt.Driven=new HuntInput{freeAim=true,attack=true,elevation=angle,yaw=0};
            yield return Wait(22);
            var shot=System.Array.Find(s.fight.bolts,b=>b.stuck>0 && b.mounting==gate.id);
            Debug.Log($"RUNE_FLETCH angle={angle:F3} where={d.point:F4} material={d.effect} mark={shot?.mark} slot={shot?.joint}");
            Check(shot!=null && shot.joint==1 && d.effect==Impact.Splinter,"Wooden gate leaf");
            var stuck=shot.pos;
            yield return Still("01-shaft");
            yield return PlaceAt(1,8,24,3);
            float drop=stuck.y-shot.pos.y;
            Check(drop>.13f && Abs(drop-1.85f*gate.aperture)<.004f,"Attachment offset "+drop+" "+gate.aperture);
            Check(hunt.Save(),"Moving gate save");
            hunt.Leave();yield return Wait(9);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(3);
            var restored=hunt.State;
            Check(hunt.Running && restored.tide.works.Count==1,"Moving gate reload");
            shot=System.Array.Find(restored.fight.bolts,b=>b.stuck>0 && b.mounting==gate.id);
            Check(shot!=null && shot.pos.y<stuck.y-drop && shot.mark==Engraving.Ember,"Shaft reload");
            yield return PlaceAt(1,8,24,2);
            Check(shot.stuck==0 && shot.mounting==0,"Shaft left floating");
            Debug.Log($"RUNE_KNOT_OK search={best:F2} detour={widest:F2} locked=0 switch=1 offset={drop:F4} restored=1 removed=1");
        }
    }
}
