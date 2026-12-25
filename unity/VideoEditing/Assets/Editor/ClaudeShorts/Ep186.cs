// 186 - Why a 3D fighter is moved in steps on purpose: only the set poses are shown and each is held, instead of letting the computer fill in between them.
// Self-authored teaching model: six poses of a library run cycle, five frames each (our own numbers). No commercial game code, art or sound.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
namespace ClaudeShorts {
  public class Ep186 : IEpisode {
    class Doll { public GameObject root, body, ghost; public Transform[] gb; public Vector3 off; public Transform[] bones; public Quaternion[] rest; public Dictionary<string, Transform> b = new Dictionary<string, Transform>(); public float h; public Quaternion frame = Quaternion.identity; }
    AnimationClip idle, run, walk, stand;
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    T Rig<T>(T d, GameObject body, float h, AnimationClip c) where T : Doll {
      d.root = body.transform.parent.gameObject; d.body = body; d.h = h; d.bones = body.GetComponentsInChildren<Transform>().Where(x => x != body.transform).ToArray(); if (c != null) { d.ghost = UnityEngine.Object.Instantiate(body, d.root.transform); foreach (var q in d.ghost.GetComponentsInChildren<Renderer>()) q.enabled = false; d.gb = d.ghost.GetComponentsInChildren<Transform>().Where(x => x != d.ghost.transform).ToArray(); Sample(d, c, 0); } var bb = Stage.BoundsOf(body); d.off = body.transform.position - new Vector3(bb.center.x, bb.min.y, bb.center.z); d.rest = d.bones.Select(x => x.localRotation).ToArray(); foreach (var x in d.bones) d.b[x.name] = x; foreach (var m in body.GetComponentsInChildren<SkinnedMeshRenderer>()) m.forceMatrixRecalculationPerRender = true; return d;
    }
    static void Sample(Doll d, AnimationClip c, float time) { c.SampleAnimation(d.ghost, time); for (int i = 0; i < d.bones.Length; i++) { d.bones[i].localPosition = d.gb[i].localPosition; d.bones[i].localRotation = d.gb[i].localRotation; d.bones[i].localScale = d.gb[i].localScale; } }
    void Pose(Doll d, Vector3 at, Vector3 face, AnimationClip c, float time, float hop = 0) {
      face.y = 0; for (int i = 0; i < d.bones.Length; i++) d.bones[i].localRotation = d.rest[i]; if (c != null) Sample(d, c, Mathf.Repeat(time, c.length - 0.01f)); var rot = Quaternion.LookRotation(face.sqrMagnitude < 1e-4f ? Vector3.back : face.normalized); d.frame = rot; if (c != null) rot *= Quaternion.Euler(0, -90, 0); d.body.transform.rotation = rot; d.body.transform.position = at + rot * d.off + Vector3.up * hop;
    }

    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    Doll Fig(string file, float h, Transform P) { var g = Stage.Group("figure"); var d = Rig(new Doll(), Stage.Place(file, Vector3.zero, h, 0, g.transform), h, idle); g.transform.SetParent(P, true); return d; }
    const int NK = 6, HOLD = 5, LOOP = NK * HOLD; const float SHELF_Y = 2.40f, SHELF_Z = 1.9f, GAP = 1.12f, TOP = 0.24f; const string WHO = "Character_6_1_1.fbx";
    static readonly Vector3 HERO = new Vector3(0, TOP, -1.0f);
    Doll hero, heroB, runner; readonly Doll[] key = new Doll[NK]; readonly GameObject[] ped = new GameObject[NK]; Material pedOff, pedOn; GameObject shelf, millA, millB; readonly List<Transform[]> belts = new List<Transform[]>();
    static Vector3 KeyAt(int k) { return V((k - (NK - 1) / 2f) * GAP, SHELF_Y, SHELF_Z); }
    float Cyc(float q) { return run.length * Mathf.Repeat(q, 1); }   // time in the run clip at phase q of one cycle
    GameObject Mill(Transform P) {
      var g = Stage.Group("treadmill", P); var T = g.transform; Material body = L(0x39425c, 0.4f), belt = L(0x1d2233, 0.2f), stripe = L(0xf2c14e, 0.3f);
      Stage.Box(V(0, 0.10f, 0), V(2.3f, 0.20f, 0.95f), body, T); Stage.Box(V(0, 0.215f, 0), V(2.1f, 0.03f, 0.72f), belt, T); var st = new Transform[6]; for (int i = 0; i < 6; i++) st[i] = Stage.Box(V(0, 0.232f, 0), V(0.07f, 0.012f, 0.72f), stripe, T).transform; belts.Add(st);
      foreach (float z in new[] { -0.42f, 0.42f }) Stage.Box(V(1.12f, 0.75f, z), V(0.07f, 1.3f, 0.07f), body, T); Stage.Box(V(1.12f, 1.42f, 0), V(0.12f, 0.10f, 0.95f), body, T); Stage.Box(V(1.10f, 1.58f, 0), V(0.06f, 0.26f, 0.5f), L(0x10141f, 0.6f), T); Stage.Box(V(1.065f, 1.58f, 0), V(0.01f, 0.18f, 0.4f), Stage.Glow(Stage.Hex(0xff5a4a), 0.8f), T); return g;
    }
    void Belt(int i, float off) { var st = belts[i]; for (int k = 0; k < 6; k++) { var p = st[k].localPosition; p.x = 1.0f - Mathf.Repeat(k * 0.35f + off, 2.1f); st[k].localPosition = p; } }
    void Hall() {
      var P = Stage.Group("hall").transform; var fl = Stage.MeshObj(Stage.Disc(64), L(0xe7d3ae, 0.05f), P, "floor").transform; fl.localScale = V(60, 1, 60); fl.localPosition = V(0, -0.02f, 0);
      Stage.Box(V(0, 0.0f, -0.9f), V(12.4f, 0.06f, 5.6f), L(0x7fae62, 0.05f), P); Stage.Box(V(0, 0.01f, -0.9f), V(11.9f, 0.06f, 5.1f), L(0xcfe3a2, 0.05f), P); for (int i = -2; i <= 2; i++) Stage.Box(V(i * 2.38f, 0.015f, -0.9f), V(0.05f, 0.06f, 5.1f), L(0xa9c783, 0.05f), P);
      Material frame = L(0x6b4630, 0.1f); Stage.Box(V(0, 2.7f, 5.2f), V(19, 5.4f, 0.3f), L(0xfff4dc, 0.05f), P); for (int i = -4; i <= 4; i++) Stage.Box(V(i * 2.1f + 1.05f, 2.7f, 5.0f), V(0.16f, 5.4f, 0.12f), frame, P); foreach (float y in new[] { 0.6f, 1.9f, 5.3f }) Stage.Box(V(0, y, 5.0f), V(19, 0.16f, 0.12f), frame, P);
      Stage.Box(V(0, 0.3f, 4.98f), V(19, 0.6f, 0.2f), L(0x7b5236, 0.1f), P); Stage.Box(V(0, 5.65f, 4.8f), V(20, 0.55f, 1.1f), L(0x3a2a2a, 0.2f), P);
      shelf = Stage.Group("shelf", P); var S2 = shelf.transform; Stage.Box(V(0, SHELF_Y - 0.07f, SHELF_Z + 0.05f), V(NK * GAP + 0.3f, 0.14f, 0.95f), L(0xf2c14e, 0.4f), S2); Stage.Box(V(0, SHELF_Y - 0.2f, SHELF_Z + 0.3f), V(NK * GAP + 0.1f, 0.14f, 0.4f), L(0x6b4630, 0.1f), S2); foreach (int sx in new[] { -1, 1 }) Stage.Box(V(sx * (NK * GAP / 2 - 0.2f), SHELF_Y - 0.55f, SHELF_Z + 1.4f), V(0.16f, 0.9f, 3.2f), L(0x6b4630, 0.1f), S2);
      pedOff = L(0x51608c, 0.3f); pedOn = Stage.Glow(Stage.Hex(0xff8a2a), 1.3f); for (int k = 0; k < NK; k++) ped[k] = Stage.Prim(PrimitiveType.Cylinder, KeyAt(k) + V(0, 0.015f, 0), V(0.86f, 0.015f, 0.86f), pedOff, S2);
      millA = Mill(P); millB = Mill(P);
    }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0xbfe6f7); Stage.sun.transform.rotation = Quaternion.Euler(50, -30, 0); Stage.sun.intensity = 1.2f; QualitySettings.shadowDistance = 40;
      idle = Stage.Clip(Stage.Find("FightM_Idle.fbx")); run = Stage.Clip(Stage.Find("Runing_A.fbx")); walk = Stage.Clip(Stage.Find("Walk_A.fbx")); stand = Stage.Clip(Stage.Find("Idle_A.fbx"));
      Hall(); hero = Fig(WHO, 1.75f, null); heroB = Fig(WHO, 1.75f, null); runner = Fig(WHO, 1.9f, null); for (int k = 0; k < NK; k++) key[k] = Fig(WHO, 1.25f, shelf.transform);
      Debug.Log("EP186 clips: run " + run.length + " walk " + walk.length + " stand " + stand.length);
    }
    public void Frame(Shot s, int f, float u, float t) {
      string snd = "", n = s.name; float du = 1f / Mathf.Max(1, s.frames); Func<float, bool> At = x => u >= x && u - du < x; bool lab = n == "D1" || n == "D2" || n == "D3"; int fr = f % LOOP, idx = fr / HOLD;
      shelf.SetActive(lab); millA.SetActive(n != "D5"); millB.SetActive(n == "D4"); hero.root.SetActive(n != "D5"); heroB.root.SetActive(n == "D4"); runner.root.SetActive(n == "D5"); Stage.Val("f", f);
      if (n != "D5") Stage.Look(V(0, 1.9f, -6.6f), V(0, 1.24f, 0), 44); millA.transform.localScale = millB.transform.localScale = V(n == "D4" ? 0.82f : 1, 1, 1);
      if (lab) {
        millA.transform.position = V(0, 0, -1.0f); int shown = NK; float q, off = f * 0.05f;
        if (n == "D1") { float p = Stage.Seg(u, 0.10f, 0.80f); q = p * (NK - 1) / NK; off = q * 1.5f; shown = 0; idx = -1; for (int k = 0; k < NK; k++) { float uk = 0.10f + 0.70f * k / (NK - 1); if (u >= uk) shown = k + 1; if (At(uk)) snd = "knock"; } }
        else q = n == "D2" ? fr / (float)LOOP : idx / (float)NK;
        Pose(hero, HERO, Vector3.right, run, Cyc(q)); Belt(0, off);
        for (int k = 0; k < NK; k++) { bool on = k < shown; key[k].root.SetActive(on); float uk = 0.10f + 0.70f * k / (NK - 1); ped[k].GetComponent<MeshRenderer>().sharedMaterial = (n == "D3" && k == idx) || (n == "D1" && on && u < uk + 0.07f) ? pedOn : pedOff; if (on) Pose(key[k], KeyAt(k), Vector3.right, run, Cyc(k / (float)NK), n == "D1" ? 0.5f * (1 - Stage.Ease(Stage.Seg(u, uk, uk + 0.05f))) : 0); }
        for (int k = 0; k < NK; k++) { Stage.Mark("h" + k, KeyAt(k) + V(0, 1.37f, 0)); Stage.Mark("k" + k, KeyAt(k) + V(0, 0.63f, 0)); Stage.Mark("b" + k, KeyAt(k) + V(0, -0.2f, -0.45f)); }
        Stage.Val("n", shown); Stage.Val("idx", idx); Stage.Val("ph", fr / (float)HOLD); if (n == "D2" && At(0.03f)) snd = "whoosh"; if (n == "D3" && At(0.03f)) snd = "psst";
      } else if (n == "D4") {
        Vector3 pa = V(-1.22f, 0, -1.0f), pb = V(1.22f, 0, -1.0f); millA.transform.position = pa; millB.transform.position = pb; Pose(hero, pa + V(0, TOP, 0), Vector3.right, run, Cyc(fr / (float)LOOP)); Pose(heroB, pb + V(0, TOP, 0), Vector3.right, run, Cyc(idx / (float)NK)); Belt(0, f * 0.05f); Belt(1, f * 0.05f);
        Stage.Mark("a", pa + V(0, TOP + 2.25f, 0)); Stage.Mark("b", pb + V(0, TOP + 2.25f, 0)); Stage.Mark("fa", pa + V(0, 0, -0.5f)); Stage.Mark("fb", pb + V(0, 0, -0.5f)); if (At(0.02f)) snd = "whoosh";
      } else {
        Stage.Look(V(0, 1.9f, -7.4f), V(0, 1.15f, 0), 44); int f0 = Mathf.RoundToInt(0.08f * s.frames), f1 = Mathf.RoundToInt(0.92f * s.frames), g = Mathf.Clamp(f - f0, 0, f1 - f0); float x = Mathf.Lerp(-2.4f, 2.4f, g / (float)(f1 - f0)); bool go = f >= f0 && f < f1;
        Pose(runner, V(x, 0, -0.8f), Vector3.right, go ? walk : stand, go ? (g / HOLD) * HOLD / 60f : 0.3f); Stage.Mark("ra", V(-2.4f, 0.03f, -1.7f)); Stage.Mark("rb", V(2.4f, 0.03f, -1.7f)); Stage.Mark("rh", V(x, 2.2f, -0.8f)); Stage.Val("g", g); Stage.Val("gt", f1 - f0); if (f == f0) snd = "whoosh";
      }
      Stage.Txt("snd", snd);
    }
  }
}
