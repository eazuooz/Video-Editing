// 189 - Health that waits to be taken back: after a hit the lost part is kept aside for a moment. Striking the enemy in that time returns it; hiding and waiting lets it drain away.
// Self-authored teaching model: health 100, a hit of 40, 15 back per strike and the speed of the drain are our own numbers, not values of any commercial game. No commercial game code, art or sound.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep189 : IEpisode {
    const string LIB = "Assets/ThirdParty/YamyamAssetLibrary/", DP = LIB + "032-cute-dungeon-megapack/Dungeon Megapack/3d Models/Other/"; const float FH = 2.7f;
    class Doll { public GameObject root, body, ghost; public Transform[] gb; public Vector3 off; public Transform[] bones; public Quaternion[] rest; public Dictionary<string, Transform> b = new Dictionary<string, Transform>(); public float h; public Quaternion frame = Quaternion.identity; }
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    T Rig<T>(T d, GameObject body, float h, AnimationClip c) where T : Doll {
      d.root = body.transform.parent.gameObject; d.body = body; d.h = h; d.bones = body.GetComponentsInChildren<Transform>().Where(x => x != body.transform).ToArray(); if (c != null) { d.ghost = UnityEngine.Object.Instantiate(body, d.root.transform); foreach (var q in d.ghost.GetComponentsInChildren<Renderer>()) q.enabled = false; d.gb = d.ghost.GetComponentsInChildren<Transform>().Where(x => x != d.ghost.transform).ToArray(); Sample(d, c, 0); } var bb = Stage.BoundsOf(body); d.off = body.transform.position - new Vector3(bb.center.x, bb.min.y, bb.center.z); d.rest = d.bones.Select(x => x.localRotation).ToArray(); foreach (var x in d.bones) d.b[x.name] = x; foreach (var m in body.GetComponentsInChildren<SkinnedMeshRenderer>()) m.forceMatrixRecalculationPerRender = true; return d;
    }
    static void Sample(Doll d, AnimationClip c, float time) { c.SampleAnimation(d.ghost, time); for (int i = 0; i < d.bones.Length; i++) { d.bones[i].localPosition = d.gb[i].localPosition; d.bones[i].localRotation = d.gb[i].localRotation; d.bones[i].localScale = d.gb[i].localScale; } }
    void Pose(Doll d, Vector3 at, Vector3 face, AnimationClip c, float time, float hop = 0) {
      face.y = 0; for (int i = 0; i < d.bones.Length; i++) d.bones[i].localRotation = d.rest[i]; if (c != null) Sample(d, c, Mathf.Repeat(time, c.length - 0.01f)); var rot = Quaternion.LookRotation(face.sqrMagnitude < 1e-4f ? Vector3.back : face.normalized); d.frame = rot; if (c != null) rot *= Quaternion.Euler(0, -90, 0); d.body.transform.rotation = rot; d.body.transform.position = at + rot * d.off + Vector3.up * hop;
    }
    static void Turn(Doll d, string bone, Vector3 axis, float deg) { Transform b; if (d.b.TryGetValue(bone, out b)) b.rotation = Quaternion.AngleAxis(deg, d.frame * axis) * b.rotation; }
    static float Slash(float p) { return p < 0.42f ? Mathf.Lerp(0, 0.35f, p / 0.42f) : p < 0.52f ? Mathf.Lerp(0.35f, 0.6f, (p - 0.42f) / 0.10f) : p < 0.84f ? Mathf.Lerp(0.6f, 0.75f, (p - 0.52f) / 0.32f) : Mathf.Lerp(0.75f, 1, (p - 0.84f) / 0.16f); }
    class Arena { public Transform root; public Doll hero, foe; public GameObject sword, club, spark; public Vector3 o; }
    readonly Arena[] ar = new Arena[2]; AnimationClip idleF; Camera camT, camB;
    static readonly Vector3 H0 = V(-0.55f, 0, 0), HK = V(-1.05f, 0, 0), HS = V(-0.05f, 0, 0), HIDE = V(-3.3f, 0, 0.35f), E0 = V(1.45f, 0, 0.2f);
    Arena Make(int id, Vector3 o) {
      var a = new Arena { o = o, root = Stage.Group("yard" + id).transform }; a.root.position = o; var P = a.root;
      var fl = Stage.MeshObj(Stage.Disc(64), L(0x55506a, 0.1f), P, "floor").transform; fl.localScale = V(34, 1, 34); fl.localPosition = V(0, -0.02f, 0);
      for (int i = -8; i <= 8; i++) { Stage.Box(V(i * 1.3f, 0, 0), V(0.05f, 0.02f, 14), L(0x443f57, 0.05f), P); Stage.Box(V(0, 0, i * 1.3f - 0.3f), V(26, 0.02f, 0.05f), L(0x443f57, 0.05f), P); }
      Stage.Box(V(0, 2.7f, 4.4f), V(26, 5.4f, 0.5f), L(0x3d3a52, 0.1f), P); Stage.Box(V(0, 5.5f, 4.3f), V(26, 0.3f, 0.8f), L(0x2c2a3d, 0.1f), P);
      for (int k = -3; k <= 3; k++) { float x = k * 3.3f + 0.9f; Stage.Box(V(x, 2.5f, 4.12f), V(0.9f, 1.7f, 0.08f), Stage.Glow(Stage.Hex(0xffc46b), 0.7f), P); Stage.Box(V(x, 2.5f, 4.08f), V(0.07f, 1.7f, 0.06f), L(0x2c2a3d), P); Stage.Box(V(x, 2.5f, 4.08f), V(0.9f, 0.07f, 0.06f), L(0x2c2a3d), P); Stage.Box(V(x, 1.55f, 4.02f), V(1.2f, 0.14f, 0.3f), L(0x2c2a3d), P); }
      foreach (float x in new[] { -5.2f, 3.4f }) { Stage.Box(V(x, 1.5f, 2.6f), V(0.14f, 3.0f, 0.14f), L(0x23212f, 0.4f), P); Stage.Box(V(x, 3.0f, 2.6f), V(0.5f, 0.08f, 0.5f), L(0x23212f, 0.4f), P); Stage.Ball(V(x, 3.25f, 2.6f), 0.2f, Stage.Glow(Stage.Hex(0xffe7a8), 1.2f), P); }
      // cover: a broken piece of wall the hero can hide behind
      Material st = L(0x8c8799, 0.1f), st2 = L(0x777288, 0.1f); Stage.Box(V(-2.3f, 0.38f, 0.35f), V(0.9f, 0.76f, 2.0f), st, P); Stage.Box(V(-2.3f, 1.08f, 0.25f), V(0.84f, 0.64f, 1.6f), st2, P); Stage.Box(V(-2.3f, 1.6f, 0.55f), V(0.76f, 0.42f, 0.9f), st, P); Stage.Box(V(-1.72f, 0.16f, -0.5f), V(0.4f, 0.32f, 0.5f), st2, P).transform.localRotation = Quaternion.Euler(0, 24, 0); Stage.Box(V(-2.0f, 0.12f, -0.95f), V(0.3f, 0.24f, 0.3f), st, P).transform.localRotation = Quaternion.Euler(0, 50, 8);
      var hr = Stage.Group("hero" + id); var hbody = Stage.Place("Character_10_1_1.fbx", Vector3.zero, 1.62f, 0, hr.transform); a.hero = Rig(new Doll(), hbody, 1.62f, idleF); hr.transform.SetParent(P, true);
      a.sword = Stage.Group("sword" + id); var sw = Stage.Spawn(DP + "Sword_1.fbx", Vector3.zero); var sb = Stage.BoundsOf(sw); sw.transform.localScale *= 1.25f / sb.size.y; sw.transform.rotation = Quaternion.Euler(180, 0, 0); sb = Stage.BoundsOf(sw); sw.transform.position += -new Vector3(sb.center.x, sb.min.y + 0.16f, sb.center.z); sw.transform.SetParent(a.sword.transform, true); Stage.Tint(sw, Stage.Lit(Stage.Hex(0xe6eef6), 0.8f, 0.4f)); a.sword.transform.SetParent(P, true);
      var bg = Stage.Group("foe" + id); var bbody = Stage.Spawn(LIB + "062-cute-graveyard-halloween-pack-unity-godot-gltf-fbx/Graveyard/3d Models/Skeleton.fbx", Vector3.zero, 0, 1, bg.transform); var bo = Stage.BoundsOf(bbody); bbody.transform.localScale *= FH / bo.size.y; a.foe = Rig(new Doll(), bbody, FH, null); bg.transform.SetParent(P, true);
      a.club = Stage.Group("club" + id); var cl = Stage.Spawn(Stage.Find("SpikedClub_2_A.fbx"), Vector3.zero); var cb = Stage.BoundsOf(cl); float m = Mathf.Max(cb.size.x, cb.size.y, cb.size.z); if (cb.size.x >= m) cl.transform.rotation = Quaternion.Euler(0, 0, 90) * cl.transform.rotation; else if (cb.size.z >= m) cl.transform.rotation = Quaternion.Euler(-90, 0, 0) * cl.transform.rotation; cl.transform.localScale *= 2.0f / m; cb = Stage.BoundsOf(cl); cl.transform.position -= new Vector3(cb.center.x, cb.min.y + 0.33f, cb.center.z); cl.transform.SetParent(a.club.transform, true); a.club.transform.SetParent(P, true);
      a.spark = Stage.Ball(Vector3.zero, 0.5f, Stage.Glow(Stage.Hex(0xfff3b0), 1.3f), P); a.spark.SetActive(false); return a;
    }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x2b2740); Stage.sun.transform.rotation = Quaternion.Euler(40, 28, 0); Stage.sun.intensity = 1.15f; Stage.sun.color = Stage.Hex(0xffe0c2); QualitySettings.shadowDistance = 40; idleF = Stage.Clip(Stage.Find("FightM_Idle.fbx"));
      ar[0] = Make(0, Vector3.zero); ar[1] = Make(1, V(80, 0, 0));
      camT = Stage.AddCamera(new Rect(0, 0.503f, 1, 0.497f), Stage.cam.backgroundColor); camB = Stage.AddCamera(new Rect(0, 0, 1, 0.497f), Stage.cam.backgroundColor);
      foreach (var c in new[] { camT, camB }) { var o = (c == camT ? ar[1] : ar[0]).o; c.fieldOfView = 23; c.transform.position = o + V(-0.95f, 2.3f, -10.4f); c.transform.LookAt(o + V(-0.95f, 1.5f, 0)); c.enabled = false; }
    }
    // hero: atk -1 = no attack, else progress 0..1; flinch and crouch 0..1; run = running time or -1
    void HeroPose(Arena a, Vector3 at, Vector3 face, float t, float atk, float flinch, float crouch, float run) {
      var d = a.hero; Pose(d, a.o + at, face, idleF, t + 3, run >= 0 ? 0.05f * Mathf.Abs(Mathf.Sin(run * 9)) : 0); Vector3 f = d.frame * Vector3.forward, r = d.frame * Vector3.right; float up = 0;
      if (atk >= 0) { float sl = Slash(atk); up = sl < 0.35f ? -100 * Stage.Ease(sl / 0.35f) : Mathf.Lerp(-100, 95, Stage.Ease((sl - 0.35f) / 0.25f)); if (sl > 0.75f) up = Mathf.Lerp(95, 0, Stage.Ease((sl - 0.75f) / 0.25f)); Turn(d, "Arm.R", Vector3.right, up * 0.9f - 20); Turn(d, "Torso", Vector3.right, up * 0.12f); }
      if (flinch > 0.01f) { Turn(d, "Torso", Vector3.right, -24 * flinch); Turn(d, "Head", Vector3.right, -16 * flinch); }
      if (run >= 0) { float sw = Mathf.Sin(run * 9); Turn(d, "UpperLeg.L", Vector3.right, 38 * sw); Turn(d, "UpperLeg.R", Vector3.right, -38 * sw); Turn(d, "Arm.L", Vector3.right, -30 * sw); Turn(d, "Torso", Vector3.right, 10); }
      if (crouch > 0.01f) { foreach (var sd in new[] { "L", "R" }) { Turn(d, "UpperLeg." + sd, Vector3.right, -78 * crouch); Turn(d, "Leg." + sd, Vector3.right, 110 * crouch); } Turn(d, "Torso", Vector3.right, 22 * crouch); Turn(d, "Head", Vector3.right, -10 * crouch); d.body.transform.position -= Vector3.up * 0.36f * crouch; }
      var dir = atk < 0 ? Quaternion.AngleAxis(18, r) * Quaternion.AngleAxis(-32, f) * Vector3.up : Quaternion.AngleAxis(up + 24, r) * Vector3.up;
      a.sword.transform.position = d.b["Hand.R"].position; a.sword.transform.rotation = Quaternion.LookRotation(Vector3.Cross(Vector3.Cross(dir, f).normalized, dir), dir);
    }
    // foe: raise 0..1 lifts the arms, th = angle of the club above the ground towards the hero, lean = degrees it staggers back
    void FoePose(Arena a, Vector3 at, float raise, float th, float lean, float t) {
      var d = a.foe; var bf = V(-1, 0, -0.2f).normalized; Pose(d, a.o + at, bf, null, 0, 0);
      foreach (var side in new[] { "L", "R" }) { Transform x; if (!d.b.TryGetValue("upper_arm." + side, out x)) continue; float sx = Mathf.Sign(d.body.transform.InverseTransformPoint(x.position).x); Turn(d, "upper_arm." + side, Vector3.forward, -sx * 80); Turn(d, "upper_arm." + side, Vector3.right, Mathf.Lerp(-52, -158, raise)); Turn(d, "thigh." + side, Vector3.right, side == "L" ? -26 : 20); }
      Turn(d, "Head", Vector3.forward, 5 * Mathf.Sin(t * 2.3f)); Turn(d, "Head", Vector3.right, -12 * raise); if (lean != 0) d.body.transform.RotateAround(a.o + at, d.frame * Vector3.right, -lean);
      var h = (d.b["hand.L"].position + d.b["hand.R"].position) / 2; var dir = bf * Mathf.Cos(th * Mathf.Deg2Rad) + Vector3.up * Mathf.Sin(th * Mathf.Deg2Rad); a.club.transform.position = h; a.club.transform.rotation = Quaternion.FromToRotation(Vector3.up, dir);
    }
    // the foe's swing; d = seconds counted from the moment the club lands
    static void Swing(float d, out float raise, out float th) {
      if (d < -0.75f) { raise = 0.15f; th = 70; } else if (d < -0.22f) { float q = Stage.Ease((d + 0.75f) / 0.53f); raise = Mathf.Lerp(0.15f, 1, q); th = Mathf.Lerp(70, 128, q); }
      else if (d < 0) { float q = (d + 0.22f) / 0.22f; q *= q; raise = Mathf.Lerp(1, 0.1f, q); th = Mathf.Lerp(128, -25, q); } else if (d < 0.45f) { raise = 0.1f; th = -25; } else { float q = Stage.Ease((d - 0.45f) / 0.65f); raise = Mathf.Lerp(0.1f, 0.15f, q); th = Mathf.Lerp(-25, 70, q); }
    }
    // one yard. uh = when the club lands (below 0: it already has). mode 0 = stand, 1 = strike back at s1 and s2, 2 = run behind the wall between r0 and r1
    void Play(Arena a, float u, float len, float t, float uh, int mode, float s1, float s2, float r0, float r1) {
      float d = uh < 0 ? 9 : (u - uh) * len, raise, th; Swing(uh < 0 ? -9 : d, out raise, out th); float k = d >= 0 ? 1 - Mathf.Exp(-d * 8) : 0, flinch = d >= 0 && uh >= 0 ? Mathf.Exp(-d * 4) : 0;
      Vector3 pos = Vector3.Lerp(H0, HK, k), face = Vector3.right; float atk = -1, crouch = 0, run = -1, stag = 0; a.spark.SetActive(false);
      if (mode == 1) { float d1 = (u - s1) * len, d2 = (u - s2) * len; pos = Vector3.Lerp(pos, HS, Stage.Ease(Stage.Seg(d1, -0.55f, -0.12f))); foreach (float ds in new[] { d1, d2 }) { float p = 0.47f + ds / 0.8f; if (p >= 0 && p <= 1) atk = p; if (ds >= 0) stag = Mathf.Max(stag, Mathf.Exp(-ds * 4)); if (ds >= 0 && ds < 0.12f) { a.spark.SetActive(true); a.spark.transform.position = a.o + E0 + V(-0.5f, 1.45f, -0.4f); a.spark.transform.localScale = Vector3.one * (0.3f + 3 * ds); } } }
      if (mode == 2) { float q = Stage.Ease(Stage.Seg(u, r0, r1)); if (q > 0) pos = Vector3.Lerp(HK, HIDE, q) + V(0, 0, -1.3f * Mathf.Sin(Mathf.PI * q)); if (q > 0 && q < 1) { run = u * len; face = V(HIDE.x - HK.x, 0, HIDE.z - HK.z - 1.3f * Mathf.PI * Mathf.Cos(Mathf.PI * q)); flinch = 0; } crouch = Stage.Ease(Stage.Seg(u, r1, r1 + 0.07f)); }
      HeroPose(a, pos, face, t, atk, flinch, crouch, run); FoePose(a, E0 + V(0.16f * stag, 0, 0), raise, th, 13 * stag, t);
    }
    public void Frame(Shot s, int f, float u, float t) {
      string snd = "", n = s.name; float du = 1f / Mathf.Max(1, s.frames), len = s.frames / 60f; Func<float, bool> At = x => u >= x && u - du < x; bool split = n == "D5";
      ar[1].root.gameObject.SetActive(split); camT.enabled = camB.enabled = split; float hp0 = 100, pe0 = 0, hp1 = 100, pe1 = 0, gain = -1, regen = 0, hid = 0;
      if (!split) Stage.Look(V(-0.95f, 2.5f, -8.9f), V(-0.95f, 1.25f, 0), 37); else Stage.Look(V(0, 300, -60), V(0, 330, -90), 30);
      if (n == "D1") { const float UH = 0.18f; Play(ar[0], u, len, t, UH, 2, 0, 0, 0.27f, 0.50f); float g = Stage.Seg(u, 0.58f, 0.93f); hp0 = u >= UH ? Mathf.Lerp(60, 100, g) : 100; regen = g > 0 && g < 1 ? 1 : 0; hid = u >= 0.5f ? 1 : 0; if (At(UH)) snd = "hit"; if (At(0.58f)) snd = "soft"; }
      else if (n == "D2") { const float UH = 0.30f; Play(ar[0], u, len, t, UH, 0, 0, 0, 0, 0); if (u >= UH) { hp0 = 60; pe0 = Mathf.Lerp(40, 34, Stage.Seg(u, 0.62f, 1)); } if (At(UH)) snd = "hit"; }
      else if (n == "D3") { const float S1 = 0.30f, S2 = 0.64f; Play(ar[0], u, len, t, -1, 1, S1, S2, 0, 0); hp0 = u < S1 ? 60 : u < S2 ? 75 : 90; pe0 = u < S1 ? Mathf.Lerp(34, 32, u / S1) : u < S2 ? Mathf.Lerp(17, 15, (u - S1) / (S2 - S1)) : 0; gain = u >= S2 ? (u - S2) * len : u >= S1 ? (u - S1) * len : -1; if (At(S1) || At(S2)) snd = "knock"; }
      else if (n == "D4") { const float UH = 0.14f; Play(ar[0], u, len, t, UH, 2, 0, 0, 0.22f, 0.46f); if (u >= UH) { hp0 = 60; pe0 = Mathf.Lerp(40, 0, Stage.Seg(u, 0.30f, 0.86f)); } hid = u >= 0.46f ? 1 : 0; if (At(UH)) snd = "hit"; if (At(0.86f)) snd = "psst"; }
      else if (n == "D5") { const float UH = 0.10f, S1 = 0.34f, S2 = 0.56f; Play(ar[1], u, len, t, UH, 2, 0, 0, 0.16f, 0.34f); Play(ar[0], u, len, t, UH, 1, S1, S2, 0, 0);
        if (u >= UH) { hp1 = 60; pe1 = Mathf.Lerp(40, 0, Stage.Seg(u, 0.24f, 0.74f)); hp0 = u < S1 ? 60 : u < S2 ? 75 : 90; pe0 = u < S1 ? Mathf.Lerp(40, 35, Stage.Seg(u, UH, S1)) : u < S2 ? Mathf.Lerp(20, 15, Stage.Seg(u, S1, S2)) : 0; }
        gain = u >= S2 ? (u - S2) * len : u >= S1 ? (u - S1) * len : -1; if (At(UH)) snd = "hit"; if (At(S1) || At(S2)) snd = "knock"; if (At(0.74f)) snd = "psst"; }
      else Play(ar[0], u, len, t, -1, 0, 0, 0, 0, 0);
      Stage.Mark("h0", ar[0].hero.b["Head"].position + V(0, 0.62f, 0), split ? camB : null); Stage.Mark("f0", ar[0].o + E0 + V(-0.2f, 1.5f, 0), split ? camB : null); Stage.Mark("w0", ar[0].o + V(-2.3f, 1.95f, 0.35f), split ? camB : null);
      if (split) { Stage.Mark("h1", ar[1].hero.b["Head"].position + V(0, 0.62f, 0), camT); Stage.Mark("f1", ar[1].o + E0 + V(-0.2f, 1.5f, 0), camT); }
      Stage.Val("hp0", hp0); Stage.Val("pe0", pe0); Stage.Val("hp1", hp1); Stage.Val("pe1", pe1); Stage.Val("gain", gain); Stage.Val("regen", regen); Stage.Val("hid", hid); Stage.Txt("snd", snd);
    }
  }
}
