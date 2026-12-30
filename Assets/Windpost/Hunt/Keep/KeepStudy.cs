using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        static bool OnLookout(Hunter h)=>h.pos.x>8.8f && Abs(h.pos.y-Origin.y-Landing)<.24f &&
            h.pos.z>11.224f && h.pos.z<14.361f;

        // View a station from the hunter's standing position. A window has its own sill.
        internal bool Detail(Hunter h,out Vector3 eye,out float angle,out float tilt,out float lens)
        {
            angle=tilt=0;lens=51;
            eye=h.pos+Vector3.up*1.431f;
            if(h.pos.y<100 || h.AtRest || h.hp<=0 || !h.ground || h.boat || HuntBoot.OnFlight(h.pos))return false;
            var near=Near(h);
            var center=near.p+Vector3.up*1.023f;
            if(near.action==Station.Forge && h.pos.x>8.594f && h.pos.z>5.198f || near.action==Station.None)
            {
                if(OnLookout(h))
                {
                    eye=Origin+V(7.683f,-.738f,12.406f);
                    center=Origin+V(-1.41f,-3.29f,17.36f);
                    lens=68;
                }
                else if((h.pos-Origin-V(9.45f,0,5.534f)).sqrMagnitude<2.742f)
                {
                    // Lean toward the foot of the wheel or the trough, clear of the cutter's shoulder.
                    float side=h.pos.z>5.98f?1:-1;
                    eye=Origin+V(9.287f,1.802f,5.547f+side*1.186f);
                    center=Origin+V(10.197f,.841f,5.547f+side*.208f);
                    lens=62;
                    near=default;
                }
                else return false;
            }
            switch(near.action)
            {
                case Station.Leave:return false;
                case Station.Forge:
                    center=Origin+Centre+V(.091f,.036f,-.174f);
                    break;
                case Station.Cook:
                    center=Origin+V(-8.31f,1.052f,-1.278f);
                    break;
                case Station.Lift:
                    center=Origin+V(-9.555f,.971f,7.579f);
                    break;
                case Station.Cart:
                    center=Origin+V(-9.32f,-3.145f,5.81f);
                    break;
                case Station.Supper:
                    center=Origin+V(-9.104f,.989f,2.018f);
                    lens=69;
                    break;
                case Station.Archive:case Station.Bed:
                    center.y-=.285f;
                    break;
                case Station.MengDesk:
                    eye=near.p+V(-1.42f,1.295f,.25f);
                    center=near.p+V(-.05f,g.State.keep.readLog?.751f:1.113f,0);
                    lens=68;
                    break;
                case Station.Chair:
                    center=V(8.09f,421.054f,near.p.z);
                    lens=57;
                    break;
                case Station.Mirror:case Station.Wardrobe:case Station.Chest:case Station.Settle:
                    float rise=near.action==Station.Chest?.507f:near.action==Station.Settle?.699f:1.147f;
                    var piece=g.State.keep.chamber.Get(near.index);
                    center=piece.At(0,.137f).Up(424+rise);
                    eye=piece.At(.11f,near.action==Station.Chest?1.41f:1.865f).Up(425.328f);
                    lens=near.action==Station.Chest?49:66;
                    break;
                case Station.Tea:case Station.Writing:
                    center.y-=.159f;
                    break;
                case Station.Globe:
                    eye=near.p+(eye-near.p).Flat().normalized.Up(.83f)*1.616f;
                    center=near.p+Vector3.up*.941f;
                    lens=59;
                    break;
                case Station.Chart:
                    lens=62;
                    break;
                case Station.Shop:
                    eye=homes[near.index].position+V(.013f,1.474f,-.659f);
                    center=homes[near.index].position+V(0,1.319f,.821f);
                    lens=66;
                    if(Unfolding(near.index)>0)
                    {
                        center+=near.index==0?V(.126f,.111f,0):near.index==1?V(0,-.089f,0):V(-.113f,.061f,0);
                        lens=near.index==0?52:62;
                    }
                    break;
                case Station.Winch:
                    eye=Origin+V(.022f,-2.456f,-4.307f);
                    center=Origin+V(0,-2.202f,-7.38f);
                    lens=72;
                    break;
                case Station.Book:
                    center=Origin+V(-.492f,-2.948f,6.202f);
                    lens=74;
                    break;
                case Station.Latch:
                    center=lockFrame.position+V(0,1.324f,-.432f);
                    lens=61;
                    break;
                case Station.Relic:
                    center=prize.position+V(.053f,.181f,-.02f);
                    break;
                case Station.KeyBench:
                    eye=keyRack.position+V(.226f,1.416f,-1.636f);
                    center=keyRack.position+V(.033f,.961f,-.137f);
                    break;
                case Station.Salvage:
                    eye=chestLid.parent.position+V(1.239f,1.185f,.045f);
                    center=chestLid.parent.position+V(0,.384f,.014f);
                    break;
            }
            var delta=center-eye;
            if(delta.sqrMagnitude<.04f)return false;
            angle=Atan2(delta.x,delta.z)*Rad2Deg;
            tilt=Clamp(Atan2(-delta.y,delta.Flat().magnitude)*Rad2Deg,-24,64);
            if(delta.sqrMagnitude<1.1f)lens=Max(lens,67);
            return true;
        }
    }
}
