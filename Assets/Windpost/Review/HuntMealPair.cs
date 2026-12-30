using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntMealPair()
        {
            bool guest=Has("--hunt-guest-nightmeal");
            yield return PairOpen("nightmeal",guest);
            if(!guest)
            {
                var s=hunt.State;
                Debug.Log("PAIR_FIXTURE Entry with the receipt, one copper bream per cook");
                s.stage=3;
                s.fight.enemies[0].hp=0;
                foreach(var h in s.players)h.basket.Put(ref h.fish,CatchKind.Copper);
            }
            KeepState Kitchen()=>hunt.State.keep;
            int Fish()=>Navigator.fish+Passenger.fish;
            int Meals()=>Navigator.supplies+Passenger.supplies;
            float side=guest?1:-1;
            yield return Until("bream",()=>Fish()==2);
            int total=Meals();
            yield return PairWalk(side*.64f,4.51f);
            yield return ActionAt();
            yield return Until("entry",()=>Navigator.pos.y>419 && Passenger.pos.y>419);
            yield return PairWalk(-8.32f+side*.46f,5.55f);
            yield return PairWalk(-8.32f+side*.46f,3.273f);
            yield return Until("table",()=>Passenger.pos.z<3.64f && Navigator.pos.z<3.64f);
            yield return ActionAt();
            yield return Until("order under way",()=>hunt.State.stage==5);
            yield return Still("01-table",21);
            yield return PairWalk(-8.3f+side*.46f,5.693f);
            yield return PairWalk(-9.57f+side*.52f,5.826f);
            yield return Until("at the well",()=>Passenger.pos.z>5.43f && Navigator.pos.z>5.43f &&
                Navigator.pos.x< -9.52f && Passenger.pos.x< -8.57f);
            yield return Until("plated",()=>hunt.Keep.Loaded);
            PlugIn();yield return Wait(18);
            yield return HoldFor(3,Key.E);
            Unplug();
            yield return Until("lift",()=>Kitchen().lift>.118f);
            hunt.CameraYaw=guest?-18:21;hunt.CameraPitch=20;
            yield return Still("02-well",5);
            Check(hunt.State.stage==6 && Fish()==2,"Doubled order");
            yield return MealStairs(true);
            yield return Until("meal below",()=>Passenger.pos.z>3.51f && Navigator.pos.z>3.51f && Kitchen().lift>=1);
            yield return ActionAt();
            yield return Until("first taken",()=>Kitchen().supper.claimed==1);
            yield return Wait(22);
            Check(Kitchen().supper.waiting==0 && Meals()==total+1 && Kitchen().supper.rounds==1,"Free meal");
            yield return MealStairs(false);
            yield return Until("two cooks",()=>Passenger.pos.x< -8.57f && Navigator.pos.x< -9.52f &&
                Passenger.pos.y>419.88f && Navigator.pos.y>419.88f);
            yield return ActionAt();
            yield return Until("simmer",()=>Kitchen().supper.cargo==3);
            yield return ActionAt();
            Check(Fish()==1,"Redundant fish");
            if(guest)
            {
                hunt.Link.Disconnect();
                yield return Until("returned",()=>hunt.Link.Connected && Passenger.active && Kitchen().supper.rounds==2,20);
            }
            else
            {
                yield return Until("partner gone",()=>!Passenger.active);
                Check(hunt.Save(),"Mid-cycle save");
                yield return Until("rejoined",()=>Passenger.active && Kitchen().supper.rounds==2,19);
            }
            yield return MealStairs(true);
            yield return Until("tongs",()=>Passenger.pos.z>3.51f && Navigator.pos.z>3.51f);
            hunt.CameraYaw=guest?-31:12;hunt.CameraPitch=18;
            yield return Still("03-dinner",13);
            yield return ActionAt();
            yield return Until("second",()=>Kitchen().supper.claimed==2);
            yield return Wait(23);
            Check(!hunt.Keep.Delivered && Meals()==total+4 && Fish()==1 &&
                Navigator.basket.copper+Passenger.basket.copper==1 && Kitchen().supper.rounds==2 &&
                hunt.State.Valid(),"Duplicated rations on rejoin");
            Debug.Log($"PAIR_KITCHEN_OK seat={hunt.Local} fish={Fish()} meals={Meals()-total} cargo=0 taken={Kitchen().supper.claimed} restored=1");
            if(!guest)yield return Wait(45);

            IEnumerator MealStairs(bool down)
            {
                if(down)
                {
                    yield return PairWalk(-4.029f,5.656f);
                    yield return PairWalk(-4.02f,-5.657f);
                    yield return PairWalk(-7.541f,-5.655f);
                    yield return PairWalk(-7.54f,3.572f);
                    yield return PairWalk(guest?-7.99f:-9.22f,3.97f);
                }
                else
                {
                    yield return PairWalk(-7.54f,3.713f);
                    yield return PairWalk(-7.53f,-5.657f);
                    yield return PairWalk(-4.02f,-5.667f);
                    yield return PairWalk(-4.023f,5.66f);
                    yield return PairWalk(-9.55f+side*.458f,5.827f);
                }
            }
        }
    }
}
