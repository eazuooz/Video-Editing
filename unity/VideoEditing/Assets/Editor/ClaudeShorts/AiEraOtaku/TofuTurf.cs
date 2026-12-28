// Our own re-creation of the prototype described in the Splatoon interview: a white and a black block, shaped like tofu, shoot ink and take each other's ground.
// The ground is a picture of ink; the share bar on top counts its painted pixels every frame.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class TofuTurf : IEpisode {
    const int TW = 640, TH = 300; const float GW = 23.5f, GH = 11f; static readonly Color32 NEUTRAL = new Color32(0x5a, 0x66, 0x7c, 255), WHITE = new Color32(0xf4, 0xf6, 0xfa, 255), BLACK = new Color32(0x14, 0x16, 0x1d, 255);
    class Tofu { public int id; public Vector2 p, v; public float yaw, wob; public int cool, stun; public GameObject g, body; public Vector2 goal; public int think; }
    class Ink { public Vector3 p, v; public int id; public bool on; public GameObject g; public float r; }
    Tofu[] t = new Tofu[4]; List<Ink> ink = new List<Ink>(); byte[] own = new byte[TW * TH]; Color32[] px = new Color32[TW * TH]; Texture2D tex; Material mw, mb; int simF = -1; string shot; uint seed; int nw, nb; GameObject barW, barB; TextMesh pw, pb; string snd; float camK;
    float Rnd() { seed = seed * 1664525u + 1013904223u; return (seed >> 8) / 16777216f; }
    public void Build() {
      var R = Stage.Group("Turf").transform; tex = new Texture2D(TW, TH, TextureFormat.RGBA32, false) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp }; var gm = Stage.Lit(Color.white, .32f); gm.SetTexture("_BaseMap", tex);
      var b = new Pix.MB(); b.Quad(new Vector3(-GW / 2, 0, -GH / 2), new Vector3(GW, 0, 0), new Vector3(0, 0, GH), 0, 0, 1, 1, Vector3.up); Stage.MeshObj(b.Make(), gm, R, "ground");
      var rim = Stage.Lit(Stage.Hex(0x343c4b), .2f); Stage.Box(new Vector3(0, .1f, GH / 2 + .2f), new Vector3(GW + .8f, .6f, .4f), rim, R); Stage.Box(new Vector3(0, .1f, -GH / 2 - .2f), new Vector3(GW + .8f, .6f, .4f), rim, R); Stage.Box(new Vector3(-GW / 2 - .2f, .1f, 0), new Vector3(.4f, .6f, GH), rim, R); Stage.Box(new Vector3(GW / 2 + .2f, .1f, 0), new Vector3(.4f, .6f, GH), rim, R);
      mw = Stage.Lit(Stage.Hex(0xf7f5ee), .35f); mb = Stage.Lit(Stage.Hex(0x2b2d36), .5f); var top = Stage.Lit(Stage.Hex(0xe8cf83), .3f);
      for (int i = 0; i < 4; i++) { var q = t[i] = new Tofu { id = i % 2 }; q.g = Stage.Group(i % 2 == 0 ? "white tofu" : "black tofu", R); q.body = Stage.Box(new Vector3(0, .62f, 0), new Vector3(1.5f, 1.15f, 1.15f), q.id == 0 ? mw : mb, q.g.transform); var e = Stage.Lit(q.id == 0 ? Stage.Hex(0x22242c) : Stage.Hex(0xf4f6fa), .2f); for (int k = -1; k <= 1; k += 2) Stage.Box(new Vector3(.16f * k, .16f, -.51f), new Vector3(.09f, .2f, .04f), e, q.body.transform); }
      for (int i = 0; i < 160; i++) ink.Add(new Ink { g = Stage.Ball(Vector3.zero, .19f, mw, R) });
      var P = Stage.cam.transform; Stage.Look(new Vector3(0, 17.2f, -13.6f), new Vector3(0, 0, -1.15f), 36); // share bar: two flat strips and two numbers, fixed to the camera
      var ma = WideStage.Flat(0xf4f6fa); var mk = WideStage.Flat(0x05060a); ma.renderQueue = mk.renderQueue = 3010; barW = WideStage.Quad("bar white", 1, 1, ma, P); barB = WideStage.Quad("bar black", 1, 1, mk, P); pw = WideStage.Label("0%", .30f, Stage.Hex(0x14161d), P); pb = WideStage.Label("0%", .30f, Color.white, P);
      var frame = WideStage.Quad("bar frame", 5.12f, .5f, WideStage.Flat(0xe8cf83), P); frame.transform.localPosition = new Vector3(0, 2.62f, 10.02f); Reset();
    }
    void Reset() { seed = 11; for (int i = 0; i < own.Length; i++) { own[i] = 0; px[i] = NEUTRAL; } nw = nb = 0; Vector2[] at = { new Vector2(-9, 1.8f), new Vector2(9, 1.8f), new Vector2(-9, -2.6f), new Vector2(9, -2.6f) }; for (int i = 0; i < 4; i++) { t[i].p = at[i]; t[i].v = Vector2.zero; t[i].yaw = i % 2 == 0 ? 90 : -90; t[i].cool = i * 3; t[i].think = 0; t[i].wob = 0; } foreach (var q in ink) q.on = false; tex.SetPixels32(px); tex.Apply(false); }
    void Splat(float x, float y, float r, int id) {
      byte o = (byte)(id + 1); int cx = (int)((x / GW + .5f) * TW), cy = (int)((y / GH + .5f) * TH), R = (int)(r / GW * TW * 1.5f); float ph = Rnd() * 6.28f; float rr = r / GW * TW;
      for (int j = Mathf.Max(0, cy - R); j < Mathf.Min(TH, cy + R); j++) for (int i = Mathf.Max(0, cx - R); i < Mathf.Min(TW, cx + R); i++) { float dx = i - cx, dy = j - cy, a = Mathf.Atan2(dy, dx), edge = rr * (1 + .16f * Mathf.Sin(5 * a + ph) + .10f * Mathf.Sin(9 * a - 2 * ph)); if (dx * dx + dy * dy < edge * edge) { int k = j * TW + i; if (own[k] == o) continue; if (own[k] == 1) nw--; else if (own[k] == 2) nb--; own[k] = o; if (o == 1) nw++; else nb++; px[k] = o == 1 ? WHITE : BLACK; } }
    }
    // the nearest patch of ground that is not mine yet
    Vector2 Goal(Tofu q) { float best = 1e9f; var g = q.p; for (int j = 0; j < 6; j++) for (int i = 0; i < 12; i++) { float x = (i + .5f) / 12 * GW - GW / 2, y = (j + .5f) / 6 * GH - GH / 2; int k = (int)((y / GH + .5f) * TH) * TW + (int)((x / GW + .5f) * TW); if (own[k] == q.id + 1) continue; float d = (new Vector2(x, y) - q.p).magnitude + 3.5f * Rnd() + (own[k] == 0 ? 0 : -1.2f); foreach (var m in t) if (m != q && m.id == q.id && (m.goal - new Vector2(x, y)).magnitude < 5) d += 5; if (d < best) { best = d; g = new Vector2(x, y); } } return g; }
    void Step() {
      snd = null; foreach (var q in t) {
        if (--q.think <= 0 || (q.goal - q.p).magnitude < 1.6f) { q.goal = Goal(q); q.think = 50; } var d = q.goal - q.p; float want = Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg, dy = Mathf.DeltaAngle(q.yaw, want); q.yaw += Mathf.Clamp(dy, -5.5f, 5.5f); var fw = new Vector2(Mathf.Sin(q.yaw * Mathf.Deg2Rad), Mathf.Cos(q.yaw * Mathf.Deg2Rad));
        q.v = Vector2.Lerp(q.v, fw * (Mathf.Abs(dy) < 50 ? 3.4f : 1.2f), .12f); foreach (var m in t) if (m != q) { var r = q.p - m.p; if (r.magnitude < 1.9f) q.v += r.normalized * .5f; } q.p += q.v / 60; q.p = new Vector2(Mathf.Clamp(q.p.x, -GW / 2 + 1, GW / 2 - 1), Mathf.Clamp(q.p.y, -GH / 2 + 1, GH / 2 - 1)); q.wob += q.v.magnitude * .055f;
        if (--q.cool <= 0) { q.cool = 7; snd = "soft"; foreach (var k in ink) if (!k.on) { k.on = true; k.id = q.id; k.r = .55f + .45f * Rnd(); float sp = 6.5f + 3.5f * Rnd(), an = (q.yaw + 16 * (Rnd() - .5f)) * Mathf.Deg2Rad; k.p = new Vector3(q.p.x + fw.x * .8f, 1.0f, q.p.y + fw.y * .8f); k.v = new Vector3(Mathf.Sin(an) * sp, 3.2f, Mathf.Cos(an) * sp); break; } } }
      foreach (var k in ink) if (k.on) { k.v.y -= 14f / 60; k.p += k.v / 60; if (k.p.y < .05f) { k.on = false; Splat(k.p.x, k.p.z, k.r, k.id); Splat(k.p.x + (Rnd() - .5f) * 1.6f, k.p.z + (Rnd() - .5f) * 1.6f, k.r * .35f, k.id); } }
    }
    public void Frame(Shot s, int f, float u, float time) {
      if (shot != s.name || f < simF) { Reset(); shot = s.name; simF = -1; for (int i = 0; i < (int)s.P("warm"); i++) Step(); }
      bool moved = false; while (simF < f) { simF++; Step(); moved = true; } if (snd != null && f % 14 == 0) WideStage.Snd("soft"); if (moved || f == 0) { tex.SetPixels32(px); tex.Apply(false); }
      foreach (var q in t) { q.g.transform.position = new Vector3(q.p.x, 0, q.p.y); q.g.transform.rotation = Quaternion.Euler(0, q.yaw + 180, 0); float w = Mathf.Sin(q.wob * 6); q.body.transform.localScale = new Vector3(1.5f * (1 + .05f * w), 1.15f * (1 - .07f * w), 1.15f * (1 + .05f * w)); q.body.transform.localPosition = new Vector3(0, .62f * (1 - .07f * w) + .06f * Mathf.Abs(w), 0); q.body.transform.localRotation = Quaternion.Euler(0, 0, 3 * w); }
      foreach (var k in ink) { k.g.SetActive(k.on); if (k.on) { k.g.transform.position = k.p; k.g.GetComponent<MeshRenderer>().sharedMaterial = k.id == 0 ? mw : mb; } }
      float N = TW * TH, a = nw / N, b = nb / N, tot = Mathf.Max(.0001f, a + b), k0 = a / tot, W = 5f; barW.transform.localPosition = new Vector3(-W / 2 + W * k0 / 2, 2.62f, 10.01f); barW.transform.localScale = new Vector3(W * k0, .38f, 1); barB.transform.localPosition = new Vector3(W / 2 - W * (1 - k0) / 2, 2.62f, 10.01f); barB.transform.localScale = new Vector3(W * (1 - k0), .38f, 1);
      if (pw.GetComponent<MeshRenderer>().sharedMaterial.renderQueue < 3020) pw.GetComponent<MeshRenderer>().sharedMaterial.renderQueue = 3020; pw.text = Mathf.RoundToInt(a * 100) + "%"; pb.text = Mathf.RoundToInt(b * 100) + "%"; pw.transform.localPosition = new Vector3(-W / 2 + .6f, 2.62f, 10); pb.transform.localPosition = new Vector3(W / 2 - .6f, 2.62f, 10); WideStage.Val("white", a); WideStage.Val("black", b);
    }
  }
}
