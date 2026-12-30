using System;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using UnityEngine;

namespace Windpost
{
    sealed partial class HuntLink
    {
        public string Invitation { get; private set; }
        public bool Offered { get; private set; }
        public int Refused { get; private set; }
        public const int VersionMismatch=1, WrongCode=2, Reserved=3;
        [Serializable] sealed class Refusal { public int denied; }

        static string RoomNumber()=>System.Security.Cryptography.RandomNumberGenerator.GetInt32(100000,1000000).ToString();

        public static bool ValidInvitation(string value)
        {
            if(value==null || value.Length!=6)return false;
            foreach(char c in value)if(c<'0' || c>'9')return false;
            return true;
        }

        public bool Offer()
        {
            if(!host || Connected || string.IsNullOrEmpty(Guest))return false;
            string previous=Invitation;
            do {Invitation=RoomNumber();} while(Invitation==previous);
            Offered=true;
            return true;
        }

        bool Welcome(HuntGame game,Command input)
        {
            if(input.protocol!=HuntState.Format)return Refuse(VersionMismatch);
            if(!welcomed && input.invitation!=Invitation)return Refuse(WrongCode);
            if(!string.IsNullOrEmpty(Guest) && Guest!=input.ticket && !Offered)return Refuse(Reserved);
            if(!welcomed)
            {
                Guest=input.ticket;
                Offered=false;
                game.Join(input.role,input.appearance,input.weapon,Guest);
            }
            return true;
        }

        bool Refuse(int reason)
        {
            var bytes=System.Text.Encoding.UTF8.GetBytes(JsonUtility.ToJson(new Refusal{denied=reason})+"\n");
            socket.GetStream().Write(bytes,0,bytes.Length);
            Drop();
            return false;
        }

        public static string LocalAddress()
        {
#if !UNITY_WEBGL || UNITY_EDITOR
            try
            {
                string other=null;
                foreach(var device in NetworkInterface.GetAllNetworkInterfaces())
                {
                    if(device.OperationalStatus!=OperationalStatus.Up ||
                       device.NetworkInterfaceType==NetworkInterfaceType.Loopback ||
                       device.NetworkInterfaceType==NetworkInterfaceType.Tunnel)continue;
                    foreach(var item in device.GetIPProperties().UnicastAddresses)
                    {
                        var ip=item.Address;
                        if(ip.AddressFamily!=AddressFamily.InterNetwork || IPAddress.IsLoopback(ip))continue;
                        var bytes=ip.GetAddressBytes();
                        if(bytes[0]!=10 && !(bytes[0]==192 && bytes[1]==168) &&
                           !(bytes[0]==172 && bytes[1]>=16 && bytes[1]<=31))continue;
                        if(device.NetworkInterfaceType==NetworkInterfaceType.Wireless80211 ||
                           device.NetworkInterfaceType==NetworkInterfaceType.Ethernet)return ip.ToString();
                        other=ip.ToString();
                    }
                }
                return other;
            }
            catch(Exception ex) when(ex is NetworkInformationException || ex is SocketException ||
                                       ex is NotSupportedException)
            {
                Debug.LogWarning("Network interfaces unavailable: "+ex.GetType().Name);
            }
#endif
            return null;
        }
    }

    public sealed partial class HuntGame
    {
        internal string Invitation="";
        bool showAddress;
        string address;

        internal bool OfferTransfer()
        {
            if(!Host || Link==null || !State.guestKnown || State.players[1].active ||
               !Link.Offer())return false;
            Toast(T("voyage.change"));
            return true;
        }

        void RoomPanel(float left,float top)
        {
            float x=left-416;
            Bar(x-20,top-30,375,306,Dark,12);
            if(checkingGuest)
            {
                Text(T("voyage.handover"),x,top,326,45,30,Gold,true,true);
                Text(T("voyage.note"),x,top+40,335,112,17,Paper);
                if(Button(T("voyage.allow"),x,top+156,335,47,true))
                {
                    if(!OfferTransfer())Toast(T("voyage.offline"));
                    checkingGuest=false;
                }
                if(Button(T("voyage.return"),x,top+214,335,40))checkingGuest=false;
                return;
            }
            Text(T("voyage.room",Link.Invitation,config.port),x,top-5,335,45,22,Gold,true);
            if(Button(T(showAddress?"voyage.hide":"voyage.show"),x,top+52,335,40))
            {
                showAddress=!showAddress;
                if(showAddress)address=HuntLink.LocalAddress();
            }
            if(showAddress)Text(T(address==null?"voyage.noaddress":"voyage.contact",address),x,top+94,335,48,17,Paper,true);
            if(Link.Offered)
            {
                Text(T("voyage.pending"),x,top+156,335,41,20,Green,true);
                Text(T("voyage.offered"),x,top+201,335,43,17,Paper,true);
            }
            else if(State.guestKnown && !State.players[1].active)
            {
                if(Button(T("voyage.handover"),x,top+182,335,46))checkingGuest=true;
            }
            else Text(T(State.players[1].active?"net.up":"net.wait"),x,top+167,335,55,20,Green,true);
        }
    }
}
