// Three tiny games that really run side by side: breakout, a jumping runner, a bullet dodger. They stand for "small enough to finish in a weekend".
// Until "start" the three games are put together piece by piece (bricks, ground, player, boss), so the picture shows something small being built.
// Each is simulated with fixed steps and played by a simple rule; "start" is the second at which they begin to move, "art" the second at which plain boxes get colour.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class WeekendGames : IEpisode {
    const float U = 60f, PW = 9.4f, PH = 8.2f; static readonly float[] CX = { -10.35f, 0, 10.35f }; const float CY = -1.3f; string shot; int simF; Transform R; Material white, gray, dark; string snd;
    // breakout
    Vector2 ball, bv; float pad; bool[] brick = new bool[40]; int[] pop = new int[40]; GameObject gBall, gPad; GameObject[] gBrick = new GameObject[40]; Material[] mBrick = new Material[5]; List<GameObject> trail = new List<GameObject>(); Vector2[] hist = new Vector2[10];
    // runner
    float ry, rv, scroll; int rot; GameObject gRun, gGround; GameObject[] gSpike = new GameObject[6]; float[] sx = new float[6]; float[] sh = new float[6]; Material mRun, mSpike, mGround; bool air; float ang;
    // dodger
    Vector2 me, mv; class Bul { public Vector2 p, v; public bool on; public GameObject g; } List<Bul> bul = new List<Bul>(); GameObject gMe, gBoss; Material mMe, mBul, mBoss; int fire; float spin; uint seed;
    float Rnd() { seed = seed * 1664525u + 1013904223u; return (seed >> 8) / 16777216f; }
    static Material F(int c, float a = 1) { return WideStage.Flat(c, a); }
    GameObject Q(string n, float w, float h, Material m, Transform p, float z = 0) { var g = WideStage.Quad(n, w, h, m, p); g.transform.localPosition = new Vector3(0, 0, z); return g; }
    Transform[] pan = new Transform[3]; GameObject[] cover = new GameObject[3];
    public void Build() {
      R = Stage.Group("Weekend").transform; string[] name = { "벽돌 깨기", "점프 게임", "탄막 피하기" }; dark = F(0x171c27); gray = F(0x7d8798); white = F(0xffffff);
      for (int i = 0; i < 3; i++) { pan[i] = Stage.Group("panel " + i, R).transform; pan[i].localPosition = new Vector3(CX[i], CY, 0); Q("edge", PW + .16f, PH + .16f, F(0x566070), pan[i], 3); Q("back", PW, PH, dark, pan[i], 2.9f); var l = WideStage.Label(name[i], .72f, Stage.Hex(0xe8cf83), pan[i]); l.transform.localPosition = new Vector3(0, PH / 2 + .62f, 0); }
      int[] cols = { 0xef5b5b, 0xf2a154, 0xf3d35b, 0x6fcf7f, 0x5aa9e6 }; for (int i = 0; i < 5; i++) mBrick[i] = F(0x7d8798); for (int i = 0; i < 40; i++) { gBrick[i] = Q("brick", 1.02f, .42f, mBrick[i / 8], pan[0], 1); } colB = cols; gPad = Q("pad", 1.9f, .28f, white, pan[0], 1); for (int i = 0; i < 8; i++) trail.Add(Q("trail", .3f, .3f, F(0xffffff, .30f - .035f * i), pan[0], 1.2f)); gBall = Q("ball", .34f, .34f, white, pan[0], .9f);
      mGround = F(0x7d8798); mRun = F(0xffffff); mSpike = F(0x7d8798); gGround = Q("ground", PW, 1.4f, mGround, pan[1], 1); gGround.transform.localPosition = new Vector3(0, -PH / 2 + .7f, 1); gRun = Q("runner", .8f, .8f, mRun, pan[1], .8f); for (int i = 0; i < 6; i++) gSpike[i] = Q("block", .7f, 1, mSpike, pan[1], .9f);
      mMe = F(0xffffff); mBul = F(0x7d8798); mBoss = F(0x7d8798); gMe = Q("me", .5f, .5f, mMe, pan[2], .8f); gBoss = Q("boss", 1.3f, .9f, mBoss, pan[2], .9f); for (int i = 0; i < 150; i++) bul.Add(new Bul { g = Q("bullet", .24f, .24f, mBul, pan[2], 1) });
    }
    int[] colB;
    void Reset() { seed = 5; ball = new Vector2(.6f, -2.2f); bv = new Vector2(3.6f, 5.4f); pad = 0; for (int i = 0; i < 40; i++) { brick[i] = true; pop[i] = 0; } for (int i = 0; i < 10; i++) hist[i] = ball; ry = 0; rv = 0; air = false; ang = 0; float x = 5; for (int i = 0; i < 6; i++) { x += 4.5f + 1.4f * Rnd(); sx[i] = x; sh[i] = .7f + .7f * Rnd(); } me = new Vector2(0, -2.6f); mv = Vector2.zero; foreach (var b in bul) b.on = false; fire = 0; spin = 0; }
    static Vector2 BP(int i) { return new Vector2(-4.0f + (i % 8) * 1.143f, 3.55f - (i / 8) * .52f); }
    void Step() {
      snd = null; const float dt = 1f / 60; for (int i = 9; i > 0; i--) hist[i] = hist[i - 1]; hist[0] = ball; // breakout
      ball += bv * dt; if (Mathf.Abs(ball.x) > PW / 2 - .2f) { bv.x = -Mathf.Sign(ball.x) * Mathf.Abs(bv.x); snd = "soft"; } if (ball.y > PH / 2 - .2f) bv.y = -Mathf.Abs(bv.y); float aim = ball.x + (bv.y < 0 ? bv.x * Mathf.Max(0, (ball.y + 3.5f) / -bv.y) * .8f : 0); pad = Mathf.MoveTowards(pad, Mathf.Clamp(aim, -3.7f, 3.7f), 6.5f * dt);
      if (bv.y < 0 && ball.y < -3.3f && ball.y > -3.8f && Mathf.Abs(ball.x - pad) < 1.15f) { float a = (ball.x - pad) * .75f + .22f * (Rnd() - .5f); float sp = 6.9f; bv = new Vector2(Mathf.Sin(a) * sp, Mathf.Cos(a) * sp); snd = "knock"; } if (ball.y < -4.3f) { ball = new Vector2(pad, -3); bv = new Vector2(2.4f, 6.2f); }
      for (int i = 0; i < 40; i++) { if (pop[i] > 0) pop[i]--; if (!brick[i]) continue; var d = ball - BP(i); if (Mathf.Abs(d.x) < .51f + .17f && Mathf.Abs(d.y) < .21f + .17f) { brick[i] = false; pop[i] = 12; if (Mathf.Abs(d.x) / .51f > Mathf.Abs(d.y) / .21f) bv.x = Mathf.Sign(d.x) * Mathf.Abs(bv.x); else bv.y = Mathf.Sign(d.y) * Mathf.Abs(bv.y); snd = "soft"; break; } }
      float far = 0; for (int i = 0; i < 6; i++) far = Mathf.Max(far, sx[i]); const float RX = -2.6f; for (int i = 0; i < 6; i++) { sx[i] -= 5.2f * dt; if (sx[i] < -PW / 2 - 1) { far += 4.5f + 1.8f * Rnd(); sx[i] = far; sh[i] = .7f + .7f * Rnd(); } if (!air && sx[i] > RX && sx[i] - RX < 2.0f) { air = true; rv = 10.6f; } } // runner
      if (air) { rv -= 27f * dt; ry += rv * dt; ang -= 300 * dt; if (ry <= 0) { ry = 0; rv = 0; air = false; ang = 0; } }
      spin += .11f; if (++fire % 9 == 0) for (int k = 0; k < 4; k++) foreach (var b in bul) if (!b.on) { float a = spin + k * Mathf.PI / 2 + Mathf.Sin(fire * .013f); b.on = true; b.p = new Vector2(0, 2.7f); b.v = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 2.7f; break; } // dodger
      var best = Vector2.zero; float bs = -1e9f; for (int k = 0; k < 9; k++) { var dir = k == 8 ? Vector2.zero : new Vector2(Mathf.Cos(k * Mathf.PI / 4), Mathf.Sin(k * Mathf.PI / 4)); float score = -(me + dir * .7f - new Vector2(0, -2.2f)).magnitude * .22f + (dir == mv ? .12f : 0); for (int st = 1; st <= 5; st++) { var at = me + dir * 4.2f * st * .09f; if (Mathf.Abs(at.x) > PW / 2 - .4f || at.y < -PH / 2 + .4f || at.y > 1) score -= 5; foreach (var b in bul) if (b.on) { float q = (b.p + b.v * st * .09f - at).magnitude; if (q < .75f) score -= (.75f - q) * 9 / st; } } if (score > bs) { bs = score; best = dir; } } mv = best; me += mv * 4.2f * dt; me = new Vector2(Mathf.Clamp(me.x, -PW / 2 + .4f, PW / 2 - .4f), Mathf.Clamp(me.y, -PH / 2 + .4f, 1));
      foreach (var b in bul) if (b.on) { b.p += b.v * dt; if (Mathf.Abs(b.p.x) > PW / 2 - .15f || Mathf.Abs(b.p.y) > PH / 2 - .15f) b.on = false; }
    }
    public void Frame(Shot s, int f, float u, float t) {
      if (shot != s.name || f < simF) { Reset(); shot = s.name; simF = -1; } int start = (int)(s.P("start") * 60); while (simF < f) { simF++; if (simF >= start) Step(); } if (snd != null && f >= start) WideStage.Snd(snd);
      float k = Stage.Ease((t - s.P("art", 0)) / .5f); System.Func<int, int, Color> mix = (a, b) => Color.Lerp(Stage.Hex(a), Stage.Hex(b), k); for (int i = 0; i < 5; i++) mBrick[i].SetColor("_Color", mix(0x7d8798, colB[i])); mGround.SetColor("_Color", mix(0x7d8798, 0x5f9e4e)); mRun.SetColor("_Color", mix(0xffffff, 0xf3d35b)); mSpike.SetColor("_Color", mix(0x7d8798, 0xef5b5b)); mMe.SetColor("_Color", mix(0xffffff, 0x73c7c2)); mBul.SetColor("_Color", mix(0x9aa3b3, 0xf58fb0)); mBoss.SetColor("_Color", mix(0x7d8798, 0xb07be0));
      float built = start < 90 ? 1 : Mathf.Clamp01((t - .3f) / (s.P("start") - .9f)); System.Func<float, float> bp = at => { float q = Mathf.Clamp01((built - at) / .05f); return built >= 1 ? 1 : q <= 0 ? 0 : Stage.Ease(q) * (1 + .3f * Mathf.Sin(q * Mathf.PI)); };
      for (int i = 0; i < 3; i++) { float q = start < 90 ? 1 : Mathf.Max(.001f, Stage.Ease((t + .22f - .22f * i) / .35f)); pan[i].localScale = new Vector3(q, q, 1); } gPad.transform.localScale = new Vector3(1.9f * bp(.74f), .28f, 1); gBall.transform.localScale = new Vector3(.34f, .34f, 1) * bp(.86f); foreach (var q in trail) q.SetActive(built >= 1);
      gGround.transform.localScale = new Vector3(built >= 1 ? PW : PW * Mathf.Max(.001f, Stage.Ease((built - .08f) / .3f)), 1.4f, 1); gRun.transform.localScale = new Vector3(.8f, .8f, 1) * bp(.48f); gBoss.transform.localScale = new Vector3(1.3f, .9f, 1) * bp(.28f); gMe.transform.localScale = new Vector3(.5f, .5f, 1) * bp(.62f);
      for (int i = 0; i < 40; i++) { gBrick[i].SetActive(brick[i] || pop[i] > 0); var q = BP(i); gBrick[i].transform.localPosition = new Vector3(q.x, q.y, 1); float z = brick[i] ? bp(.02f + i * .018f) : pop[i] / 12f; gBrick[i].transform.localScale = new Vector3(1.02f * z, .42f * z, 1); } gBall.transform.localPosition = new Vector3(ball.x, ball.y, .9f); for (int i = 0; i < 8; i++) trail[i].transform.localPosition = new Vector3(hist[i + 1].x, hist[i + 1].y, 1.2f); gPad.transform.localPosition = new Vector3(pad, -3.6f, 1);
      float g0 = -PH / 2 + 1.4f; gRun.transform.localPosition = new Vector3(-2.6f, g0 + .4f + ry, .8f); gRun.transform.localRotation = Quaternion.Euler(0, 0, ang); for (int i = 0; i < 6; i++) { bool on = sx[i] < PW / 2 - .35f && sx[i] > -PW / 2 + .35f; gSpike[i].SetActive(on); gSpike[i].transform.localPosition = new Vector3(sx[i], g0 + sh[i] / 2, .9f); gSpike[i].transform.localScale = new Vector3(.7f, sh[i], 1); }
      gMe.transform.localPosition = new Vector3(me.x, me.y, .8f); gMe.transform.localRotation = Quaternion.Euler(0, 0, 45); gBoss.transform.localPosition = new Vector3(Mathf.Sin(simF * .02f) * 0, 2.7f, .7f); foreach (var b in bul) { b.g.SetActive(b.on); if (b.on) b.g.transform.localPosition = new Vector3(b.p.x, b.p.y, 1); }
      var c = Stage.cam; c.orthographic = true; c.orthographicSize = 9; c.transform.position = new Vector3(0, 0, -10); c.transform.rotation = Quaternion.identity;
    }
  }
}
