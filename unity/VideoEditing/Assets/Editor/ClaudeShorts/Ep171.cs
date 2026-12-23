// 171 · Same dodge, different reward: a guard window (no damage) and a shorter bonus window at its start (counter chance).
// A training machine swings one padded arm. The rule asks when the arm first touches the ring around the body, counted from the press.
// Self-authored teaching model at 60 ticks per second. The lengths and distances are ours, not values of any commercial game.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep171 : IEpisode {
    // ---------- the rule (one tick = 1/60 s) ----------
    const float W = 5f / 60, R0 = 1.9f, DASH = 0.9f, HALO = 1.1f, BODY = 0.45f, ARM = 0.18f, A0 = 0.5f, A1 = 3.4f; const int DT = 12, GUARD = 18, GOLD = 5, EARLY = -14, GOOD = -11;
    static float Radius(float n, float? press) { if (press == null || n < press) return R0; float q = Mathf.Min(1, (n - press.Value) / DT); return R0 + DASH * q * q * (3 - 2 * q); }
    static float Gap(float n, float? press) { float r = Radius(n, press), th = W * n, ux = Mathf.Cos(th), uy = Mathf.Sin(th), s = Mathf.Clamp(r * ux, A0, A1); return Mathf.Sqrt((r - s * ux) * (r - s * ux) + s * uy * s * uy) - ARM; }
    static int FirstHalo(float? press) { for (int n = -40; n < 40; n++) if (Gap(n, press) <= HALO) return n; return 99; }
    static int FirstBody(float? press) { for (int n = -40; n < 40; n++) if (Gap(n, press) <= BODY) return n; return 99; }

    Material steel, dark, trim, rubber, white, red, ringM, ringFill, spark, lampOff, lampOn, floor, floor2, ghostM; AnimationClip idle, hit, punch;
    class Hero { public GameObject root, body, ghost, lamp; public LineRenderer ring; public GameObject fill; public Vector3 off; }
    class Rig { public GameObject root, pivot, post; public Vector3 at; public float phi; public Hero hero; public GameObject spark; }
    Rig solo, left, right, ringRig; Hero[] eight = new Hero[8]; GameObject gSolo, gPair, gEight; Camera camL, camR;

    Hero MakeHero(Transform p) {
      var h = new Hero { root = Stage.Group("hero", p) }; h.body = Stage.Place("Character_1_1_1.fbx", Vector3.zero, 1.85f, 0, h.root.transform); h.ghost = Stage.Place("Character_1_1_1.fbx", Vector3.zero, 1.85f, 0, h.root.transform); Stage.Tint(h.ghost, ghostM);
      idle.SampleAnimation(h.body, 0); var b = Stage.BoundsOf(h.body); h.off = h.body.transform.position - new Vector3(b.center.x, b.min.y, b.center.z);
      h.ring = Stage.Line(ringM, 0.07f, h.root.transform); h.fill = Stage.MeshObj(Stage.Disc(), ringFill, h.root.transform, "zone"); h.lamp = Stage.Ball(Vector3.zero, 0.17f, lampOff, h.root.transform); return h;
    }
    Rig MakeRig(string name, Vector3 at, float phiDeg, Transform p, bool withHero = true) {
      var r = new Rig { root = Stage.Group(name, p), at = at, phi = phiDeg * Mathf.Deg2Rad }; r.root.transform.position = at; var t = r.root.transform;
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, -0.06f, 0), new Vector3(8.4f, 0.06f, 8.4f), floor, t); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, -0.045f, 0), new Vector3(7.7f, 0.05f, 7.7f), floor2, t);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 0.12f, 0), new Vector3(1.15f, 0.12f, 1.15f), dark, t); r.post = Stage.Group("post", t);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 0.62f, 0), new Vector3(0.42f, 0.5f, 0.42f), steel, r.post.transform); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 1.45f, 0), new Vector3(0.5f, 0.12f, 0.5f), trim, r.post.transform); Stage.Ball(new Vector3(0, 1.72f, 0), 0.2f, red, r.post.transform);
      r.pivot = Stage.Group("arm", r.post.transform); r.pivot.transform.localPosition = new Vector3(0, 1.05f, 0); Stage.Box(Vector3.zero, new Vector3(0.62f, 0.4f, 0.62f), dark, r.pivot.transform);
      for (int i = 0; i < 6; i++) { var c = Stage.Prim(PrimitiveType.Cylinder, new Vector3(0.52f + i * 0.44f, 0, 0), new Vector3(0.34f, 0.22f, 0.34f), i % 2 == 0 ? rubber : white, r.pivot.transform); c.transform.localRotation = Quaternion.Euler(0, 0, 90); }
      Stage.Ball(new Vector3(3.12f, 0, 0), 0.29f, red, r.pivot.transform); r.spark = Stage.Ball(Vector3.zero, 0.2f, spark, t); r.spark.SetActive(false); if (withHero) r.hero = MakeHero(t); return r;
    }
    public void Build() {
      Stage.sun.transform.rotation = Quaternion.Euler(52, -30, 0); Stage.sun.intensity = 1.3f;
      steel = Stage.Lit(Stage.Hex(0x7d8ca3), 0.5f, 0.3f); dark = Stage.Lit(Stage.Hex(0x2a3a55), 0.3f); trim = Stage.Lit(Stage.Hex(0x79e3ce), 0.4f); rubber = Stage.Lit(Stage.Hex(0xe5533d), 0.35f); white = Stage.Lit(Stage.Hex(0xf2f2ee), 0.3f); red = Stage.Lit(Stage.Hex(0xf0463a), 0.45f);
      floor = Stage.Lit(Stage.Hex(0x2f4670), 0.1f); floor2 = Stage.Lit(Stage.Hex(0x263a5e), 0.1f); ringM = Stage.Flat(Stage.Hex(0x6ceaff)); ringFill = Stage.Flat(Stage.Hex(0x6ceaff, 0.16f)); spark = Stage.Flat(Stage.Hex(0xfff3b0)); lampOff = Stage.Lit(Stage.Hex(0x4a5a76)); lampOn = Stage.Glow(Stage.Hex(0xffc93d), 1.1f); ghostM = Stage.Glow(Stage.Hex(0x4fa8ff), 0.5f);
      idle = Stage.Clip(Stage.Find("FightM_Idle.fbx")); hit = Stage.Clip(Stage.Find("FightM_Hit_A.fbx")); punch = Stage.Clip(Stage.Find("FightM_Punch_A.fbx"));
      gSolo = Stage.Group("solo"); solo = MakeRig("solo", Vector3.zero, -38, gSolo.transform);
      gPair = Stage.Group("pair"); left = MakeRig("early", new Vector3(-20, 0, 0), -38, gPair.transform); right = MakeRig("good", new Vector3(20, 0, 0), -38, gPair.transform);
      camL = Stage.AddCamera(new Rect(0, 0, 0.4975f, 1), Stage.cam.backgroundColor); camR = Stage.AddCamera(new Rect(0.5025f, 0, 0.4975f, 1), Stage.cam.backgroundColor); foreach (var c in new[] { camL, camR }) { var o = (c == camL ? left : right).at; c.fieldOfView = 36; c.transform.position = o + new Vector3(-0.7f, 5.4f, -9.0f); c.transform.LookAt(o + new Vector3(1.5f, -0.15f, -0.7f)); }
      gEight = Stage.Group("eight"); ringRig = MakeRig("eight", Vector3.zero, -90, gEight.transform, false); for (int i = 0; i < 8; i++) eight[i] = MakeHero(gEight.transform);
    }
    static Vector3 Dir(float a) { return new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); }
    // look: 0 normal, 1 guard (blue), 2 bonus (gold)
    void Pose(Hero h, Vector3 centre, float phi, float r, int look, AnimationClip clip, float time, float hop, bool ring, float ringScale = 1, bool lamp = false, bool lampLit = false, float side = 0) {
      var d = Dir(phi); var tang = new Vector3(-d.z, 0, d.x); var at = centre + d * r + tang * side; var g = look == 0 ? h.body : h.ghost; h.body.SetActive(look == 0); h.ghost.SetActive(look != 0);
      clip.SampleAnimation(g, Mathf.Clamp(time, 0, clip.length - 0.01f)); var rot = Quaternion.LookRotation(-d, Vector3.up); g.transform.rotation = rot; g.transform.position = at + rot * h.off + Vector3.up * hop;
      if (look != 0) { var c = Stage.Hex(look == 2 ? 0xffc22e : 0x4fa8ff); ghostM.SetColor("_BaseColor", c); ghostM.SetColor("_EmissionColor", c * (look == 2 ? 0.75f : 0.5f)); }
      h.ring.gameObject.SetActive(ring); h.fill.SetActive(ring); if (ring) { var pts = new List<Vector3>(); for (int i = 0; i <= 60; i++) { float a = i * Mathf.PI / 30; pts.Add(at + new Vector3(Mathf.Cos(a) * HALO * ringScale, 0.05f, Mathf.Sin(a) * HALO * ringScale)); } Stage.SetLine(h.ring, pts); h.fill.transform.position = at + Vector3.up * 0.03f; h.fill.transform.localScale = new Vector3(HALO * ringScale, 1, HALO * ringScale); }
      h.lamp.SetActive(lamp); h.lamp.transform.position = at + Vector3.up * 2.25f; h.lamp.GetComponent<MeshRenderer>().sharedMaterial = lampLit ? lampOn : lampOff;
    }
    void Arm(Rig r, float n, float shake = 0) { r.pivot.transform.localRotation = Quaternion.Euler(0, -(r.phi + W * n) * Mathf.Rad2Deg, 0); var d = Dir(r.phi); r.post.transform.localRotation = Quaternion.AngleAxis(shake, Vector3.Cross(Vector3.up, -d)); }
    int gold = GOLD;
    int Look(float n, float? press) { if (press == null) return 0; float age = n - press.Value; return age < 0 || age >= GUARD ? 0 : age < gold ? 2 : 1; }
    // one attempt at tick n; after `strike` (seconds since the counter was pressed, < 0 = none) the hero steps in and hits the post
    void Attempt(Rig r, float n, float? press, float t, bool ring, float strike = -1, float ringScale = 1, bool lamp = false) {
      int fh = FirstHalo(press); float rad = Radius(n, press), hop = 0; if (press != null) { float q = Mathf.Clamp01((n - press.Value) / DT); hop = 0.22f * 4 * q * (1 - q); }
      bool won = press != null && fh - press.Value >= 0 && fh - press.Value < gold && n >= fh; float shake = 0; var clip = idle; float time = Mathf.Repeat(t, idle.length - 0.02f);
      if (strike >= 0) { float q = Stage.Ease(strike / 0.16f), back = Stage.Ease((strike - 0.75f) / 0.35f); rad = Mathf.Lerp(rad, 1.02f, q); rad = Mathf.Lerp(rad, R0, back); clip = punch; time = strike * 1.1f; if (strike > punch.length / 1.1f) { clip = idle; time = Mathf.Repeat(t, idle.length - 0.02f); } float s = strike - 0.26f; if (s > 0) shake = 16 * Mathf.Exp(-s * 5) * Mathf.Cos(s * 22); }
      Arm(r, n, shake); Pose(r.hero, r.at, r.phi, rad, strike >= 0 ? 0 : Look(n, press), clip, time, hop, ring, ringScale, lamp, won);
      bool touch = ring && n >= fh && n < fh + 1.2f; r.spark.SetActive(touch || (strike > 0.24f && strike < 0.42f)); float th = r.phi + W * n, along = Mathf.Clamp(rad * Mathf.Cos(W * n), A0, A1); var p = r.at + Dir(th) * along + Vector3.up * 1.05f;
      r.spark.transform.position = strike > 0 ? r.at + Dir(r.phi) * 0.4f + Vector3.up * 1.15f : p; r.spark.transform.localScale = Vector3.one * (strike > 0 ? 0.7f : 0.42f);
    }
    void Strip(int id, float n, float? press, float goldCells = GOLD) {
      int fh = FirstHalo(press); Stage.Val("s" + id, 1); Stage.Val("gold" + id, goldCells); Stage.Val("age" + id, press == null ? -1 : n - press.Value); Stage.Val("halo" + id, press != null && n >= fh ? fh - press.Value : -1);
    }
    void HeroMarks(Rig r, string k, float n, float? press, Camera cm = null) { var c = r.at + Dir(r.phi) * Radius(n, press); Stage.Mark("head" + k, c + Vector3.up * 2.35f, cm); Stage.Mark("feet" + k, c, cm); Stage.Mark("touch" + k, r.spark.transform.position, cm); var a = Dir(r.phi + W * n) * 3.1f; Stage.Mark("tip" + k, r.at + a + Vector3.up * 1.5f, cm); }
    void SoloCam(float push = 0) { Stage.Look(new Vector3(-1.0f, 5.4f - push * 0.4f, -9.4f + push * 0.9f), new Vector3(0.95f, -0.12f, -0.6f), 32); }
    static float L(float u, float a, float b, float from, float to) { return Mathf.Lerp(from, to, Stage.Seg(u, a, b)); }
    void Only(GameObject g) { foreach (var x in new[] { gSolo, gPair, gEight }) x.SetActive(x == g); }

    public void Frame(Shot s, int f, float u, float t) {
      camL.enabled = camR.enabled = false; gold = GOLD; float sec = s.frames / 60f, k2 = s.P("k2", 0.33f), k3 = s.P("k3", 0.66f), k4 = s.P("k4", 0.8f);
      switch (s.name) {
        case "D1": { Only(gSolo); SoloCam(); float n = Mathf.Clamp(-38 + (u - k2 - 0.02f) * s.frames, -38, 30); int fb = FirstBody(null); float after = (n - fb) / 60f + Mathf.Max(0, (u - k2 - 0.02f) * s.frames - 68) / 60f;
            if (after < 0) Attempt(solo, n, null, t, false); else { Arm(solo, n); solo.spark.SetActive(after < 0.12f); solo.spark.transform.position = Dir(solo.phi) * R0 + Vector3.up * 1.05f; solo.spark.transform.localScale = Vector3.one * 0.8f; float q = Stage.Ease(after / 0.3f); Pose(solo.hero, solo.at, solo.phi, R0 + 0.15f * q, 0, after < hit.length ? hit : idle, after < hit.length ? after : Mathf.Repeat(after, idle.length - 0.02f), 0.18f * 4 * Mathf.Clamp01(q) * (1 - Mathf.Clamp01(q)), false, 1, false, false, 1.0f * q); }
            Stage.Val("hit", after >= 0 ? 1 : 0); var hc = Dir(solo.phi) * R0; Stage.Mark("headA", hc + new Vector3(0.5f, 2.5f, 0)); HeroMarks(solo, "B", n, null); } break;
        case "D2": { Only(gSolo); SoloCam(0.5f); gold = 0; float n = u < k2 ? L(u, 0.02f, k2, -30, -6) : u < k3 ? L(u, k2, k3, -6, 8) : Mathf.Clamp(-36 + (u - k3) * s.frames * 0.8f, -36, 20);
            Attempt(solo, n, GOOD, t, false); Strip(0, n, GOOD, 0); Stage.Val("halo0", -1); HeroMarks(solo, "A", n, GOOD); } break;
        case "D3": { Only(gSolo); SoloCam(1); float n = u < k2 ? GOOD + Mathf.Repeat(u / k2 * 2 * 26, 26) - 4 : L(u, k2 + 0.03f, 0.9f, -30, FirstHalo(GOOD)); float paint = Mathf.Floor(L(u, k2 * 0.25f, k2 * 0.7f, 0, GOLD + 0.99f)); gold = (int)paint;
            if (u < k2) { Attempt(solo, Mathf.Min(n, -19), null, t, false); Pose(solo.hero, solo.at, solo.phi, Radius(n, GOOD), Look(n, GOOD), idle, Mathf.Repeat(t, idle.length - 0.02f), 0, false); } else Attempt(solo, n, GOOD, t, false);
            Strip(0, n, GOOD, paint); Stage.Val("halo0", -1); HeroMarks(solo, "A", n, GOOD); } break;
        case "D4": { Only(gSolo); SoloCam(1); int fh = FirstHalo(null); float n = u < k2 ? L(u, 0.1f, k2 * 0.9f, -32, -22) : u < k3 ? -22 : L(u, k3 + 0.02f, k3 + (1 - k3) * 0.62f, -22, fh); float g = Stage.Ease(Stage.Seg(u, k2 + 0.02f, k2 + 0.14f));
            Attempt(solo, n, null, t, u > k2 + 0.02f, -1, g); HeroMarks(solo, "A", n, null); Stage.Val("touch", n >= fh ? 1 : 0); } break;
        case "D5": { Only(gSolo); SoloCam(0.7f); float n = u < k2 ? L(u, 0.04f, k2, -34, -10.6f) : u < k3 ? L(u, k2, k2 + (k3 - k2) * 0.45f, -10.6f, -8) : L(u, k3, k3 + (1 - k3) * 0.34f, -8, 6); float a = k3 + (1 - k3) * 0.4f, st = u > a ? (u - a) * sec : -1;
            Attempt(solo, n, GOOD, t, true, st, 1, u > k2); Strip(0, n, GOOD); HeroMarks(solo, "A", n, GOOD); Stage.Val("win", u > k2 && n >= -8 && st < 0 ? 1 : 0); Stage.Val("strike", st > 0.2f ? 1 : 0); } break;
        case "D6": { Only(gSolo); SoloCam(0.7f); float n = u < k2 ? L(u, 0.04f, k2, -34, -12) : u < k3 ? L(u, k2, k3 - 0.05f, -12, 6) : L(u, k3 + 0.01f, k3 + (1 - k3) * 0.3f, 6, FirstHalo(EARLY));
            Attempt(solo, n, EARLY, t, true, -1, 1, true); Strip(0, n, EARLY); HeroMarks(solo, "A", n, EARLY); Stage.Val("back", u > k3 && n > FirstHalo(EARLY) + 0.01f ? 1 : 0); Stage.Val("late", u > k3 + (1 - k3) * 0.3f ? 1 : 0); } break;
        case "D7": { Only(gPair); camL.enabled = camR.enabled = true; Stage.Look(new Vector3(0, 60, -60), new Vector3(0, 90, -90), 30); float n = u < k2 ? L(u, 0.02f, k2 * 0.8f, -28, -5) : L(u, k2 + 0.02f, k2 + (1 - k2) * 0.3f, -5, 8); float a = k2 + (1 - k2) * 0.36f, st = u > a ? (u - a) * sec : -1;
            Attempt(left, n, EARLY, t, true, -1, 1, true); Attempt(right, n, GOOD, t + 0.3f, true, st, 1, true); Strip(0, n, EARLY); Strip(1, n, GOOD); HeroMarks(left, "A", n, EARLY, camL); HeroMarks(right, "B", n, GOOD, camR); Stage.Val("strike", st > 0.2f ? 1 : 0); } break;
        case "D8": { Only(gEight); Stage.Look(new Vector3(0, 10.2f, -9.8f), new Vector3(0, -0.75f, -0.75f), 35); float n = L(u, 0.02f, k2 * 0.96f, -16, 82); Arm(ringRig, n);
            float gl = u < k2 ? 2 : u < k3 ? 2 : u < k4 ? L(u, k3 + 0.02f, k3 + (k4 - k3) * 0.62f, 2, 10) : 10 - 5 * Stage.Ease(Stage.Seg(u, k4 + 0.03f, k4 + (1 - k4) * 0.3f)); int gi = Mathf.FloorToInt(gl + 0.001f); int won = 0;
            for (int i = 0; i < 8; i++) { float phi = ringRig.phi + i * Mathf.PI / 4; float local = n - i * (Mathf.PI / 4) / W; if (i == 7 && local < -80) local += 0; int press = -8 - i, age = FirstHalo(press) - press; gold = gi; bool ok = u > k2 && age < gi; if (ok) won++;
                float rad = Radius(local, press); if (u >= k2) rad = R0 + DASH; float q = Mathf.Clamp01((local - press) / DT); bool after = u > k2 + 0.03f; int look = u < k2 ? Look(local, press) : 0; if (look == 2) look = 1; float pt = Mathf.Repeat(t + i * 0.13f, punch.length + 0.25f);
                Pose(eight[i], Vector3.zero, phi, rad, look, ok && after && pt < punch.length ? punch : idle, ok && after ? pt : Mathf.Repeat(t + i * 0.31f, idle.length - 0.02f), 0.2f * 4 * q * (1 - q), false, 1, u > k2, ok); Stage.Val("p" + i, age); }
            Stage.Val("won", won); Stage.Val("goldN", gi); Stage.Val("pins", u > k2 ? 1 : 0); } break;
      }
    }
  }
}
