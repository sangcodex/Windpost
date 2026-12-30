using System;
using UnityEngine;

namespace Windpost
{
    public enum CatchKind { Dart, Copper, Seventh }
    public enum CastPhase { Idle, Swing, Waiting, Bite, Haul, Show }

    [Serializable]
    public struct CatchLot
    {
        public int copper,lights;
        public bool Valid(int count)=>(uint)copper<=(uint)count && (uint)lights<=(uint)(count-copper);
        public int Simple(int count)=>count-copper-lights;
        public CatchKind Best=>lights>0?CatchKind.Seventh:copper>0?CatchKind.Copper:CatchKind.Dart;
        public CatchKind Take(ref int count,bool premium=false)
        {
            if(count<=0)throw new InvalidOperationException("Empty fish basket");
            CatchKind kind=premium?Best:Simple(count)>0?CatchKind.Dart:copper>0?CatchKind.Copper:CatchKind.Seventh;
            if(kind==CatchKind.Copper)copper--;
            if(kind==CatchKind.Seventh)lights--;
            count--;
            return kind;
        }

        public void Put(ref int count,CatchKind kind)
        {
            if(count>=HuntState.MaxStock)throw new InvalidOperationException("Full fish basket");
            if(kind==CatchKind.Copper)copper++;
            if(kind==CatchKind.Seventh)lights++;
            count++;
        }

        public int Price=>Best==CatchKind.Seventh?14:Best==CatchKind.Copper?7:4;
    }

    [Serializable]
    public struct Pole
    {
        public CastPhase phase;
        public CatchKind kind;
        public Vector2 hook;
        public float age,wait,yaw;
        public int casts,seen,caught,size,longest;
        public bool seated;
        public bool Active=>phase!=CastPhase.Idle;
        public bool Valid=>(uint)phase<=(uint)CastPhase.Show && (uint)kind<=2 &&
            Roadstead.InBounds(hook) && age>=0 && age<12 && wait>=0 && wait<9 && Mathf.Abs(yaw)<=720 &&
            (uint)seen<=7 && (uint)casts<=HuntState.MaxStock && (uint)caught<=HuntState.MaxStock &&
            (uint)size<=125 && (uint)longest<=125;

        public float Window=>kind==CatchKind.Seventh?.94f:kind==CatchKind.Copper?1.27f:1.56f;
        public float Bait=>phase==CastPhase.Bite?1-Mathf.Clamp01(age/Window):0;
    }

    public sealed partial class Hunter
    {
        public CatchLot basket;
        public Pole pole;
        internal void EatFish()=>basket.Take(ref fish);
    }
}
