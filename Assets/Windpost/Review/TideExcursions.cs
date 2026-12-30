using System;
using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator FilmExcursions(Func<string,float,Action<int,float>,IEnumerator> take,int hz,bool vertical)
        {
            Check(Trial && hunt.Running && hunt.Host && hunt.State.freeCraft && !hunt.State.players[1].active,
                "Excursions require a fresh solo rehearsal");
            var s=hunt.State;
            var h=Traveler;
            void Lens(Vector3 from,Vector3 to,float fov,float hour)=>
                hunt.DirectorJump(from,Quaternion.LookRotation(to-from),fov,hour,0);
            int Frame(float seconds)=>RoundToInt(hz*seconds);
            IEnumerator Place(Vector3 mark,Action<float> camera)
            {
                hunt.Driven=new HuntInput{sheathe=!h.stowed};
                hunt.Warp(0,mark);
                camera(0);
                yield return Wait(Frame(.85f));
                Check(h.ground && !h.AtRest && !h.swimming,"Unstable starting mark "+h.pos);
            }
            try
            {
                // The long axis follows the line in portrait so both ends fit.
                var bank=new Vector3(6.96f,1.52f,16.44f);
                void Inlet(float u)
                {
                    float t=SmoothStep(0,1,u);
                    if(vertical)t=.38f*t+.62f*SmoothStep(0,1,InverseLerp(.7f,1,u));
                    var offset=vertical?
                        Vector3.Lerp(new Vector3(3.49f,4.65f,11.7f),new Vector3(3.97f,3.42f,8.11f),t):
                        Vector3.Lerp(new Vector3(7.58f,4.35f,9.39f),new Vector3(5.42f,3.12f,5.82f),t);
                    var aim=Vector3.Lerp(new Vector3(0,1.15f,vertical?3.6f:3.17f),new Vector3(0,1.97f,vertical?1.47f:1.18f),t);
                    Lens(bank.Flat().Up(0)+offset,bank.Flat().Up(0)+aim,vertical?55:42,8.12f);
                }
                yield return Place(bank,Inlet);
                int fish=h.fish,caught=h.pole.caught;
                bool bitten=false,landed=false;
                yield return take("angling",5.9f,(frame,u)=>{
                    Inlet(u);
                    bool lift=h.pole.phase==CastPhase.Bite && h.pole.age>=.16f;
                    bitten|=lift;
                    landed|=h.pole.phase==CastPhase.Show;
                    hunt.Driven=new HuntInput{cast=frame==Frame(.21f) || lift,yaw=0,elevation=-3};
                });
                hunt.Driven=default;
                Debug.Log($"TIDE_ANGLING bite={bitten} landed={landed} fish={h.fish-fish} type={h.pole.kind} wait={h.pole.wait:F2} notice={h.notice}");
                Check(bitten && landed && h.pole.caught==caught+1 && h.fish==fish+1 && h.basket.Valid(h.fish),
                    "Landing missed "+h.pole.phase+" at "+h.pos);
                if(h.pole.Active)hunt.Driven=new HuntInput{cast=true};
                yield return Wait(3);

                const int berth=1;
                var rack=Roadstead.StackAt(berth);
                var counter=Roadstead.CounterAt(berth);
                var book=s.registry;
                int bread=h.supplies,wood=s.wood;
                void Market(float u)
                {
                    float t=SmoothStep(0,1,u);
                    var from=vertical?
                        Vector3.Lerp(rack+new Vector3(-5.08f,4.54f,5.79f),counter+new Vector3(-6.13f,2.6f,3.51f),t):
                        Vector3.Lerp(rack+new Vector3(-3.24f,4.32f,7.35f),counter+new Vector3(-5.36f,2.16f,4.21f),t);
                    var look=Vector3.Lerp(rack+new Vector3(-.18f,.95f,0),counter+new Vector3(.77f,1.36f,0),
                        SmoothStep(0,1,InverseLerp(.08f,.79f,u)));
                    Lens(from,look,vertical?54:43,16.68f);
                }
                yield return Place(rack+Vector3.up*.323f,Market);
                bool loaded=false,handed=false;
                yield return take("market",5.2f,(frame,u)=>{
                    Market(u);
                    var input=new HuntInput{interact=frame==Frame(.28f)};
                    if(book.first==berth+1)
                    {
                        loaded|=hunt.Roads.Parcel(berth).gameObject.activeInHierarchy &&
                            !hunt.Roads.Load(berth).gameObject.activeSelf;
                        var delta=(counter-h.pos).Flat();
                        if(frame>=Frame(1.05f) && delta.sqrMagnitude>.013f)
                            input.move=delta.normalized*.457f;
                        else if(frame>=Frame(3.68f) && !handed)
                            input.interact=handed=true;
                    }
                    hunt.Driven=input;
                });
                hunt.Driven=default;
                Debug.Log($"TIDE_MARKET loaded={loaded} handed={handed} stamps={book.sealedAt} wood={s.wood-wood} bread={h.supplies-bread} at={h.pos} notice={h.notice}");
                Check(loaded && handed && book.first==0 && (book.sealedAt&(1<<berth))!=0 &&
                    hunt.Roads.Stock(berth).gameObject.activeInHierarchy && !hunt.Roads.Parcel(berth).gameObject.activeSelf &&
                    h.supplies==bread+1 && s.wood==wood+3,"Market delivery missing");

                void Bell(float u)
                {
                    float t=SmoothStep(0,1,u);
                    // Look between the two east posts, keeping the crank clear of the face.
                    var from=vertical?
                        Vector3.Lerp(new Vector3(7.42f,433.52f,6.38f),new Vector3(10.78f,434.36f,5.67f),t):
                        Vector3.Lerp(new Vector3(5.23f,433.35f,6.22f),new Vector3(9.27f,434.13f,5.71f),t);
                    var look=Vector3.Lerp(new Vector3(-.11f,432.86f,vertical?5.16f:4.87f),new Vector3(0,vertical?435.03f:433.25f,5.38f),t);
                    Lens(from,look,vertical?57:43,17.41f);
                }
                yield return Place(new Vector3(-.065f,431.741f,4.387f),Bell);
                int prior=s.keep.watch.peals;
                bool winding=false;
                yield return take("belfry",4.7f,(frame,u)=>{
                    Bell(u);
                    winding|=h.rest==Resting.Pealing;
                    hunt.Driven=new HuntInput{interact=frame==Frame(.32f)};
                });
                Debug.Log($"TIDE_BELFRY drive={winding} peals={s.keep.watch.peals-prior} at={h.pos} rest={h.rest}");
                Check(winding && !h.AtRest && s.keep.watch.peals==prior+1,"Bell did not complete its stroke");
            }
            finally
            {
                hunt.Driven=default;
            }
        }
    }
}
