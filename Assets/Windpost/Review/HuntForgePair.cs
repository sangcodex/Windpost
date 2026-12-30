using System.Collections;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator FourthEditionGreeting()
        {
            Check(Trial && Has("--hunt-host-forge"),"Isolated host required");
            using var older=new TcpClient();
            older.Connect(IPAddress.Loopback,HuntSettings.Load().port);
            var stream=older.GetStream();
            string greeting="{\"protocol\":4,\"id\":1,\"role\":0,\"weapon\":4,\"appearance\":6,"+
                "\"ticket\":\"fourth\",\"invitation\":\""+hunt.Link.Invitation+"\"}\n";
            var data=Encoding.UTF8.GetBytes(greeting);
            stream.Write(data,0,data.Length);
            using var reader=new StreamReader(stream);
            var reply=reader.ReadLineAsync();
            yield return Until("fourth edition refusal",()=>reply.IsCompleted,6);
            Check(reply.Result=="{\"denied\":"+HuntLink.VersionMismatch+"}" && !hunt.Link.Connected &&
                !hunt.State.guestKnown && !hunt.State.players[1].active,"Version changed guest seat");
            Debug.Log("STARFALL_PROTOCOL_OK previous=4 declined=1 seatFree=1");
        }

        IEnumerator PairOpen(string scenario,bool guest,bool resume=false)
        {
            Time.captureFramerate=0;
            Application.targetFrameRate=60;
            Tap("hunt");
            if(scenario=="forge")hunt.Select(guest?0:3,guest?StarfallWardrobe.Strand:StarfallWardrobe.Drift,guest?1:3);
            else hunt.Select(guest?2:4,guest?3:0,guest?1:3);
            string path=Path.Combine(proofDir,"..","hunt-host-"+scenario,"invitation");
            if(guest)yield return ReadRoom(path);
            hunt.Begin(resume && !guest,true,guest);
            Check(hunt.Running,"Opening paired voyage");
            if(!guest && scenario=="forge")yield return FourthEditionGreeting();
            if(!guest)PublishRoom(path);
            yield return Until("crew on board",()=>hunt.Link.Connected && hunt.State.players[1].active,23);
        }

        IEnumerator HuntForgePair()
        {
            bool guest=Has("--hunt-guest-forge");
            yield return PairOpen("forge",guest);
            Check(hunt.State.players[0].appearance==StarfallWardrobe.Drift &&
                hunt.State.players[1].appearance==StarfallWardrobe.Strand,"Initial crew appearance");
            if(!guest)
            {
                var s=hunt.State;
                for(int i=1;i<=4;i++)hunt.Story(i);
                s.oreBank=1;
                for(int i=0;i<2;i++)
                {
                    s.players[i].ore=0;
                    s.players[i].fish=1;
                    hunt.Warp(i,new Vector3(i==0?7.54f:8.55f,420.05f,5.45f));
                }
            }
            yield return Until("smith stock",()=>hunt.State.stage==4 && Traveler.pos.y>419);
            yield return Wait(14);
            Check(hunt.State.wardrobe.Owns(StarfallWardrobe.Evelyn) && hunt.State.wardrobe.Owns(StarfallWardrobe.Kael),
                "Missing adventure outfits");
            CheckStarfallModel(0);
            CheckStarfallModel(1);
            Check(hunt.Station(Traveler)==GearPlace.Smith,"Smith location "+Traveler.pos);
            var order=new GearOrder{action=GearAction.Temper,shared=true};
            for(int j=0;j<3;j++)
            {
                hunt.Driven=new HuntInput{gear=order};
                yield return Wait(4);
            }
            yield return Until("two requests",()=>hunt.State.players[1].noticeId>=3 && hunt.State.players[0].noticeId>=3);
            bool SingleSpend(HuntState s)=>s.players[0].level+s.players[1].level==3 && s.oreBank==0 &&
                s.keep.strikes==1 && s.players[0].gear.revision+s.players[1].gear.revision==1;
            Check(SingleSpend(hunt.State),"Double temper");
            Debug.Log($"FORGE_RACE seat={hunt.Local} levels={hunt.State.players[0].level}/{hunt.State.players[1].level} shared={hunt.State.oreBank}");
            yield return Still("01-temper");
            if(!guest)
            {
                hunt.Warp(0,new Vector3(-8.54f,420.06f,3.32f));
                hunt.Warp(1,new Vector3(-7.52f,420.06f,3.32f));
            }
            yield return Until("serving",()=>hunt.Station(Traveler)==GearPlace.Kitchen);
            var cook=new GearOrder{action=GearAction.Cook,revision=Traveler.gear.revision};
            hunt.Driven=new HuntInput{gear=cook};
            yield return Until("dinners",()=>hunt.State.players[1].fish+hunt.State.players[0].fish==0);
            hunt.Driven=new HuntInput{gear=cook};
            yield return Wait(9);
            Check(Traveler.supplies==5,"Duplicated food");
            if(guest)
            {
                hunt.Driven=new HuntInput{gear=new GearOrder{action=GearAction.Wear,slot=4,revision=Traveler.gear.revision}};
            }
            yield return Until("guest equipment",()=>hunt.State.players[1].weapon==4);
            if(!guest)
            {
                hunt.Story(5);
                hunt.Story(6);
            }
            yield return Until("crew wardrobe",()=>hunt.State.wardrobe.Owns(StarfallWardrobe.Meteor));
            hunt.Driven=new HuntInput{gear=new GearOrder{action=GearAction.Clothes,
                item=guest?StarfallWardrobe.Meteor:StarfallWardrobe.MoonRose,revision=Traveler.gear.revision}};
            bool Dressed()=>hunt.State.players[0].appearance==StarfallWardrobe.MoonRose &&
                hunt.State.players[1].appearance==StarfallWardrobe.Meteor &&
                hunt.State.players[0].weapon==HuntMoves.Twins && hunt.State.players[1].weapon==HuntMoves.Heavy;
            yield return Until("matched cabin outfits",Dressed);
            yield return Wait(2);
            CheckStarfallModel(0);
            CheckStarfallModel(1);
            if(!guest)
            {
                hunt.Warp(0,hunt.World.field.Place(new Vector2(-12.6f,14.01f),.035f));
                hunt.Warp(1,hunt.World.field.Place(new Vector2(-11.84f,14.14f),.035f));
                hunt.State.players[0].yaw=12;
                hunt.State.players[1].yaw=-16;
            }
            yield return Until("lost post",()=>Traveler.pos.y<3);
            yield return Wait(11);
            hunt.Driven=new HuntInput{attack=true,yaw=guest?-16:12};
            yield return Until("paired attack",()=>hunt.State.fight.duel[0].series>0 && hunt.State.fight.duel[1].series>0);
            yield return Still("03-crew-cut",2);
            yield return Until("crate broken",()=>hunt.State.salvage.Gone(Repair.Driftwood));
            yield return Wait(9);
            hunt.Driven=new HuntInput{interact=true};
            yield return Until("crate gone",()=>hunt.State.salvage.Taken(Repair.Driftwood));
            yield return Wait(15);
            Check(hunt.State.wood==85,"Twice claimed salvage");
            if(guest)hunt.Driven=new HuntInput{mark=true};
            yield return Until("guest signal",()=>hunt.State.markOwner==1);
            yield return Still("02-salvage",12);
            int level=Traveler.level;
            if(guest)
            {
                hunt.Link.Disconnect();
                yield return Until("crew returns",()=>hunt.Link.Connected && hunt.State.markOwner==0,17);
            }
            else
            {
                yield return Until("moor alone",()=>!hunt.State.players[1].active);
                hunt.State.markOwner=0;
                Check(hunt.Save(),"Save while partner away");
                yield return Until("reenter",()=>hunt.State.players[1].active,17);
            }
            CheckStarfallModel(0);
            CheckStarfallModel(1);
            Check(Dressed() && Traveler.level==level &&
                Traveler.fish==0 && Traveler.supplies==5 && hunt.State.wood==85 && hunt.State.salvage.Taken(Repair.Driftwood) &&
                hunt.State.keep.strikes==1 && hunt.State.oreBank==0 && hunt.State.Valid(),"Gear after rejoin");
            Debug.Log($"STARFALL_CREW_OK seat={hunt.Local} appearances={hunt.State.players[0].appearance}/{hunt.State.players[1].appearance} strikes={hunt.State.fight.duel[0].series}/{hunt.State.fight.duel[1].series} reconnect=1 packets={hunt.Link.Packets}");
            Debug.Log($"FORGE_PAIR_OK seat={hunt.Local} level={level} supplies={Traveler.supplies} wood={hunt.State.wood} weapon={Traveler.weapon} ping={hunt.Link.Ping}");
            if(!guest)yield return Wait(39);
        }
    }
}
