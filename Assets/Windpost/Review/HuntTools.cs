using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntTools()
        {
            Tap("hunt");
            var kb=InputSystem.AddDevice<Keyboard>();
            var mouse=InputSystem.AddDevice<Mouse>();
            hunt.DeviceProof=true;
            IEnumerator KeyTap(params Key[] keys)
            {
                InputSystem.QueueStateEvent(kb,new KeyboardState(keys));
                yield return Wait(1);
                InputSystem.QueueStateEvent(kb,new KeyboardState());
                yield return Wait(2);
            }
            IEnumerator Point(int x,int z,bool click=false)
            {
                Vector2 pixel=lens.WorldToScreenPoint(new Vector3(x,hunt.Tides.Ocean,z));
                Check(pixel.y>0 && pixel.x>0 && pixel.y<Screen.height && pixel.x<Screen.width,"Pointer off screen");
                var state=new MouseState{position=pixel};
                InputSystem.QueueStateEvent(mouse,state);
                yield return Wait(3);
                if(!click)yield break;
                InputSystem.QueueStateEvent(mouse,state.WithButton(MouseButton.Left));
                yield return Wait(1);
                InputSystem.QueueStateEvent(mouse,new MouseState{position=pixel});
                yield return Wait(3);
                Debug.Log($"RUNE_CLICK aim={x},{z} works={hunt.State.tide.works.Count} prompt={hunt.Prompt} note={Traveler.notice}");
            }
            yield return Wait(4);
            yield return KeyTap(Key.Digit4);
            Check(hunt.State.players[0].role==3,"Number key in lobby");
            hunt.Begin(false,false,false);
            hunt.CameraYaw=0;
            yield return Wait(16);
            yield return KeyTap(Key.F);
            Check(Traveler.weapon==4,"Weapon key");
            yield return KeyTap(Key.B);
            Check(hunt.Tides.Building,"Keyboard build mode");
            yield return Point(6,24);
            yield return Still("01-preview");
            yield return Point(6,24,true);
            var tide=hunt.State.tide;
            Check(tide.works.Count==1 && tide.works[0].at==new Vector2(6,24),"Pointer placement");
            yield return KeyTap(Key.Z);
            Check(tide.works.Count==0 && hunt.State.wood==80,"Undo");
            yield return KeyTap(Key.R);
            yield return KeyTap(Key.LeftShift,Key.R);
            yield return Point(6,24,true);
            Check(tide.works.Count==1 && tide.works[0].yaw==105,"Rotation");
            yield return KeyTap(Key.Z);
            for(int k=0;k<2;k++)yield return KeyTap(Key.R);
            for(int k=0;k<5;k++)yield return KeyTap(Key.LeftShift,Key.R);
            yield return Point(6,24,true);
            yield return KeyTap(Key.Digit2);
            yield return Point(10,24,true);
            Check(hunt.Tides.Sealed && hunt.State.wood==69,"Gate placement");
            yield return Point(8,21);
            yield return KeyTap(Key.N);
            Check(hunt.Tides.Naming,"Name input");
            foreach(char c in TideName())InputSystem.QueueTextEvent(kb,c);
            yield return Still("02-name");
            yield return KeyTap(Key.Enter);
            Check(!hunt.Tides.Naming && tide.names.Count==1 && tide.names[0].title==TideName(),"Typed name");
            yield return Point(3,22);
            yield return KeyTap(Key.L);
            yield return Point(13,26);
            yield return KeyTap(Key.L);
            Check(tide.pattern.Count==2,"Blueprint selection");
            yield return Point(3,26);
            yield return KeyTap(Key.Y);
            Check(tide.works.Count==4 && hunt.State.wood==58,"Blueprint paste");
            yield return KeyTap(Key.Z);
            Check(tide.works.Count==2 && hunt.State.wood==69,"Blueprint undo");
            yield return Point(13,21);
            yield return Still("03-built",144);
            yield return KeyTap(Key.Tab);
            Check(hunt.Tides.Housing,"House tab");
            yield return Point(8,21,true);
            Check(tide.works.Count==3 && tide.works[2].type==Works.Shelter,"Roofed shelter");
            yield return Still("03-house");
            yield return Point(2,24);
            yield return Still("03-village");
            yield return KeyTap(Key.Tab);
            yield return KeyTap(Key.B);
            yield return KeyTap(Key.I);
            yield return Still("04-pack");
            yield return KeyTap(Key.I);
            yield return Wait(9);
            yield return KeyTap(Key.F5);
            yield return KeyTap(Key.Escape);
            yield return Still("05-pause");
            yield return KeyTap(Key.Escape);
            yield return Wait(10);
            Debug.Log($"RUNE_TOOLS_OK weapon={Traveler.weapon} title={tide.names[0].title} area={hunt.Tides.PoolArea} blueprint={tide.pattern.Count} wood={hunt.State.wood}");
            hunt.DeviceProof=false;
            InputSystem.RemoveDevice(kb);
            InputSystem.RemoveDevice(mouse);
            yield return HuntRecovery();
        }

        IEnumerator HuntRecovery()
        {
            var path=Path.Combine(Application.persistentDataPath,"Proofs","Meter","quay.json");
            Check(Trial && Has("--hunt-tools") && File.Exists(path),"Requires isolated test save");
            hunt.Warp(0,new Vector3(8,.81f,21));
            Traveler.hp=38;
            yield return ActionAt();
            Check(Traveler.hp==100 && Traveler.notice=="works.rested","Shelter rest");
            int total=hunt.State.wood;
            Check(hunt.Save(),"Initial safety snapshot");
            Directory.CreateDirectory(path+".part");
            try
            {
                hunt.Leave();
                Check(!hunt.Exit && hunt.Running,"Exit after failed save");
            }
            finally{Directory.Delete(path+".part");}
            hunt.Leave();
            yield return Wait(16);
            Check(hunt==null && page==Page.Title && world.root.gameObject.activeSelf,"Return to bay");
            var damaged=JsonUtility.FromJson<HuntBook>(File.ReadAllText(path));
            damaged.world.tide.levels="AAAB";
            File.WriteAllText(path,JsonUtility.ToJson(damaged));
            Tap("hunt");
            hunt.Begin(true,false,false);
            yield return Wait(10);
            Check(hunt.Running && File.Exists(path+".bak") && hunt.State.wood==total &&
                hunt.Tides.Sealed && hunt.State.tide.pattern.Count==2,"Backup recovery");
            Check(hunt.Save(),"Restored save");
            yield return Still("06-recovered");
            Debug.Log($"RUNE_RECOVER_OK backup=1 blocked_exit=1 shelter_hp={Traveler.hp} wood={total}");
        }
    }
}
