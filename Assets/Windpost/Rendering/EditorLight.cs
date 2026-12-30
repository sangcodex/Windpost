using UnityEngine;

namespace Windpost
{
    /// <summary>Static lighting for the editable model collection, separate from the live village clock.</summary>
    [ExecuteAlways]
    public sealed class EditorLight : MonoBehaviour
    {
        void OnEnable()
        {
            Shader.SetGlobalColor("_BaySky",new Color(.56f,.65f,.749f));
            Shader.SetGlobalColor("_BayGround",new Color(.31f,.257f,.204f));
            Shader.SetGlobalColor("_BayHaze",new Color(.59f,.774f,.805f));
            Shader.SetGlobalColor("_BayZenith",new Color(.135f,.328f,.687f));
            Shader.SetGlobalVector("_BaySun",new Vector4(-.38f,.74f,.55f,1));
            Shader.SetGlobalVector("_BayWeather",new Vector4(130,.012f,.15f,0));
            Shader.SetGlobalVector("_BayClimate",Vector4.zero);
            Shader.SetGlobalFloat("_ModelClay",0);
        }
    }
}
