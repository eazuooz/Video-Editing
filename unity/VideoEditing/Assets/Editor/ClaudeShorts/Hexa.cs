// Shorts 125 training part: a six-legged robot learns to walk in Unity's own physics. No gait is given; only points for metres gained towards the player.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

namespace ClaudeShorts {
  public static class Hexa {
    public const int LEGS = 6, J = 18, POP = 64, PAR = 54, HZ = 60; public const float L1 = 1.0f, L2 = 1.5f, F = 1.1f, SECS = 6f;
    public static readonly Vector3 BODY = new Vector3(1.3f, 0.55f, 2.3f);
    public static Vector3 Hip(int i) { return new Vector3((i % 2 == 0 ? 1 : -1) * 0.62f, 0, 0.95f * (1 - i / 2)); }
    public static Vector3 Out(int i) { float a = (1 - i / 2) * 28 * Mathf.Deg2Rad, s = i % 2 == 0 ? 1 : -1; return new Vector3(s * Mathf.Cos(a), 0, Mathf.Sin(a)); }
    public static Vector3 AxYaw(int i) { return Vector3.Cross(Out(i), Vector3.forward).normalized; }
    public static Vector3 AxPitch(int i) { return Vector3.Cross(Out(i), Vector3.up).normalized; }
    public static Vector3 Dir1(int i) { return Out(i) * Mathf.Cos(30 * Mathf.Deg2Rad) + Vector3.up * Mathf.Sin(30 * Mathf.Deg2Rad); }
    public static Vector3 Dir2(int i) { return Out(i) * Mathf.Cos(75 * Mathf.Deg2Rad) - Vector3.up * Mathf.Sin(75 * Mathf.Deg2Rad); }
    public static readonly float STAND = 1.5f * Mathf.Sin(75 * Mathf.Deg2Rad) - 0.5f + 0.09f;   // hip height with the feet on the ground
    // joint angles (degrees, from the standing pose) -> knee, foot and link rotations
    public static void Leg(int i, Vector3 p, Quaternion q, float yaw, float pit, float knee, out Vector3 hip, out Vector3 kn, out Vector3 ft, out Quaternion qf, out Quaternion qt) {
      hip = p + q * Hip(i); qf = q * Quaternion.AngleAxis(yaw, AxYaw(i)) * Quaternion.AngleAxis(pit, AxPitch(i)); kn = hip + qf * (L1 * Dir1(i)); qt = qf * Quaternion.AngleAxis(knee, AxPitch(i)); ft = kn + qt * (L2 * Dir2(i)); }
    // the hand-made example walk: two groups of three legs take turns
    public static float Group(int i) { return (i == 0 || i == 3 || i == 4) ? 0 : 0.5f; }
    public static void Example(int i, float t, out float yaw, out float pit, out float knee) {
      float p = Mathf.Repeat(t * F + Group(i), 1); if (p < 0.5f) { yaw = Mathf.Lerp(18, -18, p * 2); pit = 0; knee = 0; } else { float s = (p - 0.5f) * 2, e = s * s * (3 - 2 * s); yaw = Mathf.Lerp(-18, 18, e); pit = 24 * Mathf.Sin(Mathf.PI * s); knee = -8 * Mathf.Sin(Mathf.PI * s); } }
    public static float Target(float[] x, int j, float t) { float w = 2 * Mathf.PI * F * t; float v = x[j * 3] * Mathf.Sin(w) + x[j * 3 + 1] * Mathf.Cos(w) + x[j * 3 + 2]; float lim = j % 3 == 0 ? 40 : 48; return Mathf.Clamp(v, -lim, lim); }

    public class Bot { public GameObject go; public ArticulationBody root; public ArticulationBody[] j = new ArticulationBody[J]; public Vector3 start; }
    static ArticulationBody Link(string n, Transform parent, Vector3 pos, float mass, Vector3 axis) {
      var g = new GameObject(n); g.transform.SetParent(parent, false); g.transform.position = pos; var a = g.AddComponent<ArticulationBody>(); a.mass = mass; if (axis == Vector3.zero) return a;
      a.jointType = ArticulationJointType.RevoluteJoint; a.matchAnchors = true; a.anchorPosition = Vector3.zero; a.anchorRotation = Quaternion.FromToRotation(Vector3.right, axis); a.twistLock = ArticulationDofLock.LimitedMotion;
      var d = a.xDrive; d.lowerLimit = -60; d.upperLimit = 60; d.stiffness = STIFF; d.damping = DAMP; d.forceLimit = FMAX; d.target = 0; a.xDrive = d; a.jointFriction = 0.02f; a.linearDamping = 0.02f; a.angularDamping = 0.05f; return a; }
    public static float STIFF = 2600, DAMP = 110, FMAX = 520;
    static void Cap(Transform parent, Vector3 a, Vector3 b, float r, PhysicsMaterial m) { var g = new GameObject("col"); g.transform.SetParent(parent, false); g.transform.localPosition = (a + b) / 2; g.transform.localRotation = Quaternion.FromToRotation(Vector3.up, (b - a).normalized); var c = g.AddComponent<CapsuleCollider>(); c.direction = 1; c.radius = r; c.height = (b - a).magnitude + 2 * r; c.sharedMaterial = m; }
    public static Bot Make(Vector3 at, PhysicsMaterial foot, PhysicsMaterial skin, HashSet<int> cut = null) {
      var b = new Bot(); b.start = at; b.go = new GameObject("bot"); b.go.transform.position = at + Vector3.up * (STAND + 0.02f); b.root = b.go.AddComponent<ArticulationBody>(); b.root.mass = 24; var bc = b.go.AddComponent<BoxCollider>(); bc.size = BODY; bc.sharedMaterial = skin;
      for (int i = 0; i < LEGS; i++) { Vector3 h = b.go.transform.position + Hip(i), k = h + L1 * Dir1(i);
        var c = Link("yaw" + i, b.go.transform, h, 0.6f, AxYaw(i)); c.automaticCenterOfMass = false; c.centerOfMass = Vector3.zero; c.automaticInertiaTensor = false; c.inertiaTensor = Vector3.one * 0.06f;
        var f = Link("fem" + i, c.transform, h, 2.0f, AxPitch(i)); Cap(f.transform, Dir1(i) * 0.12f, Dir1(i) * L1, 0.09f, skin); var t = Link("tib" + i, f.transform, k, 1.4f, AxPitch(i)); Cap(t.transform, Vector3.zero, Dir2(i) * L2, 0.09f, foot);
        b.j[i * 3] = c; b.j[i * 3 + 1] = f; b.j[i * 3 + 2] = t; }
      // thighs start inside the body box, so those pairs must not push each other apart
      foreach (var c in b.go.GetComponentsInChildren<CapsuleCollider>()) if (c.transform.parent.name.StartsWith("fem")) Physics.IgnoreCollision(bc, c);
      b.root.solverIterations = 12; b.root.solverVelocityIterations = 4; return b; }
    public static void Record(BinaryWriter w, Bot b) { var p = b.root.transform.position - b.start; var q = b.root.transform.rotation; w.Write(p.x); w.Write(p.y); w.Write(p.z); w.Write(q.x); w.Write(q.y); w.Write(q.z); w.Write(q.w); for (int k = 0; k < J; k++) w.Write(b.j[k].jointPosition[0] * Mathf.Rad2Deg); }

    // one run of a set of robots; returns metres gained towards a player standing 40 m ahead, and how close the joints stayed to the example
    static void Play(List<float[]> xs, float secs, string file, out float[] metres, out float[] like, Action<BinaryWriter> extra = null, Action<List<Bot>> props = null) {
      var ground = new GameObject("ground"); var gc = ground.AddComponent<BoxCollider>(); gc.size = new Vector3(4000, 1, 400); gc.center = new Vector3(0, -0.5f, 0);
      var foot = new PhysicsMaterial { staticFriction = 1.0f, dynamicFriction = 0.9f, bounciness = 0, frictionCombine = PhysicsMaterialCombine.Average }; var skin = new PhysicsMaterial { staticFriction = 0.35f, dynamicFriction = 0.3f, bounciness = 0, frictionCombine = PhysicsMaterialCombine.Average }; gc.sharedMaterial = new PhysicsMaterial { staticFriction = 0.9f, dynamicFriction = 0.8f, bounciness = 0 };
      int n = xs.Count; var bots = new List<Bot>(); for (int k = 0; k < n; k++) bots.Add(Make(new Vector3((k - n / 2) * 12, 0, 0), foot, skin)); if (props != null) props(bots);
      metres = new float[n]; like = new float[n]; int steps = Mathf.RoundToInt(secs * HZ); BinaryWriter w = null; if (file != null) { w = new BinaryWriter(File.Create(file)); w.Write(n); w.Write(steps); }
      float dt = 1f / HZ / 3; for (int s = 0; s < steps; s++) { float t = s / (float)HZ, on = Mathf.Clamp01(t / 0.3f);
        for (int k = 0; k < n; k++) for (int q = 0; q < J; q++) bots[k].j[q].SetDriveTarget(ArticulationDriveAxis.X, on * Target(xs[k], q, t));
        if (w != null) { foreach (var b in bots) Record(w, b); if (extra != null) extra(w); }
        for (int q = 0; q < 3; q++) Physics.Simulate(dt);
        if (s % 3 == 0) for (int k = 0; k < n; k++) { float e = 0; for (int i = 0; i < LEGS; i++) { float a, b, c; Example(i, t, out a, out b, out c); float x = bots[k].j[i * 3].jointPosition[0] * Mathf.Rad2Deg - a, y = bots[k].j[i * 3 + 1].jointPosition[0] * Mathf.Rad2Deg - b, z = bots[k].j[i * 3 + 2].jointPosition[0] * Mathf.Rad2Deg - c; e += x * x + y * y + z * z; } like[k] += Mathf.Max(0, 1 - Mathf.Sqrt(e / J) / 45f) / (steps / 3f); } }
      if (w != null) w.Dispose(); for (int k = 0; k < n; k++) { var p = bots[k].root.transform.position - bots[k].start; metres[k] = 40 - new Vector2(p.x, 40 - p.z).magnitude; if (float.IsNaN(metres[k]) || p.magnitude > 60) metres[k] = -5; UnityEngine.Object.DestroyImmediate(bots[k].go); }
      UnityEngine.Object.DestroyImmediate(ground); foreach (var g in GameObject.FindObjectsByType<Rigidbody>()) UnityEngine.Object.DestroyImmediate(g.gameObject);
    }
    static double Gauss(System.Random r) { return Math.Sqrt(-2 * Math.Log(1 - r.NextDouble())) * Math.Cos(2 * Math.PI * r.NextDouble()); }
    static float[] Learn(string dir, string tag, float bonus, int gens, int seed, int[] keep, StringBuilder log) {
      var r = new System.Random(seed); var mu = new float[PAR]; var sg = new float[PAR]; for (int k = 0; k < PAR; k++) sg[k] = k % 3 == 2 ? 9 : 13; var inv = CultureInfo.InvariantCulture; float[] m, l;
      for (int g = 0; g <= gens; g++) {
        var xs = new List<float[]>(); for (int k = 0; k < POP; k++) { var x = new float[PAR]; for (int q = 0; q < PAR; q++) x[q] = mu[q] + (k == 0 && g > 0 ? 0 : sg[q] * (float)Gauss(r)); xs.Add(x); }
        var sw = System.Diagnostics.Stopwatch.StartNew(); Play(xs, SECS, keep.Contains(g) ? Path.Combine(dir, tag + "-gen" + g.ToString("000") + ".bin") : null, out m, out l); var mm = m; var ll = l;
        var idx = Enumerable.Range(0, POP).OrderByDescending(k => mm[k] + bonus * ll[k]).ToArray(); int E = 14; var wt = new float[E]; float ws = 0; for (int e = 0; e < E; e++) { wt[e] = Mathf.Log(E + 0.5f) - Mathf.Log(e + 1); ws += wt[e]; }
        var sorted = m.OrderBy(v => v).ToArray(); log.Append(string.Format(inv, "{0}\t{1}\t{2}\t{3:F3}\t{4:F3}\t{5:F3}\t{6:F3}\t{7:F0}\t{8}\n", tag, g, idx[0], m[idx[0]], sorted[POP / 2], m[0], l[idx[0]], sw.ElapsedMilliseconds, string.Join(",", m.Select(v => v.ToString("F2", inv)))));
        for (int q = 0; q < PAR; q++) { float a = 0, v = 0; for (int e = 0; e < E; e++) a += wt[e] / ws * xs[idx[e]][q]; for (int e = 0; e < E; e++) v += wt[e] / ws * (xs[idx[e]][q] - a) * (xs[idx[e]][q] - a); mu[q] = Mathf.Lerp(mu[q], a, 0.8f); sg[q] = Mathf.Max(0.8f + 4f * Mathf.Exp(-g / 25f), Mathf.Lerp(sg[q], Mathf.Sqrt(v), 0.5f)); }
        File.WriteAllText(Path.Combine(dir, "train.tsv"), log.ToString()); }
      return mu; }
    // likeness: 1 = every joint exactly on the example, 0 = 45 degrees off on average (root mean square over the 18 joints)
    public static void Train(string dir) {
      Directory.CreateDirectory(dir); Physics.simulationMode = SimulationMode.Script; Physics.gravity = new Vector3(0, -9.81f, 0); int gens = int.Parse(Environment.GetEnvironmentVariable("CLAUDE_GENS") ?? "4"); var log = new StringBuilder("run\tgen\tbestIndex\tbestMetres\tmedianMetres\tmeanPolicyMetres\tlikeness\tms\tall\n"); float[] m, l;
      var ex = new float[PAR]; var keep = new[] { 0, 1, 2, 5, 10, 20, 30, 40, 60, 80, 100, 120, gens };
      foreach (var spec in (Environment.GetEnvironmentVariable("CLAUDE_RUNS") ?? "metres:0:1").Split(',')) { var a = spec.Split(':'); var mu = Learn(dir, a[0], float.Parse(a[1], CultureInfo.InvariantCulture), gens, int.Parse(a[2]), keep, log);
        Play(new List<float[]> { mu }, 14, Path.Combine(dir, a[0] + "-final.bin"), out m, out l); log.Append(a[0] + "\tfinal14s\t0\t" + m[0].ToString("F3", CultureInfo.InvariantCulture) + "\t\t\t" + l[0].ToString("F3", CultureInfo.InvariantCulture) + "\n"); File.WriteAllText(Path.Combine(dir, a[0] + "-policy.txt"), string.Join("\n", mu.Select(v => v.ToString("R", CultureInfo.InvariantCulture)))); }
      File.WriteAllText(Path.Combine(dir, "train.tsv"), log.ToString());
    }
  }
}
