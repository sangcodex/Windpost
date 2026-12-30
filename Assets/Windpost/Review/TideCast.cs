using System.Collections;
using UnityEngine;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        internal bool CastingCard,CastBust;

        void ComposeCard()
        {
            var aim=Me.pos+Vector3.up*(CastBust?1.256f:.858f);
            var position=aim+new Vector3(0,CastBust?.072f:.194f,CastBust?-1.42f:-3.24f);
            Eye.fieldOfView=CastBust?36:38;
            Eye.transform.SetPositionAndRotation(position,Quaternion.LookRotation(aim-position));
            LightGarment(aim,position+Vector3.right);
            Bodies[Local].Joint("Blink").localScale=Vector3.one;
        }
    }

    public sealed partial class BayGame
    {
        IEnumerator CastProof()
        {
            Check(Trial,"Isolated cast route required");
            Tap("hunt");
            yield return Wait(6);
            hunt.CastingCard=true;
            hunt.CastBust=Has("--cards");
            try
            {
                int captured=0;
                for(int i=0;i<StarfallWardrobe.Count;i++)
                {
                    captured++;
                    var look=StarfallWardrobe.Look(i);
                    string name=System.IO.Path.GetFileName(look.Traveller);
                    hunt.Select(look.Role,i,look.Weapon);
                    Traveler.yaw=191;
                    yield return Still(name,7);
                    Check(!hunt.Bodies[0].expedition.Kit && Traveler.appearance==i,"Wrong cast "+name);
                    CheckCrewModel(0);
                    if(hunt.CastBust)continue;
                    Traveler.yaw=270;
                    yield return Still(name+"-side");
                    Traveler.yaw=0;
                    yield return Still(name+"-back");
                }
                Debug.Log($"TIDE_CAST_OK looks={captured} cards={hunt.CastBust}");
            }
            finally{hunt.CastingCard=false;}
        }
    }
}
