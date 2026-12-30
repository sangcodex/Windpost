using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading.Tasks;
using UnityEngine;

namespace Windpost
{
    // One ordered command stream. The guest never submits a position, award or world record.
    sealed partial class HuntLink : IDisposable
    {
        [Serializable] sealed class Command
        {
            public int protocol,id,role,appearance,weapon,look;
            public float sent;
            public string ticket,invitation;
            public HuntInput input;
        }
        [Serializable] sealed class Frame
        {
            public float sent;
            public int ack,denied;
            public HuntState state;
        }
        readonly HuntSettings settings;
        readonly IPAddress address;
        readonly string ticket;
        readonly bool host;
        readonly byte[] incoming;
        readonly Queue<HuntInput> commands=new Queue<HuntInput>();
        readonly Frame frame=new Frame();
        readonly Command command=new Command();
        TcpListener listener;
        TcpClient socket;
        Task connecting;
        Task sending;
        int used;
        float lastRead,nextSend,nextTry;
        bool welcomed;
        HuntInput held;
        public bool Connected => welcomed && socket!=null;
        public int Ping {get;private set;}
        public string Guest;
        public int Packets {get;private set;}
        public int LastBytes {get;private set;}
        public string Status {get;private set;}="net.wait";

        public HuntLink(HuntSettings cfg,bool server,string ip,Hunter selection,bool trial,string guest,string invitation,string proofIdentity)
        {
            settings=cfg;host=server;Guest=guest;
            command.role=selection.role;command.weapon=selection.weapon;
            // Earlier hosts check appearance before the version. Allow an explicit mismatch reply.
            command.appearance=selection.appearance<StarfallWardrobe.LegacyCount?selection.appearance:selection.role;
            command.look=selection.appearance;
            incoming=new byte[cfg.maxMessage];
            if(host)
            {
                Invitation=RoomNumber();
                listener=new TcpListener(trial?IPAddress.Loopback:IPAddress.Any,cfg.port);
                listener.Start(2);
                return;
            }
            if(!IPAddress.TryParse(ip,out address) || address.AddressFamily!=AddressFamily.InterNetwork)
                throw new FormatException("IPv4 required");
            const string key="rune.traveler";
            Invitation=invitation;
            ticket=trial?proofIdentity:PlayerPrefs.GetString(key);
            if(string.IsNullOrEmpty(ticket))
            {
                ticket=Guid.NewGuid().ToString("N");
                PlayerPrefs.SetString(key,ticket);
                PlayerPrefs.Save();
            }
        }

        void Drop()
        {
            socket?.Close();socket=null;used=0;welcomed=false;
            connecting=null;sending=null;commands.Clear();held=default;
            frame.ack=0;nextTry=Time.realtimeSinceStartup+settings.retry;
            Status="net.wait";
        }
        public void Disconnect() => Drop();

        public void Poll(HuntGame game)
        {
            if(Refused!=0)return;
            float now=Time.realtimeSinceStartup;
            try
            {
                if(socket==null)
                {
                    if(host)
                    {
                        if(!listener.Pending())return;
                        socket=listener.AcceptTcpClient();
                    }
                    else
                    {
                        if(now<nextTry)return;
                        socket=new TcpClient(AddressFamily.InterNetwork);
                        connecting=socket.ConnectAsync(address,settings.port);
                    }
                    socket.NoDelay=true;
                    lastRead=now;
                }
                if(now-lastRead>settings.idleLimit){Drop();return;}
                if(connecting!=null)
                {
                    if(!connecting.IsCompleted)return;
                    connecting.GetAwaiter().GetResult();connecting=null;
                }
                if(host && listener.Pending())listener.AcceptTcpClient().Close();
                if(sending!=null && sending.IsCompleted)
                {
                    sending.GetAwaiter().GetResult();sending=null;
                }
                if(socket.Client.Poll(0,SelectMode.SelectRead) && socket.Available==0){Drop();return;}
                int count=Math.Min(incoming.Length-used,socket.Available);
                if(count==0)return;
                used+=socket.GetStream().Read(incoming,used,count);
                int start=0;
                for(int end=0;end<used;end++)
                {
                    if(incoming[end]!=10)continue;
                    string json=Encoding.UTF8.GetString(incoming,start,end-start);
                    start=end+1;
                    if(host)
                    {
                        var c=JsonUtility.FromJson<Command>(json);
                        if(c!=null && c.protocol==HuntState.Format)c.appearance=c.look;
                        if(c==null || (uint)c.role>=5 || !StarfallWardrobe.Known(c.appearance) || (uint)c.weapon>=6 || !c.input.Valid ||
                           !(c.sent>=0 && c.sent<1e9f) || c.id<=0 ||
                           string.IsNullOrEmpty(c.ticket) || c.ticket.Length>64)throw new InvalidDataException("Rejected input");
                        if(c.id<=frame.ack)continue;
                        if(!Welcome(game,c))return;
                        frame.ack=c.id;frame.sent=c.sent;
                        held=c.input;
                        held.ClearEdges();
                        if(c.input.Edge)
                        {
                            if(commands.Count>=32)throw new InvalidDataException("Command overflow");
                            commands.Enqueue(c.input);
                        }
                    }
                    else
                    {
                        var f=JsonUtility.FromJson<Frame>(json);
                        if(f!=null && f.denied!=0)
                        {
                            Refused=f.denied;
                            Drop();
                            return;
                        }
                        if(f?.state==null || !f.state.Valid())throw new InvalidDataException("Rejected frame");
                        Ping=Mathf.RoundToInt((now-f.sent)*1000);
                        if(!welcomed)game.Tides.ResetStream();
                        game.State=f.state;
                        if(!welcomed){game.Combat.Prime();game.Wilds.Apply();}
                    }
                    Packets++;welcomed=true;Status="net.up";lastRead=now;
                }
                if(start>0){used-=start;Buffer.BlockCopy(incoming,start,incoming,0,used);}
                if(used>=incoming.Length)throw new InvalidDataException("Packet limit");
            }
            catch(Exception ex) when(ex is SocketException || ex is IOException || ex is InvalidDataException ||
                                     ex is ArgumentException || ex is ObjectDisposedException)
            {
                Debug.LogWarning("Hunt link reset: "+ex.Message);Drop();
            }
        }

        public HuntInput Take()
        {
            return commands.Count>0?commands.Dequeue():held;
        }

        public void Send(HuntState state,HuntInput input)
        {
            if(socket==null || connecting!=null || (host && !welcomed))return;
            float now=Time.realtimeSinceStartup;
            if(!host && input.Edge)
            {
                if(commands.Count<16)commands.Enqueue(input);
            }
            if(sending!=null || (now<nextSend && (host || commands.Count==0)))return;
            nextSend=now+1f/settings.sendRate;
            if(host)frame.state=state;
            else
            {
                command.protocol=HuntState.Format;command.id++;command.sent=now;
                command.invitation=welcomed?null:Invitation;
                command.ticket=ticket;command.input=commands.Count>0?commands.Dequeue():input;
            }
            byte[] data=Encoding.UTF8.GetBytes((host?JsonUtility.ToJson(frame):JsonUtility.ToJson(command))+"\n");
            LastBytes=data.Length;
            if(data.Length>=settings.maxMessage){Debug.LogError("Hunt message exceeds configured limit");Drop();return;}
            try{sending=socket.GetStream().WriteAsync(data,0,data.Length);}
            catch(IOException){Drop();}
            catch(SocketException){Drop();}
        }

        public void Dispose(){Drop();listener?.Stop();}
    }
}
