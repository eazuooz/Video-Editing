using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  // 132: attackers must hold a ticket before they may step in. Tickets are returned after the punch; the number of tickets sets the difficulty and a heavy punch costs two. Our own teaching model.
  public class Ep132 : IEpisode {
    const float ROUT = 2.95f, RIN = 1.22f, IN = 0.38f, PUNCH = 0.22f, TC = 0.46f, BACK0 = 0.88f, BACK1 = 1.34f, HIN = 0.62f, HPUNCH = 0.42f, HTC = 0.78f, HB0 = 1.22f, HB1 = 1.80f;
    class Man { public GameObject root, body; public Vector3 off; public float ang, h; public bool big; }
    class Hit { public int who; public float ts; public bool lands; }
    class Pass { public float give, back; public int who; }
    Man hero; readonly List<Man> small = new List<Man>(), giant = new List<Man>(); AnimationClip idle, punch, punchB, hurt; readonly GameObject[] ticket = new GameObject[2]; GameObject board, hero2; readonly GameObject[] star = new GameObject[3], pop = new GameObject[3]; LineRenderer wave, inner; Material waveM; GameObject floorHit;
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Vector3 Dir(float deg) { float a = deg * Mathf.Deg2Rad; return new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); }
    static Mesh Star(int n, float inR) {
      var v = new List<Vector3> { Vector3.zero }; var t = new List<int>(); for (int i = 0; i < n * 2; i++) { float a = Mathf.PI / 2 + Mathf.PI * i / n, r = i % 2 == 0 ? 1 : inR; v.Add(new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, 0)); } for (int i = 0; i < n * 2; i++) { int a = i + 1, b = (i + 1) % (n * 2) + 1; t.AddRange(new[] { 0, a, b, 0, b, a }); }
      var m = new Mesh(); m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateBounds(); return m;
    }
    Man Make(string file, float h, float ang, bool big = false) {
      var m = new Man { root = Stage.Group(file), ang = ang, h = h, big = big }; m.body = Stage.Place(file, Vector3.zero, h, 0, m.root.transform); idle.SampleAnimation(m.body, 0); var b = Stage.BoundsOf(m.body); m.off = m.body.transform.position - new Vector3(b.center.x, b.min.y, b.center.z); return m;
    }
    void Pose(Man m, Vector3 at, Vector3 face, AnimationClip c, float time, float hop = 0, float lean = 0) {
      c.SampleAnimation(m.body, Mathf.Clamp(time, 0, c.length - 0.01f)); face.y = 0; var rot = Quaternion.LookRotation(face.sqrMagnitude < 1e-4f ? Vector3.back : face, Vector3.up) * Quaternion.Euler(lean, 0, 0); m.body.transform.rotation = rot; m.body.transform.position = at + rot * m.off + Vector3.up * hop;
    }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0xf0dcb6); Stage.sun.transform.rotation = Quaternion.Euler(56, -28, 0); Stage.sun.intensity = 1.2f; idle = Stage.Clip(Stage.Find("FightM_Idle.fbx")); punch = Stage.Clip(Stage.Find("FightM_Punch_A.fbx")); punchB = Stage.Clip(Stage.Find("FightM_Punch_B.fbx")); hurt = Stage.Clip(Stage.Find("FightM_Hit_A.fbx"));
      // dojo: plank floor, round mat, paper-screen wall, lanterns, ticket board
      for (int i = -9; i <= 9; i++) Stage.Box(new Vector3(i * 0.95f, -0.08f, 0), new Vector3(0.93f, 0.12f, 14), L(i % 2 == 0 ? 0xc98f55 : 0xbf854c, 0.3f)); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, -0.02f, 0), new Vector3(7.5f, 0.02f, 7.5f), L(0xd8452f)); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, -0.012f, 0), new Vector3(7.1f, 0.02f, 7.1f), L(0xf3e3c4)); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, -0.004f, 0), new Vector3(3.3f, 0.02f, 3.3f), L(0xf7c9a8)); inner = Stage.Line(Stage.Flat(Stage.Hex(0xd8452f)), 0.05f); inner.alignment = LineAlignment.TransformZ; inner.transform.rotation = Quaternion.Euler(90, 0, 0); Stage.SetLine(inner, Enumerable.Range(0, 73).Select(i => Dir(i * 5) * 1.65f + Vector3.up * 0.03f).ToArray());
      Stage.Box(new Vector3(0, 3.4f, 5.6f), new Vector3(22, 7.4f, 0.2f), L(0xf0dcb6)); Stage.Box(new Vector3(0, 0.35f, 5.45f), new Vector3(22, 0.8f, 0.12f), L(0x8a5630)); var wood = L(0x7a4826); var paper = L(0xfffaf0);
      foreach (float x in new[] { -5.1f, 5.1f, -3.0f, 3.0f }) { Stage.Box(new Vector3(x, 2.55f, 5.42f), new Vector3(1.75f, 3.5f, 0.06f), paper); for (int k = -1; k <= 1; k++) Stage.Box(new Vector3(x + k * 0.58f, 2.55f, 5.38f), new Vector3(0.05f, 3.5f, 0.05f), wood); for (int k = 0; k < 5; k++) Stage.Box(new Vector3(x, 0.85f + k * 0.85f, 5.38f), new Vector3(1.8f, 0.05f, 0.05f), wood); } foreach (float x in new[] { -4.05f, 4.05f, -1.95f, 1.95f }) Stage.Box(new Vector3(x, 3.2f, 5.36f), new Vector3(0.2f, 6.4f, 0.16f), L(0x5f3519)); Stage.Box(new Vector3(0, 4.95f, 5.3f), new Vector3(22, 0.26f, 0.3f), L(0x5f3519));
      foreach (float x in new[] { -3.0f, 3.0f }) { Stage.Rod(new Vector3(x, 6.5f, 4.3f), new Vector3(x, 4.75f, 4.3f), 0.02f, wood); var b = Stage.Ball(new Vector3(x, 4.35f, 4.3f), 0.42f, Stage.Glow(Stage.Hex(0xe8402e), 0.35f)); b.transform.localScale = new Vector3(0.95f, 0.80f, 0.95f); foreach (float y in new[] { 4.74f, 3.96f }) Stage.Prim(PrimitiveType.Cylinder, new Vector3(x, y, 4.3f), new Vector3(0.42f, 0.05f, 0.42f), L(0x3a2214)); }
      board = Stage.Group("board"); Stage.Box(new Vector3(0, 3.62f, 5.1f), new Vector3(2.9f, 1.32f, 0.12f), L(0x5f3519), board.transform); Stage.Box(new Vector3(0, 3.62f, 5.03f), new Vector3(2.66f, 1.08f, 0.06f), L(0x2f7d5b), board.transform);
      foreach (float x in new[] { -0.58f, 0.58f }) { Stage.Box(new Vector3(x, 3.62f, 4.98f), new Vector3(1.0f, 0.72f, 0.03f), L(0x245f45), board.transform); }
      var gold = Stage.Lit(Stage.Hex(0xffc726), 0.55f); gold.EnableKeyword("_EMISSION"); gold.SetColor("_EmissionColor", Stage.Hex(0xc98a00) * 0.7f); var st5 = Star(5, 0.45f); var red = Stage.Flat(Stage.Hex(0xd8352a));
      for (int i = 0; i < 2; i++) { ticket[i] = Stage.Group("ticket" + i); Stage.Box(Vector3.zero, new Vector3(0.84f, 0.52f, 0.05f), gold, ticket[i].transform); Stage.Box(new Vector3(0, 0, -0.03f), new Vector3(0.72f, 0.40f, 0.02f), L(0xffe28a), ticket[i].transform); var s = Stage.MeshObj(st5, red, ticket[i].transform); s.transform.localPosition = new Vector3(0, -0.005f, -0.05f); s.transform.localScale = Vector3.one * 0.17f; foreach (float x in new[] { -0.42f, 0.42f }) { var c = Stage.Ball(new Vector3(x, 0, 0), 0.07f, L(0x245f45), ticket[i].transform); c.transform.localScale = new Vector3(0.12f, 0.12f, 0.07f); } }
      hero = Make("Character_1_1_1.fbx", 1.75f, 0); hero2 = Stage.MeshObj(Stage.Disc(), Stage.Flat(Stage.Hex(0x23c7a5, 0.75f))); hero2.transform.localScale = new Vector3(0.55f, 1, 0.55f);
      string[] f = { "Character_2_1_1.fbx", "Character_8_1_1.fbx", "Character_11_2_1.fbx", "Character_6_1_1.fbx", "Character_9_1_1.fbx", "Character_7_1_1.fbx" }; for (int i = 0; i < 6; i++) small.Add(Make(f[i], 1.72f, i * 60)); foreach (var x in new[] { "Character_5_1_1.fbx", "Character_10_1_1.fbx" }) giant.Add(Make(x, 2.6f, 0, true));
      var ym = Stage.Flat(Stage.Hex(0xffd23c), true); var wm = Stage.Flat(Stage.Hex(0xff5a36), true); for (int i = 0; i < 3; i++) { star[i] = Stage.MeshObj(st5, ym); star[i].transform.localScale = Vector3.one * 0.15f; pop[i] = Stage.MeshObj(Star(9, 0.55f), i == 0 ? wm : i == 1 ? ym : Stage.Flat(Color.white, true)); } waveM = Stage.Flat(Stage.Hex(0xffffff, 0.8f)); wave = Stage.Line(waveM, 0.10f); wave.alignment = LineAlignment.TransformZ; wave.transform.rotation = Quaternion.Euler(90, 0, 0);
    }
    static bool Cross(float t, float x) { return t >= x && t - 1f / 60 < x; }
    static float Tc(bool big) { return big ? HTC : TC; }
    void Tickets(int count, List<Pass>[] plan, List<Man> men, float t, float[] scale) {
      for (int i = 0; i < 2; i++) {
        ticket[i].SetActive(i < count && scale[i] > 0.01f); if (i >= count) continue; Vector3 slot = new Vector3(count == 1 ? -0.58f : i == 0 ? -0.58f : 0.58f, 3.62f, 4.86f), p = slot; float k = 1;
        foreach (var q in plan[i]) { if (t < q.give) break; var m = men[q.who]; var head = m.root.transform.position + new Vector3(m.big ? (i == 0 ? -0.46f : 0.46f) : 0, m.h + 0.50f, 0); float a = Stage.Ease(Stage.Seg(t, q.give, q.give + 0.42f)) * (1 - Stage.Ease(Stage.Seg(t, q.back, q.back + 0.42f))); p = Vector3.Lerp(slot, head, a) + Vector3.up * 0.7f * 4 * a * (1 - a); k = Mathf.Lerp(1, 0.92f, a); if (t > q.give + 0.3f && t < q.back + 0.1f && i == 0) Stage.Mark("holder", head); }
        ticket[i].transform.position = p; ticket[i].transform.localScale = Vector3.one * scale[i] * k; ticket[i].transform.rotation = Quaternion.Euler(8, 7 * Mathf.Sin(t * 3 + i), 0);
      }
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f, k2 = s.P("k2", 1) * T, k3 = s.P("k3", 1) * T; var hits = new List<Hit>(); var plan = new[] { new List<Pass>(), new List<Pass>() }; var men = small; int tickets = 0; float drift = 0; float[] sc = { 1, 1 }; string snd = ""; float start = 0;
      Vector3 from = new Vector3(0, 4.7f, -12.0f), at = new Vector3(0, 1.42f, 0.4f); float fov = 33.5f; float[] ang = { 0, 60, 120, 180, 240, 300 };
      switch (s.name) {
        case "D1": tickets = 0; for (float a = 0.34f * T; a < T; a += 1.62f) for (int i = 0; i < 6; i++) hits.Add(new Hit { who = i, ts = a + (i % 3) * 0.03f, lands = true }); break;
        case "D2": {
          tickets = 1; start = -10; drift = 2; float pulse = Stage.Ease(Stage.Seg(t, 0.30f * k2, 0.42f * k2)) * (1 - Stage.Ease(Stage.Seg(t, 0.80f * k2, 0.95f * k2))); sc[0] = Stage.Ease(Stage.Seg(t, 0.12f * k2, 0.30f * k2)) * (1 + 0.45f * pulse); int[] turn = { 3, 0, 4, 1, 5, 2 }; float g = k2 + 0.10f, b = Mathf.Max(k3 + 0.10f, g + 0.45f + BACK1); int n = 0;
          while (g < T && n < 6) { float ts = g + 0.45f; if (n > 0) b = ts + BACK0 + 0.1f; plan[0].Add(new Pass { give = g, back = b, who = turn[n] }); hits.Add(new Hit { who = turn[n], ts = ts }); g = b + 0.44f; n++; } break; }
        case "D3": {
          tickets = 2; start = -4; drift = 2; sc[1] = Stage.Ease(Stage.Seg(t, 0.10f * T, 0.26f * T)) * (1 + 0.35f * Mathf.Sin(Mathf.PI * Stage.Seg(t, 0.10f * T, 0.42f * T))); float g = 0.40f * T; int[][] pair = { new[] { 0, 3 }, new[] { 5, 2 } }; for (int n = 0; n < 2; n++) { for (int j = 0; j < 2; j++) { plan[j].Add(new Pass { give = g, back = g + 0.42f + BACK0 + 0.1f, who = pair[n][j] }); hits.Add(new Hit { who = pair[n][j], ts = g + 0.42f + j * 0.05f, lands = j == 1 }); } g += 0.42f + BACK0 + 0.56f; } break; }
        case "D4": {
          tickets = 2; men = new List<Man> { giant[0], giant[1], small[1], small[2], small[4] }; ang = new float[] { 172, 6, 62, 118, 232 }; drift = 0; float g = 0.20f * k2, g2 = Mathf.Max(k2 + 0.35f, g + 0.45f + HB1 + 0.2f); foreach (var pl in plan) { pl.Add(new Pass { give = g, back = Mathf.Max(g + 0.45f + HB0 + 0.1f, k2 - 0.25f), who = 0 }); pl.Add(new Pass { give = g2, back = g2 + 0.45f + HB0 + 0.1f, who = 1 }); } hits.Add(new Hit { who = 0, ts = g + 0.45f }); hits.Add(new Hit { who = 1, ts = g2 + 0.45f }); Stage.Val("free", t > g2 - 0.05f ? 1 : 0); Stage.Val("given", t > g + 0.2f ? 1 : 0); Stage.Val("back", t > plan[0][0].back + 0.25f ? 1 : 0); break; }
      }
      foreach (var m in small.Concat(giant)) m.root.SetActive(men.Contains(m));
      // hero: turn to the attacker, sidestep a single punch, take the hit when somebody else lands too
      var hp = Vector3.zero; var look = Vector3.back; float hop = 0; AnimationClip hc = idle; float ht = Mathf.Repeat(t, idle.length - 0.02f), lastHit = -9; Vector3 popAt = Vector3.zero; bool struck = false; float shake = 0; float w2 = -1; Vector3 wAt = Vector3.zero;
      foreach (var h in hits) {
        var m = men[h.who]; float tc = h.ts + Tc(m.big), a = ang[h.who] + start + drift * t; var d = Dir(a); if (t > tc - 0.75f && t < tc + 0.9f && !(s.name == "D3" && h.lands) && s.name != "D1") look = Vector3.Lerp(look, d, Stage.Ease(Stage.Seg(t, tc - 0.75f, tc - 0.35f)) * (1 - Stage.Ease(Stage.Seg(t, tc + 0.55f, tc + 0.9f))));
        if (!h.lands) { var side = new Vector3(-d.z, 0, d.x); if (side.z > 0.1f && s.name != "D3") side = -side; float q = Stage.Ease(Stage.Seg(t, tc - 0.17f, tc + 0.02f)) * (1 - Stage.Ease(Stage.Seg(t, tc + 0.42f, tc + 0.75f))); hp += side * q * (m.big ? 1.15f : 0.85f) - d * q * 0.15f; hop += 0.22f * Mathf.Sin(Mathf.PI * Stage.Seg(t, tc - 0.17f, tc + 0.02f)); if (Cross(t, tc - 0.10f)) snd = m.big ? "drum" : "whoosh"; if (t >= tc && t < tc + 0.8f) Stage.Val("safe", 1); if (m.big && t >= tc) { w2 = t - tc; wAt = d * 0.35f; } }
        else if (t >= tc) { lastHit = Mathf.Max(lastHit, tc); struck = true; popAt = hp + d * 0.35f + Vector3.up * 1.15f; if (Cross(t, tc)) snd = "hit"; }
      }
      if (struck) { float q = t - lastHit; if (q < hurt.length / 1.1f) { hc = hurt; ht = q * 1.1f; } shake = 0.10f * Mathf.Exp(-q * 7) * Mathf.Sin(q * 60); }
      if (w2 >= 0) shake += 0.12f * Mathf.Exp(-w2 * 6) * Mathf.Sin(w2 * 55); hero.root.transform.position = Vector3.zero; Pose(hero, hp, look, hc, ht, hop); hero2.transform.position = hp + Vector3.up * 0.035f;
      for (int i = 0; i < men.Count; i++) {
        var m = men[i]; float a = ang[i] + start + drift * t, r = ROUT; var c = idle; float time = Mathf.Repeat(t * 0.9f + i * 0.37f, idle.length - 0.02f), lean = 0; var d = Dir(a);
        foreach (var h in hits.Where(x => x.who == i)) { float p = t - h.ts; if (p < 0) continue; if (!m.big) { if (p > BACK1) continue; r = Mathf.Lerp(ROUT, RIN, Stage.Ease(p / IN)); r = Mathf.Lerp(r, ROUT, Stage.Ease(Stage.Seg(p, BACK0, BACK1))); if (p > PUNCH && p < PUNCH + punch.length / 1.1f) { c = i % 2 == 0 ? punch : punch; time = (p - PUNCH) * 1.1f; } } else { if (p > HB1) continue; r = Mathf.Lerp(ROUT, 1.42f, Stage.Ease(p / HIN)); r = Mathf.Lerp(r, ROUT, Stage.Ease(Stage.Seg(p, HB0, HB1))); if (p > HPUNCH && p < HPUNCH + punch.length / 0.72f) { c = punch; time = (p - HPUNCH) * 0.72f; } } }
        m.root.transform.position = d * r; Pose(m, d * r, -d, c, time);
      }
      Tickets(tickets, plan, men, t, sc); board.SetActive(tickets > 0);
      for (int i = 0; i < 3; i++) { float q = t - lastHit; bool on = struck && q < 0.42f; pop[i].SetActive(on); if (on) { pop[i].transform.position = popAt + Vector3.back * (0.5f + i * 0.02f); pop[i].transform.localScale = Vector3.one * (0.75f - i * 0.2f) * (0.4f + 0.6f * Stage.Ease(q / 0.09f)) * (1 - Stage.Ease((q - 0.26f) / 0.16f)); pop[i].transform.rotation = Stage.cam.transform.rotation * Quaternion.Euler(0, 0, i * 20 + q * 60); } star[i].SetActive(struck && q > 0.15f && q < 1.5f); float sa = t * 5 + i * 2.094f; star[i].transform.position = hp + new Vector3(Mathf.Cos(sa) * 0.42f, 2.02f, Mathf.Sin(sa) * 0.42f); star[i].transform.rotation = Stage.cam.transform.rotation; }
      wave.enabled = w2 >= 0 && w2 < 0.55f; if (wave.enabled) { float r = 0.3f + 2.2f * Stage.Ease(w2 / 0.55f); waveM.SetColor("_Color", Stage.Hex(0xffffff, 0.85f * (1 - w2 / 0.55f))); Stage.SetLine(wave, Enumerable.Range(0, 49).Select(i => wAt + Dir(i * 7.5f) * r + Vector3.up * 0.04f).ToArray()); }
      if (s.name == "D2") { float z = Stage.Ease(Stage.Seg(t, 0.12f * k2, 0.40f * k2)) * (1 - Stage.Ease(Stage.Seg(t, 0.80f * k2, k2))); from = Vector3.Lerp(from, new Vector3(0, 4.4f, -5.2f), z); at = Vector3.Lerp(at, new Vector3(0, 3.35f, 5), z); }
      if (s.name == "D1") { from = new Vector3(0, 4.5f, -10.6f); at = new Vector3(0, 1.05f, 0.1f); }
      Stage.Look(from + Vector3.up * shake, at + Vector3.up * shake, fov); Stage.Mark("board", new Vector3(tickets == 1 ? -0.58f : 0, 3.62f, 4.8f)); Stage.Mark("hero", hp + Vector3.up * 2.1f); Stage.Val("struck", struck ? 1 : 0); Stage.Val("have", s.name == "D2" && plan[0].Any(q => t > q.give + 0.35f && t < q.back) ? 1 : 0); Stage.Val("turns", s.name == "D2" ? plan[0].Count(q => t > q.give + 0.35f) : 0);
      if (s.name == "D4") { Stage.Mark("big0", men[0].root.transform.position + Vector3.up * 2.8f); Stage.Mark("big1", men[1].root.transform.position + Vector3.up * 2.75f); }
      Stage.Txt("snd", snd);
    }
  }
}
