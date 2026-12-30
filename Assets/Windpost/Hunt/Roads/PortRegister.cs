using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // 0 is an empty hand. Other cargo references are one-based so a missing
    // value in an older book cannot become an extra basket of shells.
    [Serializable]
    public sealed class PortRegister
    {
        public int first,second,visited,sealedAt,drawers,drawer,stamps,lastReader,deliveryHands;
        public float[] signedAt=new float[6];
        public bool unsealed,found,met,opened,paused;
        public ShopRounds rounds;
        public float opening,printer,looked,turned,lastOrder,round,closeAt;
        public int Cargo(int seat)=>seat==0?first:second;

        public bool Valid()
        {
            if((uint)first>6 || (uint)second>6 || first!=0 && first==second ||
                (uint)visited>63 || (uint)sealedAt>63 || (sealedAt&visited)!=sealedAt ||
                (uint)drawers>63 || (uint)drawer>7 || (uint)stamps>HuntState.MaxStock || (uint)lastReader>1 ||
                (deliveryHands&sealedAt)!=deliveryHands || signedAt?.Length!=6 || !rounds.Valid(sealedAt) ||
                !(opening>=0 && opening<=1 && round>=0 && round<81 && Date(closeAt) &&
                  Date(printer) && Date(looked) && Date(turned) && Date(lastOrder)))
                return false;
            if(unsealed && sealedAt!=63 || found && !unsealed || drawer==7 && !unsealed)return false;
            for(int j=0;j<6;j++)if(!Date(signedAt[j]) || signedAt[j]>lastOrder ||
                signedAt[j]!=0 && (sealedAt&(1<<j))==0)return false;
            return (first==0 || Available(first)) && (second==0 || Available(second));
        }

        static bool Date(float t)=>t>=0 && t<1e9f;
        bool Available(int cargo)=>(sealedAt&(1<<(cargo-1)))==0 && (visited&(1<<(cargo-1)))!=0;

        internal void Visit(int index)=>visited|=1<<index;
        internal void Carry(int seat,int number)
        {
            if(seat==0)first=number;
            else second=number;
        }
    }
}
