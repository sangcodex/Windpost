using UnityEngine;

namespace Windpost
{
    public sealed partial class CharacterShowcase
    {
        Material dial;
        void SetStage()
        {
            var sheet=new Mesh{name="Engraved dial"};
            sheet.vertices=new[]{new Vector3(-85,-65,16),new Vector3(85,-65,16),
                new Vector3(-85,65,16),new Vector3(85,65,16)};
            sheet.triangles=new[]{0,1,2,1,3,2};
            dial=new Material(Resources.Load<Shader>("Starfall/Compass"));
            Art.Surface(eye.transform,sheet,dial,false);
        }

        void Backdrop()=>dial.SetColor("_Ink",horizon[background]);
    }
}
