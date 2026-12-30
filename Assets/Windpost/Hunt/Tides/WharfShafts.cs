using UnityEngine;

namespace Windpost
{
    sealed partial class WharfArt
    {
        public bool Wooden=>source.type switch
        {
            Works.Gate or Works.Pier or Works.Walk or Works.Rail or Works.Shelter or Works.Bench=>true,
            Works.OakFloor or Works.OakPillar or Works.OakStair or Works.OakDoor or Works.OakRail or
                Works.OakPanel or Works.OakWindow or Works.Gable or Works.Drawbridge or Works.CausewayBeam or
                Works.PierHead or Works.ChainGate or Works.LampChair or Works.StraitTable or Works.TidemarkBed or
                Works.SailChest or Works.PantryHutch or Works.RegistryShelf or Works.PortWardrobe or Works.FishBooth=>true,
            _=>false
        };

        public int Socket(Transform target)=>blade && target.IsChildOf(blade)?1:0;
        public Transform Mount(int socket)=>socket==0?root:socket==1?blade:null;
    }

    public sealed partial class HuntTides
    {
        WharfArt Holder(Collider collider)
        {
            if(!collider.transform.IsChildOf(root))return null;
            return collider.GetComponentInParent<PlotAnchor>()?.Art;
        }

        internal bool Timber(Collider hit)=>Holder(hit)?.Wooden==true;

        // A surviving arrow follows the leaf or hinge, including after a reload mid-motion.
        internal void Attach(Dart b,Collider hit)
        {
            var holder=Holder(hit);
            if(holder==null)return;
            b.mounting=holder.source.id;
            b.joint=holder.Socket(hit.transform);
            var mount=holder.Mount(b.joint);
            b.stud=mount.InverseTransformPoint(b.pos);
            b.shaft=mount.InverseTransformDirection(b.velocity.normalized);
        }

        void CarryArrows()
        {
            foreach(var arrow in game.State.fight.bolts)
            {
                if(arrow.mounting<=0 || arrow.stuck<=0)continue;
                var mount=pieces.TryGetValue(arrow.mounting,out var item)?item.Mount(arrow.joint):null;
                if(!mount)
                {
                    arrow.stuck=0;
                    arrow.mounting=0;
                    continue;
                }
                arrow.pos=mount.TransformPoint(arrow.stud);
                arrow.velocity=mount.TransformDirection(arrow.shaft);
            }
        }
    }
}
