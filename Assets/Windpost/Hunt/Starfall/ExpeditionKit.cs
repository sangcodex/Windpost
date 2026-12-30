using UnityEngine;

namespace Windpost
{
    public sealed class ExpeditionKit : MonoBehaviour
    {
        public Transform[] bones;
        public AnimationClip[] clips;
        public SkinnedMeshRenderer garment,face,far;
        public Transform weapon;

        public void Detail(bool distant)
        {
            garment.enabled=face.enabled=!distant;
            far.enabled=distant;
        }

        public void Expression(string key,float amount)
        {
            int index=face.sharedMesh.GetBlendShapeIndex(key);
            if(index>=0)face.SetBlendShapeWeight(index,100*Mathf.Clamp01(amount));
        }

        public void Sample(string key,float phase)
        {
            foreach(var clip in clips)
                if(clip.name==key)
                {
                    clip.SampleAnimation(gameObject,clip.length*Mathf.Clamp01(phase));
                    return;
                }
            throw new System.ArgumentException("Unknown expedition clip "+key);
        }
    }
}
