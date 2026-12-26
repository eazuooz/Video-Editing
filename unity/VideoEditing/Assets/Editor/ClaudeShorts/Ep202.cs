// 202 - Why a mark on the floor is not painted onto the character who stands on it. The mark is a picture projected through a box onto every surface inside the box (a decal).
// D1 the picture is pressed onto uneven ground. D2 a character walks into the box and is painted as well. D3 a flat box spares the body but also cuts the picture off the stones.
// D4 a name tag: only the ground takes the picture. D5 the other way round: only the character takes it.
// Self-authored teaching model with our own shader (Stamp.shader): the shapes, the picture and the box sizes are ours, not the data or code of any game.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep202 : IEpisode {
    const float HH = 1.62f; static readonly Vector3 C = new Vector3(0.35f, 0, 0.1f); const float SIZE = 3.5f, TALL = 2.3f, LOW = 0.11f, BOT = -0.06f;
    class Doll { public GameObject root, body, ghost; public Transform[] gb; public Vector3 off; public Transform[] bones; public Quaternion[] rest; public Dictionary<string, Transform> b = new Dictionary<string, Transform>(); public float h; public Quaternion frame = Quaternion.identity; }
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static int At(int n, float u) { return Mathf.RoundToInt(u * n); }
    T Rig<T>(T d, GameObject body, float h, AnimationClip c) where T : Doll {
      d.root = body.transform.parent.gameObject; d.body = body; d.h = h; d.bones = body.GetComponentsInChildren<Transform>().Where(x => x != body.transform).ToArray(); if (c != null) { d.ghost = UnityEngine.Object.Instantiate(body, d.root.transform); foreach (var q in d.ghost.GetComponentsInChildren<Renderer>()) q.enabled = false; d.gb = d.ghost.GetComponentsInChildren<Transform>().Where(x => x != d.ghost.transform).ToArray(); Sample(d, c, 0); } var bb = Stage.BoundsOf(body); d.off = body.transform.position - new Vector3(bb.center.x, bb.min.y, bb.center.z); d.rest = d.bones.Select(x => x.localRotation).ToArray(); foreach (var x in d.bones) d.b[x.name] = x; foreach (var m in body.GetComponentsInChildren<SkinnedMeshRenderer>()) m.forceMatrixRecalculationPerRender = true; return d;
    }
    static void Sample(Doll d, AnimationClip c, float time) { c.SampleAnimation(d.ghost, time); for (int i = 0; i < d.bones.Length; i++) { d.bones[i].localPosition = d.gb[i].localPosition; d.bones[i].localRotation = d.gb[i].localRotation; d.bones[i].localScale = d.gb[i].localScale; } }
    void Pose(Doll d, Vector3 at, Vector3 face, AnimationClip c, float time, float hop = 0) {
      face.y = 0; for (int i = 0; i < d.bones.Length; i++) d.bones[i].localRotation = d.rest[i]; if (c != null) Sample(d, c, Mathf.Repeat(time, c.length - 0.01f)); var rot = Quaternion.LookRotation(face.sqrMagnitude < 1e-4f ? Vector3.back : face.normalized); d.frame = rot; if (c != null) rot *= Quaternion.Euler(0, -90, 0); d.body.transform.rotation = rot; d.body.transform.position = at + rot * d.off + Vector3.up * hop;
    }
    readonly List<Material> ground = new List<Material>(), body = new List<Material>(); Doll hero; AnimationClip idle, run; readonly LineRenderer[] edge = new LineRenderer[12]; GameObject sheet; Material sheetM; Texture2D pic; Transform boxT;
    Material G(int c) { var m = Stage.Shaded("ClaudeShorts/Stamp"); m.SetColor("_Base", Stage.Hex(c)); ground.Add(m); return m; }
    static Texture2D Picture() { const int N = 1024; var t = new Texture2D(N, N, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; var px = new Color[N * N];
      float Band(float d, float w) { return Mathf.Clamp01((w - Mathf.Abs(d)) * N * 0.5f + 0.5f); }
      for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { float u = (x + 0.5f) / N - 0.5f, v = (y + 0.5f) / N - 0.5f, r = Mathf.Sqrt(u * u + v * v), an = Mathf.Atan2(v, u), a = 0; a = Mathf.Max(a, Band(r - 0.46f, 0.016f)); a = Mathf.Max(a, Band(r - 0.36f, 0.010f)); a = Mathf.Max(a, Band(r - 0.12f, 0.012f));
          for (int k = 0; k < 6; k++) { float b = k * Mathf.PI / 3 + Mathf.PI / 6, c = b + 2 * Mathf.PI / 3; Vector2 p = new Vector2(Mathf.Cos(b), Mathf.Sin(b)) * 0.36f, q = new Vector2(Mathf.Cos(c), Mathf.Sin(c)) * 0.36f, m = new Vector2(u, v), d = q - p; float s = Mathf.Clamp01(Vector2.Dot(m - p, d) / d.sqrMagnitude); a = Mathf.Max(a, Band((m - p - d * s).magnitude, 0.010f)); }
          float seg = Mathf.Repeat(an / (Mathf.PI / 12), 1); if (r > 0.385f && r < 0.435f && seg > 0.3f && seg < 0.7f) a = 1; px[y * N + x] = new Color(1, 1, 1, a); }
      t.SetPixels(px); t.Apply(false); return t; }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x1a2433); Stage.sun.transform.rotation = Quaternion.Euler(52, -34, 0); Stage.sun.intensity = 1.15f; Stage.sun.color = Stage.Hex(0xfff3e0); QualitySettings.shadowDistance = 40;
      idle = Stage.Clip(Stage.Find("Idle_A.fbx")); run = Stage.Clip(Stage.Find("Walk_A.fbx")); var rnd = new System.Random(5); Material[] tile = { G(0x7d8794), G(0x727c8a), G(0x868f9b), G(0x6b7583) };
      for (int i = 0; i < 10; i++) for (int j = 0; j < 7; j++) { float h = (float)rnd.NextDouble() * 0.05f; Stage.Box(V(-4.5f + i, -0.25f + h, -2.6f + j * 0.95f), V(0.96f, 0.5f, 0.91f), tile[rnd.Next(4)]); }
      Material step = G(0x9a8f80), rock = G(0x8b8076), rock2 = G(0x7c7268); Stage.Box(V(2.05f, 0.12f, 0.75f), V(1.9f, 0.42f, 2.3f), step);
      void Rock(float x, float z, float s, float yaw, Material m) { var g = Stage.Box(V(x, s * 0.32f, z), V(s, s * 0.8f, s * 0.86f), m); g.transform.rotation = Quaternion.Euler(9, yaw, -7); }
      Rock(-0.75f, 0.95f, 0.62f, 24, rock); Rock(-0.2f, 1.35f, 0.44f, 50, rock2); Rock(1.05f, -1.0f, 0.5f, 15, rock); Rock(-3.6f, 1.6f, 0.8f, 34, rock2); Rock(0.55f, 1.35f, 0.36f, 70, rock);
      pic = Picture(); Shader.SetGlobalTexture("_StampTex", pic); Shader.SetGlobalColor("_StampCol", Stage.Hex(0xffcf3a).linear);
      sheet = Stage.Prim(PrimitiveType.Quad, Vector3.zero, Vector3.one, null, null, "sheet"); sheetM = Stage.Shaded("Universal Render Pipeline/Unlit"); sheetM.SetTexture("_BaseMap", pic); sheetM.SetFloat("_Surface", 1); sheetM.SetFloat("_ZWrite", 0); sheetM.SetFloat("_Cull", 0); sheetM.SetFloat("_SrcBlend", 5); sheetM.SetFloat("_DstBlend", 10); sheetM.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); sheetM.renderQueue = 3000; sheetM.SetColor("_BaseColor", Stage.Hex(0xffe27a)); sheet.GetComponent<Renderer>().sharedMaterial = sheetM; sheet.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
      for (int i = 0; i < 12; i++) edge[i] = Stage.Line(Stage.Flat(Stage.Hex(0x6df0ff)), 0.028f, null); boxT = new GameObject("projector").transform;
      var hr = Stage.Group("hero"); var hb = Stage.Place("Character_10_1_1.fbx", Vector3.zero, HH, 0, hr.transform); hero = Rig(new Doll(), hb, HH, idle);
      foreach (var r in hb.GetComponentsInChildren<Renderer>()) r.sharedMaterials = r.sharedMaterials.Select(o => { var m = Stage.Shaded("ClaudeShorts/Stamp"); if (o.HasProperty("_BaseMap") && o.GetTexture("_BaseMap") != null) m.SetTexture("_BaseMap", o.GetTexture("_BaseMap")); else if (o.HasProperty("_MainTex") && o.GetTexture("_MainTex") != null) m.SetTexture("_BaseMap", o.GetTexture("_MainTex")); m.SetColor("_Base", o.HasProperty("_BaseColor") ? o.GetColor("_BaseColor") : Color.white); body.Add(m); return m; }).ToArray();
      Debug.Log("[202] ground materials " + ground.Count + ", character materials " + body.Count);
    }
    // the projector: a box whose own y axis is the direction of projection
    void Box(Vector3 mid, Quaternion rot, Vector3 size, float show) { boxT.position = mid; boxT.rotation = rot; boxT.localScale = size; Shader.SetGlobalMatrix("_StampBox", boxT.worldToLocalMatrix); int e = 0; for (int ax = 0; ax < 3; ax++) for (int s = -1; s <= 1; s += 2) for (int t = -1; t <= 1; t += 2) { Vector3 p = Vector3.zero; p[(ax + 1) % 3] = s * 0.5f; p[(ax + 2) % 3] = t * 0.5f; Vector3 q = p; p[ax] = -0.5f; q[ax] = 0.5f; var l = edge[e++]; l.enabled = show > 0.01f; l.positionCount = 2; l.SetPosition(0, boxT.TransformPoint(p)); l.SetPosition(1, boxT.TransformPoint(q)); } }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; int N = Mathf.Max(2, s.frames); float w = (float)f / N; Stage.Look(V(-0.45f, 4.3f, -7.6f), V(0.3f, 0.9f, 0.1f), 41);
      float tall = TALL, on = 1, from = -0.6f, gRecv = 1, cRecv = 1, sheetA = 0, sheetY = 1; Vector3 hp = V(-3.0f, 0.04f, -0.35f); float yaw = 90; bool going = false, front = false;
      void Walk(float a, float b, float x0, float x1) { float q = Stage.Seg(w, a, b); hp.x = Mathf.Lerp(x0, x1, q); going = q > 0 && q < 1; }
      if (n == "D1") { on = 1; float d = Stage.Ease(Stage.Seg(w, 0.22f, 0.62f)); sheetA = Stage.Seg(w, 0.04f, 0.12f) * (1 - Stage.Seg(w, 0.60f, 0.68f)); sheetY = Mathf.Lerp(TALL + BOT, 0.0f, d); from = (sheetY - BOT) / TALL - 0.5f; if (w > 0.62f) from = -0.6f; if (f == At(N, 0.22f)) snd = "whoosh"; if (f == At(N, 0.60f)) snd = "knock"; }
      if (n == "D2") { Walk(0.02f, 0.52f, -3.7f, 0.15f); if (w > 0.56f) yaw = Mathf.Lerp(90, 200, Stage.Ease(Stage.Seg(w, 0.56f, 0.68f))); if (f == At(N, 0.52f)) snd = "hit"; }
      if (n == "D3") { hp.x = 0.15f; yaw = 200; tall = Mathf.Lerp(TALL, LOW - BOT, Stage.Ease(Stage.Seg(w, 0.12f, 0.46f))); if (f == At(N, 0.12f)) snd = "whoosh"; if (f == At(N, 0.62f)) snd = "drum"; }
      if (n == "D4") { cRecv = w < 0.38f ? 1 : 0; hp.x = 0.15f; yaw = 200; if (w >= 0.55f) { yaw = Mathf.Lerp(200, 90, Stage.Ease(Stage.Seg(w, 0.55f, 0.62f))); Walk(0.60f, 0.94f, 0.15f, -0.65f); yaw = w > 0.60f ? Mathf.Lerp(90, 270, 1) : yaw; } if (f == At(N, 0.38f)) snd = "knock"; }
      if (n == "D5") { gRecv = 0; front = true; hp = V(0.1f, 0.04f, -0.35f); yaw = 185; on = w >= 0.30f ? 1 : 0; from = 0.5f - Stage.Seg(w, 0.30f, 0.44f) * 1.1f; if (f == At(N, 0.30f)) snd = "whoosh"; if (f == At(N, 0.44f)) snd = "knock"; if (w > 0.60f) yaw = 185 + Mathf.Sin((w - 0.60f) * 9) * 26; }
      if (n == "D1") hp.x = -9f;
      if (front) Stage.Look(V(-0.15f, 2.7f, -5.3f), V(0.12f, 0.8f, 0), 38);
      foreach (var m in ground) m.SetFloat("_Recv", gRecv); foreach (var m in body) m.SetFloat("_Recv", cRecv); Shader.SetGlobalFloat("_StampOn", on); Shader.SetGlobalFloat("_StampFrom", from);
      Pose(hero, hp, Quaternion.Euler(0, yaw, 0) * Vector3.forward, going ? run : idle, t);
      if (front) { Quaternion q = Quaternion.Euler(-90, 0, 0); Box(hp + V(0, 0.72f, -0.25f), q, V(1.25f, 1.5f, 1.25f), 1); } else Box(C + V(0, BOT + tall / 2, 0), Quaternion.identity, V(SIZE, tall, SIZE), 1);
      sheet.SetActive(sheetA > 0.01f); sheet.transform.position = C + V(0, sheetY, 0); sheet.transform.rotation = Quaternion.Euler(90, 0, 0); sheet.transform.localScale = V(SIZE, SIZE, 1); sheetM.SetColor("_BaseColor", Stage.Hex(0xffe27a, sheetA));
      Stage.Mark("hero", hp + V(0, HH + 0.12f, 0)); Stage.Mark("chest", hp + V(0.42f, 0.8f, -0.2f)); Stage.Mark("box", C + V(-SIZE / 2, BOT + tall, SIZE / 2)); Stage.Mark("rock", V(-0.75f, 0.62f, 0.95f)); Stage.Mark("ground", C + V(-1.2f, 0, -1.75f)); Stage.Mark("pic", C + V(0, sheetY, 0)); Stage.Mark("step", V(2.1f, 0.4f, 0.5f));
      Stage.Val("w", w); Stage.Val("tall", tall); Stage.Val("cRecv", cRecv); Stage.Val("inBox", Mathf.Abs(hp.x - C.x) < SIZE / 2 ? 1 : 0); Stage.Txt("snd", snd);
    }
  }
}
