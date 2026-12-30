using System.Collections;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        IEnumerator HuntLand()
        {
            Tap("hunt");hunt.Select(2);
            hunt.Begin(false,false,false);
            yield return Wait(12);
            var field=hunt.World.field;
            var path=new StringBuilder();
            var board=new StringBuilder();
            var hits=new Collider[24];
            int dry=0,blocked=0,shallow=0,sea=0;
            const int layer=~((1<<8)|(1<<4));
            for(int z=80;z>=-80;z--)
            {
                for(int x=-80;x<=80;x++)
                {
                    var p=new Vector2(x,z)*.5f;
                    float bed=field.Ground(p);
                    float level=hunt.Tides.Level(p);
                    var probe=p.Up(bed+.54f);
                    int n=Physics.OverlapCapsuleNonAlloc(probe,probe+Vector3.up,.314f,hits,layer,QueryTriggerInteraction.Ignore);
                    char c=n>0?'#':bed>level+.11f?field.OnPath(p)?'+':bed>2?'^':'.':bed>=level-.42f?'~':' ';
                    if(c=='#')blocked++;
                    else if(c==' ')sea++;
                    else if(c=='~')shallow++;
                    else dry++;
                    path.AppendFormat(CultureInfo.InvariantCulture,"{0:F1}\t{1:F1}\t{2:F3}\t{3:F3}\t{4}\t",p.x,p.y,bed,level,c);
                    for(int j=0;j<n;j++)path.Append(hits[j].name).Append('/');
                    path.AppendLine();
                    if(x%2==0 && z%2==0 && Abs(x)<=64 && Abs(z)<=64)board.Append(c);
                }
                if(z%2==0 && Abs(z)<=64)board.AppendLine(" "+(z/2));
            }
            File.WriteAllText(Path.Combine(proofDir,"land.tsv"),path.ToString());
            File.WriteAllText(Path.Combine(proofDir,"chart.txt"),board.ToString());
            Check(dry>540 && blocked>610 && sea>2500,"Map samples "+dry+" "+blocked+" "+sea);
            int index=0;
            hunt.ViewBuild=true;
            hunt.CameraYaw=0;
            foreach(var p in new[]{new Vector2(-17,5),new Vector2(-16,-12),
                new Vector2(0,-19),new Vector2(16,-11),new Vector2(17,5),new Vector2(-12,16)})
            {
                var place=field.Place(p,.21f);
                hunt.Warp(0,place);
                yield return Still("zone-"+index++,8);
            }
            Debug.Log($"RUNE_LAND_OK dry={dry} blocked={blocked} sea={sea} shallows={shallow}");
        }
    }
}
