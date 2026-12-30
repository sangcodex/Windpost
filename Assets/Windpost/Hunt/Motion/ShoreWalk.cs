using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        // A wet hunter can use both hands on a steep bank or the boarding edge
        // of a designated landing. Keep the controller active for every move.
        void TraverseBeach(int i,ref Vector3 velocity)
        {
            var h=State.players[i];
            var b=motors[i];
            bool was=h.scrambling;
            h.scrambling=false;
            if(h.pos.y<1.46f && h.wet>0 && velocity.sqrMagnitude>.001f && h.slide<=0 &&
                (h.swimming || h.ground || was || h.vertical<0))
            {
                var p=h.pos.Flat();
                var dir=velocity.Flat().normalized;
                float ground=World.field.Ground(p);
                float rise=World.field.Ground(p+dir*.39f)-ground;
                float slope=rise/.39f;
                if(h.speed>.08f && (h.swimming || was) && Tides.DeckEdge(h,dir,out float gap))
                {
                    h.scrambling=true;
                    h.speed=gap>.25f?.31f:1.91f;
                    h.vertical=Clamp((gap+.11f)*14,.21f,3.56f);
                    velocity=dir.Up(0)*h.speed;
                }
                else if(slope>.76f && slope<2.45f && ground+.34f>h.pos.y)
                {
                    h.scrambling=true;
                    float speed=Min(h.speed,3.76f/Sqrt(1+slope*slope));
                    velocity=dir.Up(0)*speed;
                    h.speed=speed;
                    h.vertical=speed*slope-.43f;
                }
                else if(was && !h.swimming)h.vertical=-2;
            }
            if(was!=h.scrambling)b.slopeLimit=h.scrambling?69:49;
        }
    }
}
