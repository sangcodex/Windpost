using System.Collections.Generic;
using UnityEngine;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        // Warm only the initial labels, at the real IMGUI scale. A single batch of
        // CJK glyphs monopolizes the first wardrobe repaint on a cold font atlas.
        readonly Queue<(string copy,int size,bool title)> typeQueue=new();
        bool typeReady;
        float nextType;
        void PrepareLettering()
        {
            if(Event.current.type!=EventType.Repaint || seaTime<nextType || titleOnly || typeReady && typeQueue.Count==0)return;
            if(!typeReady)
            {
                typeReady=true;
                void Add(int size,bool title,params string[] keys)
                {
                    string label="";
                    foreach(string key in keys)label+=T(key);
                    for(int i=0;i<label.Length;i+=13)
                        typeQueue.Enqueue((label.Substring(i,Mathf.Min(13,label.Length-i)),size,title));
                }
                Add(17,false,"sig.none");Add(16,false,"sig.pad","sig.key","sig.skip","sig.light.0");
                Add(22,true,"sig.menu.0","sig.menu.1","sig.menu.2","sig.menu.3","sig.menu.4","sig.menu.5","sig.menu.6");
                Add(24,true,"sig.menu.0","sig.menu.1");Add(20,false,"sig.chapter");
                Add(37,true,"sig.wardrobe","sig.lan");
                Add(17,false,"intro","outfit.school","outfit.skill."+role);
                Add(16,false,"outfit.recommend","portrait.wear","portrait.blade","sig.save","voyage.blank","outfit.loaded");
                Add(15,false,"portrait.spin");
                Add(18,false,"voyage.resume","voyage.start","sig.solo","continue","sig.back","sig.menu.3","sig.newKey",
                    "craft.freeNo","portrait.body","portrait.face","portrait.hand","portrait.series","portrait.dodge",
                    "portrait.skill","portrait.idle","starfall.play","role."+role+".info");
                for(int i=0;i<5;i++)
                {
                    Add(20,false,"role."+i);
                    Add(17,false,HuntMoves.Spells[i],HuntMoves.Labels[i]);
                }
                for(int owner=StarfallWardrobe.Evelyn;owner<=StarfallWardrobe.Lyssia;owner++)
                {
                    int look=StarfallWardrobe.Starter(owner);
                    Add(21,false,"starfall.name."+owner);
                    Add(27,true,"starfall.name."+owner);
                    Add(16,false,HuntMoves.Labels[StarfallWardrobe.Look(look).Weapon],"outfit."+look);
                    Add(18,false,"outfit."+look,HuntMoves.Labels[StarfallWardrobe.Look(look).Weapon]);
                }
            }
            if(typeQueue.Count==0)return;
            var entry=typeQueue.Dequeue();
            nextType=seaTime+(seaTime<5?.075f:.015f);
            var style=Face(entry.size,TextAnchor.MiddleLeft,entry.title);
            var old=style.normal.textColor;
            style.normal.textColor=Color.clear;
            style.Draw(new Rect(0,0,800,54),new GUIContent(entry.copy),false,false,false,false);
            style.normal.textColor=old;
        }
    }
}
