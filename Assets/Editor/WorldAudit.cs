using System;
using System.Linq;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Windpost.Editor
{
    public static partial class Forge
    {
        public static void WorldAudit()
        {
            if (!Application.isBatchMode || Application.isPlaying)
                throw new InvalidOperationException("Run WorldAudit in a fresh batch editor.");
            var previous = Physics.simulationMode;
            try
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                Physics.simulationMode = SimulationMode.Script;
                using (var empty = new WorldChecks(new Town { seed = 116, starter = false }))
                    empty.BuildAndWalk();
                using (var village = new WorldChecks(Village.New(116, 0, true)))
                    village.Starter();
            }
            finally
            {
                Physics.simulationMode = previous;
            }
            Debug.Log("WORLD_AUDIT OK");
        }

        sealed class WorldChecks : IDisposable
        {
            const float Dt = 1f/60f;
            static readonly Vector2 West = new Vector2(-8, 0);
            static readonly Vector2 East = new Vector2(8, 0);
            // Offset the ray from the shared edges of the four central terrain chunks.
            static readonly Vector2 Probe = new Vector2(.075f, .063f);
            readonly GameObject host = new GameObject("Isolated world checks");
            readonly World world;
            readonly Field ground;
            readonly Brush brush;
            readonly Player hero;
            readonly CharacterController body;
            Plan Map => world.town.map;
            float clock;
            int bridgeSteps;

            public WorldChecks(Town town)
            {
                world = new World(host.transform, town);
                ground = world.field;
                brush = new Brush(world);
                hero = new Player(world);
                body = world.root.GetComponentInChildren<CharacterController>(true);
                hero.Footfall += onBridge => { if (onBridge) bridgeSteps++; };
                Require(body, "No player controller");
            }

            public void Dispose()
            {
                if (hero.Walking) hero.Exit();
                brush.Cancel();
                brush.Dispose();
                world.Dispose();
                Object.DestroyImmediate(host);
                Physics.SyncTransforms();
            }

            static void Require(bool ok, string message)
            {
                if (!ok) throw new InvalidOperationException("WORLD_AUDIT " + message);
            }

            static RaycastHit Floor(Vector2 p, float plane = 0)
            {
                Physics.SyncTransforms();
                // Only world colliders. The controller and preview live on layer eight.
                Require(Physics.Raycast(p.Up(plane + 18), Vector3.down, out var hit,
                    35, 1 << 0, QueryTriggerInteraction.Ignore), $"No floor near {p} at {plane}");
                return hit;
            }

            void Step(Vector2 direction, int count = 1)
            {
                for (int i = 0; i < count; i++)
                {
                    clock += Dt;
                    hero.Tick(clock, Dt, direction, false, false);
                    Physics.Simulate(Dt);
                }
            }

            void Land(Vector2 p)
            {
                hero.Enter(p, 90);
                Physics.SyncTransforms();
                Step(Vector2.zero, 20);
                Require(hero.Walking && body.enabled && body.isGrounded, $"Not grounded at {hero.Position}");
                Require(Mathf.Abs(hero.Position.y - ground.Height(hero.Flat)) < .12f,
                    $"Spawn and walking surface disagree at {hero.Position}");
            }

            void Commit(Vector2 p, bool precise = false)
            {
                int before = world.revision;
                bool changed = brush.Release(p, precise);
                Require(changed && world.revision == before + 1,
                    $"{brush.tool} failed at {p}: {brush.note}");
                world.models.Update(.5f, clock, world.town.hour, 0);
                Physics.SyncTransforms();
            }

            Lot Place(Kind kind, Vector2 a, Vector2? b = null)
            {
                int id = world.town.serial;
                brush.Select(kind);
                brush.Begin(a);
                if (b.HasValue) brush.Hover(b.Value);
                Commit(b ?? a);
                var lot = Map.Find(id);
                Require(lot != null && lot.kind == kind && world.models.Get(id),
                    $"No live {kind} model for lot {id}");
                return lot;
            }

            void Draw(Ink ink, params Vector2[] pts)
            {
                brush.Line(ink);
                brush.Begin(pts[0]);
                for (int i = 1; i < pts.Length; i++) brush.Hover(pts[i]);
                Commit(pts[pts.Length-1]);
            }

            void Construction()
            {
                Require(Map.lots.Count == 0 && Map.strokes.Count == 0, "Expected a blank map");
                var home = Place(Kind.Cottage, new Vector2(4.5f, 4.5f), new Vector2(13.25f, 11.5f));
                var office = Place(Kind.PostOffice, new Vector2(4.5f, -12), new Vector2(15.25f, -5.25f));
                Place(Kind.Court, new Vector2(-8, -8));
                Place(Kind.Windmill, new Vector2(-8, 8.5f));
                Transform house = world.models.Get(home.id);
                Require(home.HasWing && home.HasPorch && Art.Find(house, "Conservatory")
                    && Art.Find(house, "Pergola"), "Wide cottage lost its annex or terrace");
                Require(office.HasWing && Art.Find(world.models.Get(office.id), "Workshop"),
                    "Wide office lost its workshop");

                int revision = world.revision, serial = world.town.serial;
                brush.Select(Kind.Cottage);
                brush.Begin(home.at);
                Require(brush.problem == "blocked", "Overlapping preview is marked legal");
                Require(!brush.Release(home.at) && world.revision == revision
                    && world.town.serial == serial && Map.lots.Count == 4, "Illegal building changed the plan");

                var fence = Place(Kind.Fence, new Vector2(-5.5f, -2.5f));
                Vector2 from = fence.at, to = new Vector2(-8, -2.5f);
                brush.Choose(Tool.Move);
                brush.Begin(from, false, fence.id);
                brush.Rotate();
                brush.Hover(to);
                Commit(to);
                var moved = Map.Find(fence.id);
                Require(moved != null && moved.at == to && moved.yaw == 90
                    && ground.CanWalk(from) && !ground.CanWalk(to), "Fence move left a stale obstacle");
                Require(Floor(to).collider.GetComponent<LotId>()?.number == fence.id
                    && Floor(from).collider is MeshCollider, "Fence collider did not relocate");

                Place(Kind.Cherry, new Vector2(15, 3), new Vector2(15, 9));
                Require(Map.lots.Count(o => o.kind == Kind.Cherry) == 2, "Tree row failed");
                Place(Kind.Daisies, new Vector2(-4.25f, 4.25f));
                Place(Kind.Lamp, new Vector2(4, -2.5f));
                var bench = Place(Kind.Bench, new Vector2(6, -2.75f));
                world.models.Update(1, clock, 22, 1);
                Require(world.models.Get(office.id).GetComponentsInChildren<Light>().Any(l => l.enabled && l.intensity > 0),
                    "Night lighting failed");
                Land(bench.at + Vector2.up*1.3f);
                Require(hero.Nearby(Vector3.positiveInfinity) == "use_bench" && hero.target == bench,
                    "Missing bench interaction");
                Vector2 stance = hero.Flat;
                hero.Sit(world.models.Get(bench.id).position + Vector3.up*.515f, bench.yaw);
                Step(Vector2.zero, 5);
                Require(hero.Seated && !body.enabled && hero.Spawn == stance, "Seat or return point failed");
                hero.Stand();
                Step(Vector2.zero, 12);
                Require(!hero.Seated && body.isGrounded && Vector2.Distance(hero.Flat, stance) < .08f,
                    "Unable to stand at the bench");
                hero.Exit();
                Debug.Log($"WORLD_BUILD houses=4 annexes=3 lots={Map.lots.Count} trees=2 overlap=rejected moved={moved.at}");
            }

            void Crossing(string phase, bool connected)
            {
                var route = ground.Route(West, East);
                var hit = Floor(Probe);
                Require(ground.Ground(Probe) < -.5f, $"{phase}: missing river bed");
                Require(ground.OnBridge(Probe) == connected && ground.CanWalk(Probe) == connected
                    && ground.spans.Count == (connected ? 1 : 0), $"{phase}: wrong bridge occupancy");
                Require((route.Length > 1) == connected, $"{phase}: stale route ({route.Length} cells)");
                if (connected)
                {
                    Require(route.All(ground.CanWalk) && route.Any(ground.OnBridge), $"{phase}: wet route");
                    Require(hit.collider is MeshCollider && hit.point.y > .35f
                        && Mathf.Abs(hit.point.y-ground.Height(Probe)) < .12f, $"{phase}: wrong deck height {hit.point}");
                }
                else Require(Mathf.Abs(hit.point.y-ground.Ground(Probe)) < .02f, $"{phase}: stale bridge collider");
                Debug.Log($"WORLD_PROBE {phase} ray={hit.point.y:F3} route={route.Length} spans={ground.spans.Count}");
            }

            void Traverse(string phase, bool connected)
            {
                Land(West);
                int contacts = 0;
                bridgeSteps = 0;
                float maxStep = 0;
                for (int i = 0; i < 410 && hero.Flat.x < East.x; i++)
                {
                    Vector3 before = hero.Position;
                    Step(Vector2.right);
                    maxStep = Mathf.Max(maxStep, Vector3.Distance(hero.Position, before));
                    Require(hero.Position.y > .04f, $"{phase}: player went underwater");
                    if (Mathf.Abs(hero.Flat.x) < .49f && ground.OnBridge(hero.Flat) && body.isGrounded)
                        contacts++;
                }
                if (connected)
                {
                    Require(hero.Flat.x >= East.x && contacts > 5 && bridgeSteps > 0 && maxStep < .22f,
                        $"{phase}: expected a walk across the deck, ended at {hero.Position}, grounded={contacts}, max={maxStep}");
                }
                else Require(hero.Flat.x > -6 && hero.Flat.x < -.6f && contacts == 0 && bridgeSteps == 0,
                    $"{phase}: missing bank barrier or stuck at {hero.Position}");
                Debug.Log($"WORLD_WALK {phase} x={hero.Flat.x:F3} grounded={contacts} deckSteps={bridgeSteps} maxStep={maxStep:F3}");
                hero.Exit();
            }

            void Mail()
            {
                var post = new PostRoute(world);
                var eye = Art.Node("Mail view", world.root).gameObject.AddComponent<Camera>();
                eye.enabled = false;
                eye.transform.position = new Vector3(0, 22, 8);
                for (int i = 0; i < 2400 && world.town.mail.Count == 0; i++)
                    post.Tick(clock += Dt, Dt, 0, eye);
                Require(post.Unread == 1 && world.town.mail[0].crossed && world.town.mail[0].distance > 10,
                    "Courier did not use the crossing");
                post.Reply(0);
                var letter = world.town.mail[0];
                Require(letter.read && post.Unread == 0 && Art.Find(world.models.Get(letter.house), "Garland"),
                    "The visitor's reply did not reach its destination");
                Debug.Log($"WORLD_MAIL id={letter.house} distance={letter.distance:F2} crossed={letter.crossed}");
            }

            void Rooms()
            {
                int visited = 0;
                foreach (var home in Map.lots.Where(o => o.kind.House()))
                {
                    Land(home.Door);
                    var outside = hero.Position;
                    Require(hero.Nearby(Vector3.positiveInfinity) == "use_house" && hero.target.id == home.id,
                        $"Wrong entry target at {home.kind}");
                    hero.GoInside(home);
                    Transform room = hero.room.Root;
                    Physics.SyncTransforms();
                    Step(Vector2.zero, 17);
                    Require(body.isGrounded && hero.Indoors && hero.room.House == home && hero.room.Seat,
                        $"Entry failed in {home.kind}");
                    float entryZ = hero.Position.z;
                    Step(Vector2.down, 74);
                    var floor = Floor(hero.Flat, hero.room.Center.y);
                    Require(body.isGrounded && floor.collider.transform == room
                        && Mathf.Abs(hero.Position.y - floor.point.y) < .07f && entryZ - hero.Position.z > 2.4f,
                        $"Cannot walk the aisle in {home.kind} at {hero.Position}");
                    Step(Vector2.down, 96);
                    Require(hero.Position.z > -2.45f && hero.Position.z < -1.8f,
                        $"Missing hearth collision in {home.kind} at {hero.Position}");
                    hero.GoOutside();
                    Step(Vector2.zero, 12);
                    Require(!room && !hero.Indoors && Vector3.Distance(outside, hero.Position) < .1f,
                        $"Exit failed at {home.kind}");
                    hero.Exit();
                    Require(!hero.Walking && !body.enabled, "Player left a collider after exit");
                    visited++;
                    Debug.Log($"WORLD_ROOM {home.kind} entry=grounded aisle=clear hearth=solid exit=restored");
                }
                Require(visited == 4, "Incomplete room coverage");
            }

            void Terrain()
            {
                Vector2 p = new Vector2(-16, -4.25f);
                float before = Floor(p).point.y;
                Draw(Ink.Raise, p);
                float raised = Floor(p).point.y;
                Require(raised > before + .7f && Mathf.Abs(raised-ground.Ground(p)) < .02f,
                    "Raised terrain collider is stale");
                Draw(Ink.Lower, p);
                Require(Mathf.Abs(Floor(p).point.y-before) < .02f, "Lowered terrain collider is stale");
                var center = new Vector2(-7, -17);
                Require(ground.CanWalk(center), "Pond test requires dry land");
                Draw(Ink.Pond, center, center + Vector2.right*2.5f);
                Require(!ground.CanWalk(center) && Floor(center).point.y < 0, "Pond failed to change navigation");
                Require(brush.Undo(false) && ground.CanWalk(center) && Floor(center).point.y > 0,
                    "Undo pond left a stale obstacle");
                Debug.Log($"WORLD_TERRAIN before={before:F3} raised={raised:F3} lower=restored pond=restored");
            }

            public void BuildAndWalk()
            {
                Construction();
                Draw(Ink.Stream, new Vector2(-2,-37), new Vector2(1,-21), new Vector2(-.9f,-12),
                    new Vector2(.65f,-7), Vector2.zero, new Vector2(-.7f,7), new Vector2(1,17), new Vector2(-1,37));
                Crossing("river", false);
                Draw(Ink.Path, new Vector2(-11,0), Vector2.zero, new Vector2(11,0));
                Require(brush.note == "bridge", "Bridge event missing");
                Crossing("built", true);
                Traverse("built", true);
                Mail();
                Rooms();
                brush.Choose(Tool.Erase);
                brush.Begin(Vector2.zero, true);
                Commit(Vector2.zero, true);
                Require(brush.note == "unbridged" && Map.strokes.Count(s => s.ink == Ink.Path) == 2
                    && ground.OnPath(West) && ground.OnPath(East), "Shift cut failed to preserve both approaches");
                Crossing("cut", false);
                Traverse("cut", false);
                Require(brush.Undo(false), "Cannot undo bridge cut");
                Crossing("undo", true);
                Traverse("undo", true);
                Require(brush.Undo(true), "Cannot redo bridge cut");
                Crossing("redo", false);
                Draw(Ink.Path, West, new Vector2(-4,1.55f), new Vector2(2,2.1f), East);
                Require(ground.spans.Count == 1 && ground.Route(West, East).Any(ground.OnBridge),
                    "Replacement road did not restore access");
                Terrain();
            }

            public void Starter()
            {
                Require(ground.spans.Count >= 2 && Map.lots.Where(o => o.kind.House()).All(o => ground.CanWalk(o.Door)),
                    "Starter village lost a bridge or a doorstep");
                var neighbors = new Neighbors(world);
                var spawn = world.town.spawn;
                Land(spawn);
                Require(Vector2.Distance(spawn, hero.Flat) < .5f && hero.Nearby(neighbors.CatPosition) == "pet",
                    $"Default spawn is blocked or the cat is too far away at {hero.Position}");
                hero.Pet(neighbors.CatPosition);
                neighbors.Pet();
                neighbors.Tick(hero, clock, Dt, 0);
                Require(world.town.affinity == 1 && hero.Cuddle > 0 && neighbors.Purr > 0,
                    "Cat interaction produced no response");
                Debug.Log($"WORLD_STARTER spawn={hero.Position} bridges={ground.spans.Count} affinity={world.town.affinity}");
                hero.Exit();
            }
        }
    }
}
