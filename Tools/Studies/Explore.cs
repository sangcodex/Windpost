using System;
using System.Linq;
using System.Collections.Generic;
using Windpost.Studies;

public static class Explore
{
    static string Diagram(Study s)
    {
        if(s is Trail t) return string.Join("\n",Enumerable.Range(0,5).Select(y=>string.Concat(Enumerable.Range(y*7,7).Select(i=>i==t.Last?'@':i==t.Echo?'*':t.Map[i]))));
        if(s is RainBeam b) return $"Pots: {b.Left}, {b.Right}. Torque: {b.Torque}. Water: {b.Water}. Next: "+string.Join(", ",b.Rain.Skip(s.Turn));
        if(s is Orchard o)return string.Join("\n",Enumerable.Range(0,3).Select(y=>string.Join(" ",Enumerable.Range(y*3,3).Select(i=>$"{i+1}{"^>v<"[o.Direction[i]]} {o.Colors[i]}"))))+"\nPath: "+string.Join(" ",o.Flight.Select(i=>i+1));
        if(s is Kite k)return $"Up: {k.Altitude} Tension: {k.Tension} Velocity: {k.Speed} Passed: {k.Passed}. Winds: "+string.Join(", ",k.Gust.Skip(s.Turn));
        if(s is Sluice l)return "Water: "+string.Join(", ",l.Water);
        throw new NotSupportedException();
    }
    public static void Main(string[] args)
    {
        var rules=new Dictionary<string,string>{
            {"trail","Use WASD, X waits. Six steps later a shadow moves. Stand on both seals at once."},
            {"rainbeam","A left D right X skip. Reach 12+ units, 0 torque. 3L-2R-1, stay within 13. Capacity 8/9."},
            {"orchard","Rotate 1-9 clockwise. From tile 7 pass the petals 2,1,3 in order."},
            {"kite","D climb A dive W glide. Cross altitudes 6,9,4,8 every 4 steps. Tolerance 1. Keep tension below 7."},
            {"sluice","Pour 1 AB 2 AC 3 BA 4 BC 5 CA 6 CB. Capacity 8/5/3. Goal 4/4/0."}
        };
        if(args.Length==0 || !rules.ContainsKey(args[0])){Console.WriteLine(string.Join(" ",Study.Names));return;}
        Study s=Study.New(args[0]);
        Console.WriteLine(rules[s.Id]);
        if(args.Length>1)
        {
            foreach(var c in args[1])
            {
                if(!s.Step(c))throw new InvalidOperationException("Illegal move "+c);
                Console.WriteLine($"{s.Turn} {c}: "+Diagram(s));
            }
        }
        else while(!s.End)
        {
            Console.WriteLine($"{s.Turn}/{s.Limit}\n{Diagram(s)}");
            var line=Console.ReadLine();
            if(string.IsNullOrEmpty(line))return;
            foreach(var c in line.ToLowerInvariant())s.Step(c);
        }
        Console.WriteLine(s.Won?"SOLVED":s.Lost?"FAILED":"PENDING");
    }
}
