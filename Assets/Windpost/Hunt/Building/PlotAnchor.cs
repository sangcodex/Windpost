using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    // Shared by picks, lodged arrows and shoe probes, never present on a ghost.
    public sealed class PlotAnchor : MonoBehaviour
    {
        internal WharfArt Art;

        internal float StepY(Vector3 point)
        {
            float forward=transform.InverseTransformPoint(point).z;
            return transform.position.y+Clamp(FloorToInt((forward+2)*4)+1,1,16)*.1875f;
        }

        internal static bool OnFlight(Vector3 p)
        {
            if(!Physics.Raycast(p+Vector3.up*.22f,Vector3.down,out var hit,.66f,
                ~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore) || hit.normal.y>.82f || hit.normal.y<.78f)return false;
            return hit.collider.GetComponentInParent<PlotAnchor>()?.Art?.source.type==Works.OakStair;
        }
    }
}
