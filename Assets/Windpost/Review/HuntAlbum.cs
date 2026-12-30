using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Works;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator LiftPage(int index,bool save=false)
        {
            if(!hunt.Tides.Album)yield return Stroke(Key.O);
            Check(hunt.Tides.Album,"No album");
            float scale=Min(Screen.width/1440f,Screen.height/860f);
            var p=HuntGame.PageButton(index,save,Screen.width/scale,Screen.height/scale).center;
            yield return PointMouse(UITarget(p.x,p.y),true);
        }

        IEnumerator HuntAlbumProof()
        {
            Tap("hunt");PlugIn();
            hunt.Select(3);
            hunt.freeChoice=true;
            yield return Still("00-charter");
            hunt.Begin(false,false,false);
            hunt.CameraYaw=0;
            yield return Wait(35);
            var s=hunt.State;
            var coast=s.tide;
            var book=coast.folio;
            var sea=hunt.Tides;
            s.wood=0;
            Check(s.freeCraft,"Charter");
            yield return Stroke(Key.B);
            yield return HoldFor(10,Key.W,Key.A);
            yield return BenchPress(24);
            yield return Still("01-album");
            Check(sea.Album,"Open book");
            yield return LiftPage(3);
            Check(sea.Printing && coast.pattern.Count==9 && sea.MasterCopy,"Cabin template");
            var land=new Vector3(-7,sea.Ocean,19);
            yield return PointMouse(lens.WorldToScreenPoint(land));
            yield return Stroke(Key.R);
            yield return Stroke(Key.R);
            yield return Still("02-plan");
            Check(!sea.Blocked && sea.Guide.yaw==180,"Cabin fit "+sea.Instruction);
            yield return PointMouse(lens.WorldToScreenPoint(land),true);
            Check(coast.works.Count==9 && s.wood==0,"Granted cabin "+Traveler.notice);
            yield return Stroke(Key.Backspace);yield return Stroke(Key.Backspace);
            Check(coast.works.Count==9,"Master drawing captured existing house");
            yield return Stroke(Key.Z);
            Check(coast.works.Count==0 && s.wood==0,"Free reversal paid back");
            for(int i=0;i<3;i++)
            {
                if(i>0)
                {
                    yield return LiftPage(3+i);
                    Check(sea.Printing && !sea.Album && coast.drawing>=i+1,"Template "+i);
                }
                yield return LiftPage(i,true);
                Check(book.pages[i].version==1 && book.pages[i].items.Length==coast.pattern.Count,"Write page "+i);
            }
            yield return Still("03-recorded");
            yield return LiftPage(0,true);
            Check(book.pages[0].items.Length==9,"Overwrote without confirmation");
            yield return LiftPage(0);
            Check(coast.pattern.Count==9 && sea.Printing,"Recall");
            yield return Stroke(Key.B);
            yield return Wait(8);Unplug();

            IEnumerator UsePage(int slot,int x,int z,int yaw)
            {
                var read=new WorksInput{command=16,target=slot,basis=coast.drawing,kind=book.pages[slot].version};
                hunt.Driven=new HuntInput{works=read};
                yield return Wait(3);
                Check(coast.drawing!=read.basis && Traveler.notice=="album.ready","Read slot "+slot);
                var copy=new WorksInput{command=8,basis=read.basis,at=new Vector2(x,z),yaw=yaw};
                yield return Design(copy,"works.changed");
                copy.basis=coast.drawing;
                yield return Design(copy);
            }
            yield return UsePage(0,-7,19,180);
            int count=coast.works.Count;
            Check(count==9 && s.wood==0,"Cabin spending");
            var bearing=coast.works[0];
            yield return Design(Adjust(bearing,2),"works.bearing");
            yield return Design(Part(LampChair,-6.18f,18.13f),"works.access");
            var door=coast.works.Find(w=>w.Door);
            yield return WalkTo(-4.14f,15.91f);
            yield return WalkTo(-7,16.15f);
            yield return ActionAt();
            yield return Wait(17);
            Check(door.aperture==1,"Cabin door must open past the cherry "+Traveler.notice);
            yield return WalkTo(-7,18.84f,bearing.Elevation);
            yield return Still("03a-cabin",13);
            yield return WalkTo(-7,16.15f);
            yield return UsePage(1,8,19,0);
            Check(coast.works.Count==13 && sea.Docked,"Landing with ship");
            yield return UsePage(2,-15,27,0);
            Check(coast.works.Count==21 && s.wood==0 && s.Valid(),"Three drawings");
            var stair=coast.works.Find(w=>w.type==OakStair);
            var tower=coast.works.Find(w=>w.type==SquareTower);
            hunt.Warp(0,new Vector3(-15,stair.Elevation+.04f,23.79f));hunt.CameraYaw=0;
            yield return Wait(10);
            yield return WalkTo(-15,26.24f,stair.Elevation+.93f,.11f);
            yield return Still("04-stair",7);
            yield return WalkTo(-15,31,tower.Elevation+Wharf.Rise);
            hunt.CameraYaw=161;
            yield return Still("05-battlements",11);
            Check(s.wood==0 && hunt.Save(),"Save charter");
            hunt.Leave();yield return Wait(10);
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(12);
            var restored=hunt.State;
            Check(restored.freeCraft && restored.wood==0 && restored.tide.works.Count==21 &&
                restored.tide.folio.pages[0].items.Length==9 && restored.tide.folio.pages[1].items.Length==4 &&
                restored.tide.folio.pages[2].items.Length==8 && restored.tide.pattern.Count==8,"Drawing book damaged");
            yield return WalkTo(-15,23.8f,stair.Elevation);
            yield return Design(Part(Gate,-8,25));
            var gate=restored.tide.works[^1];
            yield return Design(Adjust(gate,3));
            yield return Design(Adjust(gate,13));
            Check(gate.wear==0 && restored.wood==0,"Repair");
            yield return Design(Adjust(gate,2));
            Check(restored.wood==0,"Creative salvage generated wood");
            Debug.Log($"RUNE_ALBUM_OK pages=3 templates=3 pieces={restored.tide.works.Count} free=1 tower={tower.Elevation+Wharf.Rise:F2} repair=1 wood={restored.wood}");
        }
    }
}
