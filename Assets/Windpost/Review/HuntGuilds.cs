using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.Roadstead;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator DockKey(Key key,int before=2,int after=4)
        {
            PlugIn();
            yield return Wait(before);
            yield return Stroke(key);
            Unplug();
            yield return Wait(after);
        }

        IEnumerator SoundingsProof()
        {
            var s=hunt.State;
            var p=new Vector2(76,24);
            var sea=new Vector2(-100,95);
            PlugIn();
            yield return Wait(6);
            yield return Stroke(Key.P);
            Check(hunt.CompassOpen && hunt.SeaChart,"Did not reach chart");
            yield return Stroke(Key.Digit2);
            yield return PointMouse(hunt.ChartPixel(p),true);
            yield return Still("01-wharf",4);
            Check(s.markOwner==0 && s.marker.Flat()==p && s.keep.master.port==p && s.Valid(),"No offshore pin "+s.marker);
            yield return Stroke(Key.Tab);
            Check(!hunt.SeaChart,"Chart scale");
            yield return Still("02-fold");
            yield return Stroke(Key.Tab);
            yield return Stroke(Key.Digit3);
            yield return PointMouse(hunt.ChartPixel(sea),true);
            Check(s.keep.master.risk==sea && s.keep.master.revision==2,"Map edge");
            yield return Still("03-atlas");
            yield return Stroke(Key.Digit4);
            Check(!hunt.SeaChart,"Land boundaries");
            yield return PointMouse(hunt.ChartPixel(new Vector2(-7,22)),true);
            Check(!hunt.Plotting,"Started outlining at sea");
            yield return Stroke(Key.P);
            Unplug();
            yield return Wait(9);
            var outside=new ChartStroke{id=0,p=new Vector2(65,-130),set=true,revision=2};
            var bad=new ChartStroke{id=3,p=p,q=sea,set=true,revision=2};
            Check(!bad.Safe && !outside.Safe,"Bounds");
            hunt.Driven=new HuntInput{stroke=outside};
            yield return Wait(4);
            Check(s.keep.master.revision==2 && s.keep.master.Valid,"Out of bounds plan");
            yield return DockKey(Key.L,4,6);
            Check(hunt.Leaf==4 && hunt.PackVisible,"Missing ledger");
            yield return Still("04-notes");
            yield return DockKey(Key.L);
        }

        IEnumerator Barrel(int j)
        {
            var book=hunt.State.registry;
            var port=hunt.Roads;
            hunt.CameraYaw=-90;hunt.CameraPitch=18;
            yield return LaneTo(Berth(j)+Rack,8.064f);
            yield return Foot(StackAt(j));
            yield return Still("05-load-"+j);
            yield return DockKey(Key.E,2,22);
            Check(book.first==j+1 && !port.Load(j).gameObject.activeSelf,"Sample "+j+" "+Traveler.notice);
            if(j==0)
            {
                yield return DockKey(Key.E,1,9);
                Check(book.first==0 && port.Load(j).gameObject.activeSelf,"Cannot put sample down");
                yield return DockKey(Key.E,1,23);
            }
            Debug.Log($"GUILD_LOAD j={j} feet={Traveler.pos:F3} item={port.Parcel(j).position:F3} visible={port.Parcel(j).gameObject.activeSelf}");
            Check(port.Parcel(j).gameObject.activeInHierarchy && !port.Stock(j).gameObject.activeSelf &&
                port.BasketGap<.001f,"Display "+port.BasketGap);
            hunt.CameraPitch=4;
            hunt.CameraYaw=-68;
            yield return LaneTo(Berth(j)+Rack,7.537f);
            yield return Still("06-carry-"+j,10);
        }

        IEnumerator DownStair()
        {
            const int j=2;
            yield return LaneTo(-9,8.08f);
            yield return LaneTo(-9,11.04f,Deck);
            float water=hunt.Tides.Ocean;
            int descent=Clamp(CeilToInt((Deck-water+.197f)/.208f),3,10);
            var at=SaltPoint(-1,(descent-.5f)*.324f);
            at.y=Deck-descent*.208f;
            yield return Foot(at,.053f);
            yield return Wait(8);
            var depth=hunt.Tides.WaterDepth(Traveler.pos.Flat());
            Debug.Log($"GUILD_RAKE step={descent} ocean={hunt.Tides.Ocean:F3} floor={Traveler.pos.y:F3} depth={depth:F4} ground={Traveler.ground} swim={Traveler.swimming}");
            yield return Still("07-water",5);
            yield return DockKey(Key.R,2,13);
            Check(Traveler.tide && hunt.State.registry.first==j+1,"No herb water "+Traveler.notice);
            yield return LaneTo(-9,11.21f,Deck);
            yield return LaneTo(-9,7.4f);
        }

        IEnumerator TradeTest(int j)
        {
            var s=hunt.State;
            var book=s.registry;
            var port=hunt.Roads;
            int wood=s.wood;
            yield return LaneTo(Stall(j)-.31f,7.014f);
            hunt.CameraYaw=90;hunt.CameraPitch=9;
            yield return Foot(CounterAt(j));
            yield return Wait(4);
            yield return Still("08-stall-"+j);
            if(j==4)
            {
                yield return DockKey(Key.G,1,24);
                Check(Traveler.recorded && Traveler.voice==Voice.Bell && book.first==5,"No toll");
            }
            if(j==0 || j==5)
            {
                bool Bad()=>j==0?Valve(s.time+.07f)<.21f:Abs(Balance(s.time+.07f))>7.49f;
                bool Good()=>j==0?Valve(s.time+.07f)>.72f:Abs(Balance(s.time+.07f))<2.28f;
                for(int i=0;i<160 && !Bad();i++)yield return Wait(1);
                yield return DockKey(Key.E,1,2);
                Check(book.first==j+1 && s.wood==wood && Traveler.notice==(j==0?"roles.later":"roles.even"),"Bad time accepted "+Traveler.notice);
                for(int i=0;i<160 && !Good();i++)yield return Wait(1);
            }
            var key=j switch {2=>Key.R,3=>Key.X,4=>Key.G,_=>Key.E};
            yield return DockKey(key,1,4);
            Debug.Log($"GUILD_STAMP j={j} owned={book.first} stamped={book.sealedAt} feet={Traveler.pos:F3} reply={Traveler.notice} tier={s.wood} water={Traveler.tide} voice={Traveler.recorded}");
            yield return Still("09-dealt-"+j,3);
            Check(book.first==0 && book.sealedAt==(2<<j)-1 && s.wood==wood+3 &&
                port.Stock(j).gameObject.activeSelf && !port.Parcel(j).gameObject.activeSelf && s.Valid(),"Undelivered "+j);
            yield return DockKey(Key.E);
            Check(s.wood==wood+3 && !Traveler.tide && !Traveler.recorded,"Double delivery");
            yield return LaneTo(Stall(j)-.31f,7.63f);
        }

        IEnumerator HuntGuilds()
        {
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(18);
            var s=hunt.State;
            var b=s.registry;
            Check(hunt.Running && b.drawers==63 && b.met && b.sealedAt==0 && s.Valid() &&
                (Traveler.pos-BerthAt(3,.362f,3.3f)).magnitude<.171f && hunt.Tides.Moored,"Play hunt-roads first");
            int wood=s.wood,ore=s.oreBank,bread=Traveler.supplies;
            yield return SoundingsProof();
            yield return LaneTo(Berth(3)+.13f,7.82f);
            yield return LaneTo(-9,7.71f);
            for(int j=0;j<6;j++)
            {
                yield return Barrel(j);
                if(j==2)yield return DownStair();
                yield return TradeTest(j);
            }
            Check(s.wood==wood+18 && s.oreBank==ore+1 && Traveler.supplies==bread+1 && b.visited==63,"Delivery budget");
            yield return DockKey(Key.L);
            yield return Still("10-ledger");
            yield return DockKey(Key.L);
            yield return LaneTo(0,7.622f);
            yield return Foot(OfficeAt(0,2));
            yield return Foot(DrawerPoint(6));
            hunt.CameraPitch=-1;
            yield return DockKey(Key.E,14,20);
            yield return Still("11-hidden");
            Check(b.drawer==7 && b.unsealed && b.found && hunt.Roads.OpenLength>.312f && s.Valid(),"No seventh "+Traveler.notice);
            yield return Wait(94);
            yield return Foot(OfficeAt(.071f,2.175f));
            yield return LaneTo(0,7.78f);
            yield return LaneTo(Berth(3)+.13f,8.83f);
            yield return Foot(BerthAt(3,.357f,3.263f));
            Check(hunt.Save(),"Cannot save register");
            Debug.Log($"RUNE_GUILDS_OK drawers={b.drawers} stamps={b.sealedAt} paper={b.found} wood={s.wood-wood} ore={s.oreBank-ore} bread={Traveler.supplies-bread} marks={s.keep.master.marks}");
        }

        IEnumerator HuntWayBack()
        {
            Tap("hunt");hunt.Begin(true,false,false);
            yield return Wait(19);
            var s=hunt.State;
            var b=s.registry;
            Check(hunt.Running && b.found && b.visited==63 && b.sealedAt==63 && b.first==0 && s.keep.master.revision==2 &&
                s.keep.master.port==new Vector2(76,24) && s.keep.master.risk==new Vector2(-100,95) && s.Valid(),"Play hunt-guilds first");
            for(int j=0;j<6;j++)Check(!hunt.Roads.Load(j).gameObject.activeSelf && hunt.Roads.Stock(j).gameObject.activeSelf,"Lost delivery");
            hunt.CameraYaw=-90;hunt.CameraPitch=13;
            yield return Still("01-reload");
            yield return ActionAt();
            yield return Wait(13);
            Check(Traveler.boat,"No boat");
            yield return Pilot(new Vector2(66.64f,s.tide.boat.y));
            yield return Pilot(new Vector2(45,35));
            yield return Pilot(new Vector2(7.944f,35),"02-ebb");
            hunt.CameraYaw=180;
            yield return Pilot(new Vector2(8.6f,20.24f),"03-ward");
            yield return Still("04-tie");
            Check(hunt.Tides.Moored && s.tide.hull==100,"Mainland");
            yield return ActionAt();
            yield return Wait(18);
            Check(!Traveler.boat && Traveler.ground && (Traveler.pos.Flat()-new Vector2(6,20)).magnitude<2,"Gangway "+Traveler.pos);
            yield return Still("05-crossed");
            Check(hunt.Save(),"No homecoming");
            Debug.Log($"RUNE_WAYBACK_OK cargo={b.sealedAt} tide={hunt.Tides.Ocean:F3} gate={s.tide.hull} feet={Traveler.pos:F2} mooring={s.tide.boat:F3}");
        }
    }
}
