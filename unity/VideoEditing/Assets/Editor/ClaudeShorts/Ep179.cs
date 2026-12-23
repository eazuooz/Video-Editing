using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  // 179: a toy goal whose net is a grid of dots joined by strings. Each step predicts where the dots go and then pulls every string back
  // towards its rest length a few times (position based dynamics with a compliance value). Only the compliance changes between the last three shots.
  // Our own model and values; the ball is larger than a real one so that it cannot slip through the mesh.
  public class Ep179 : IEpisode {
    const int NX = 15, NY = 10, N = NX * NY, PMAX = 13; const float SP = 0.36f, R = 0.34f, PR = 0.05f, MP = 0.03f, MB = 0.43f, GF = -1.3f, A_STIFF = 0.0002f, A_BASE = 0.004f, A_SOFT = 0.015f;
    static readonly Vector3 EYE = new Vector3(5.8f, 4.6f, 6.6f), AT = new Vector3(0f, 1.45f, -0.2f), START = new Vector3(0.18f, R, -4.6f), HOLD = new Vector3(0.18f, 1.62f, 0.25f);
    readonly Vector3[] X = new Vector3[N], V = new Vector3[N], P = new Vector3[N], X0 = new Vector3[N], Sa = new Vector3[N], Sb = new Vector3[N], dP = new Vector3[N];
    readonly float[] W = new float[N], dotS = new float[N], per = new float[N]; readonly int[] cnt = new int[N]; readonly bool[] pinOn = new bool[N], held = new bool[N];
    int[] ca, cb; float[] lam, rodS; GameObject[] rod; Renderer[] rodR, dotR; Transform[] dot; Transform ball; Material mW, mO, mR, mY, mDot, mPin;
    Vector3 bc, bv, dPos, dVel; bool ballOn, ballShow, dOn, dShow, launched; float thick = 1; Transform ball2; string curShot = ""; int curF, contactF = -1, hiRod = -1, HI; float maxZ, baseDepth;
    readonly Stage.ArrowObj[] arr = new Stage.ArrowObj[4];
    readonly List<KeyValuePair<string, Vector3>> pend = new List<KeyValuePair<string, Vector3>>(); void Mk(string id, Vector3 p) { pend.Add(new KeyValuePair<string, Vector3>(id, p)); }
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static bool Cross(float t, float x) { return t >= x && t - 1f / 60 < x; }
    static int Id(int i, int j) { return j * NX + i; }
    static float Pop(float u) { u = Mathf.Clamp01(u); return u <= 0 ? 0 : Stage.Ease(u) + 0.35f * Mathf.Sin(u * Mathf.PI) * (1 - u); }
    static float Tp(int p, float T) { return p <= 3 ? (0.22f + 0.14f * (p - 1)) * T : (0.50f + 0.045f * (p - 3)) * T; }

    public void Build() {
      Stage.sun.transform.rotation = Quaternion.Euler(50, 215, 0); Stage.sun.intensity = 1.2f; Stage.sun.color = Stage.Hex(0xfff4e2); Stage.cam.backgroundColor = Stage.Hex(0x3f9a55);
      Stage.Box(new Vector3(0, -0.1f, 0), new Vector3(260, 0.2f, 260), L(0x58b368, 0.05f)); var dark = L(0x4ea75c, 0.05f); for (float z = -60; z < 40; z += 6) Stage.Box(new Vector3(0, 0.004f, z), new Vector3(260, 0.01f, 3), dark);
      var white = L(0xffffff, 0.3f); var grey = L(0xaab3c2, 0.2f);
      Stage.Box(new Vector3(0, 0.012f, GF), new Vector3(80, 0.02f, 0.13f), white); Stage.Box(new Vector3(0, 0.012f, GF - 5.5f), new Vector3(18.4f, 0.02f, 0.13f), white); foreach (float sx in new[] { -1f, 1f }) Stage.Box(new Vector3(9.15f * sx, 0.012f, GF - 2.75f), new Vector3(0.13f, 0.02f, 5.5f), white);
      float hw = (NX - 1) * 0.5f * SP, top = (NY - 1) * SP;
      foreach (float sx in new[] { -1f, 1f }) { Stage.Rod(new Vector3((hw + 0.1f) * sx, 0, GF), new Vector3((hw + 0.1f) * sx, top + 0.08f, GF), 0.09f, white); Stage.Rod(new Vector3((hw + 0.1f) * sx, top + 0.08f, GF), new Vector3(hw * sx, top, 0), 0.05f, grey); Stage.Rod(new Vector3(hw * sx, 0, 0), new Vector3(hw * sx, top, 0), 0.05f, grey); Stage.Rod(new Vector3((hw + 0.1f) * sx, 0.05f, GF), new Vector3(hw * sx, 0.05f, 0), 0.05f, grey); }
      Stage.Rod(new Vector3(-hw - 0.1f, top + 0.08f, GF), new Vector3(hw + 0.1f, top + 0.08f, GF), 0.09f, white); Stage.Rod(new Vector3(-hw, top, 0), new Vector3(hw, top, 0), 0.05f, grey); Stage.Rod(new Vector3(-hw, 0.05f, 0), new Vector3(hw, 0.05f, 0), 0.05f, grey);
      mW = L(0xffffff, 0.1f); mO = L(0xffb347, 0.1f); mR = L(0xff4d4d, 0.1f); mY = Stage.Glow(Stage.Hex(0xffe14a), 1.3f); mDot = L(0xffffff, 0.3f); mPin = L(0xffd43b, 0.3f);
      var la = new List<int>(); var lb = new List<int>(); dot = new Transform[N]; dotR = new Renderer[N]; var net = Stage.Group("net").transform;
      for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { int k = Id(i, j); X0[k] = new Vector3((i - (NX - 1) * 0.5f) * SP, j * SP, 0); bool pin = i == 0 || i == NX - 1 || j == 0 || j == NY - 1; W[k] = pin ? 0 : 1f / MP;
        per[k] = !pin ? 0 : i == 0 ? j / 46f : j == NY - 1 ? (9 + i) / 46f : i == NX - 1 ? (23 + (NY - 1 - j)) / 46f : (32 + (NX - 1 - i)) / 46f;
        var g = Stage.Ball(X0[k], 0.075f, mDot, net); dot[k] = g.transform; dotR[k] = g.GetComponent<Renderer>(); if (i + 1 < NX) { la.Add(k); lb.Add(k + 1); } if (j + 1 < NY) { la.Add(k); lb.Add(k + NX); } }
      ca = la.ToArray(); cb = lb.ToArray(); lam = new float[ca.Length]; rodS = new float[ca.Length]; rod = new GameObject[ca.Length]; rodR = new Renderer[ca.Length];
      for (int c = 0; c < ca.Length; c++) { rod[c] = Stage.Rod(X0[ca[c]], X0[cb[c]], 0.024f, mW, net); rodR[c] = rod[c].GetComponent<Renderer>(); if (ca[c] == Id(9, 6) && cb[c] == Id(10, 6)) HI = c; }
      for (int k = 0; k < N; k++) { var d = new Vector2(X0[k].x - HOLD.x, X0[k].y - HOLD.y); held[k] = W[k] > 0 && d.magnitude < R + PR; }
      var bm = L(0xff8c3a, 0.4f); ball = Stage.Ball(Vector3.zero, R, bm).transform; ball2 = Stage.Ball(Vector3.zero, R, bm).transform; var am = Stage.Glow(Stage.Hex(0x4fe3c1), 1.4f); for (int i = 0; i < 4; i++) { arr[i] = Stage.Arrow(am); arr[i].root.SetActive(false); }
      ResetNet(); Launch(); for (int f = 0; f < 110; f++) Step(A_BASE, 0, 0, f); baseDepth = maxZ; ResetNet(); curShot = ""; ball.gameObject.SetActive(false); ball2.gameObject.SetActive(false);
    }
    void ResetNet() { for (int k = 0; k < N; k++) { X[k] = X0[k]; V[k] = Vector3.zero; } maxZ = 0; contactF = -1; ballOn = false; dOn = false; launched = false; bc = START; bv = Vector3.zero; }
    void Launch() { if (ballOn) { dOn = true; dPos = bc; dVel = bv; } launched = true; maxZ = 0; contactF = -1; ballOn = true; bc = START; float T = (-START.z - (R + PR)) / 9f; bv = new Vector3(0, (1.62f - R) / T + 0.5f * 9.8f * T, 9f); }
    // one frame: four small steps; each predicts positions, then pulls the strings and pushes dots off the ball six times
    void Step(float alpha, float wind, float time, int frame) {
      const int SUB = 4, IT = 6; float dt = 1f / 60 / SUB, at = alpha / (dt * dt), wb = 1f / MB;
      for (int s = 0; s < SUB; s++) {
        for (int k = 0; k < N; k++) { if (W[k] > 0) { V[k].y += -9.8f * 0.35f * dt; if (wind > 0) V[k].z += wind * Mathf.Sin(6.9f * (time + s * dt) + X0[k].x * 0.9f) * dt; V[k] *= 1 - 2.6f * dt; } P[k] = X[k] + V[k] * dt; }
        Vector3 bp = bc; if (ballOn) { bv.y += -9.8f * dt; bp = bc + bv * dt; }
        for (int c = 0; c < lam.Length; c++) lam[c] = 0;
        for (int it = 0; it < IT; it++) {
          for (int c = 0; c < ca.Length; c++) { int a = ca[c], b = cb[c]; float w = W[a] + W[b]; if (w == 0) continue; var d = P[a] - P[b]; float len = d.magnitude; if (len < 1e-7f) continue; float dl = (-(len - SP) - at * lam[c]) / (w + at); lam[c] += dl; var n = d / len; P[a] += W[a] * dl * n; P[b] -= W[b] * dl * n; }
          if (ballOn) { for (int k = 0; k < N; k++) { if (W[k] == 0) continue; var d = P[k] - bp; float len = d.magnitude, pen = len - (R + PR); if (pen < 0 && len > 1e-7f) { if (contactF < 0) contactF = frame; float ws = W[k] + wb; var n = d / len; P[k] -= pen * W[k] / ws * n; bp += pen * wb / ws * n; } } if (bp.y < R) bp.y = R; }
        }
        for (int k = 0; k < N; k++) { V[k] = (P[k] - X[k]) / dt; X[k] = P[k]; }
        if (ballOn) { var nv = (bp - bc) / dt; if (bp.y <= R + 1e-6f && nv.y < 0) { nv.y = -nv.y * 0.45f; nv.x *= 0.8f; nv.z *= 0.8f; } if (bp.y <= R + 1e-3f) { nv.x *= 1 - 2.5f * dt; nv.z *= 1 - 2.5f * dt; } bv = nv; bc = bp; }
      }
      float mz = 0; for (int k = 0; k < N; k++) mz = Mathf.Max(mz, X[k].z); maxZ = Mathf.Max(maxZ, mz);
    }
    // release: start from the end of the previous shot, with the ball held in the net after the same number of correction passes
    void Sim(string shot, int f, float alpha, int launchF, float wind, int windF, bool release = false) {
      if (shot != curShot || f < curF) { ResetNet(); curShot = shot; curF = 0; if (release) { Push(X, HOLD); for (int q = 0; q < PMAX; q++) Pass(X); ballOn = true; bc = HOLD; } }
      // every catch starts from the same flat, resting net, so that the depths can be compared: before the launch the net is either left alone or eased back to rest
      while (curF < f) { if (curF == launchF) { for (int k = 0; k < N; k++) { X[k] = X0[k]; V[k] = Vector3.zero; } Launch(); }
        if (launchF < 0 || release || launched) Step(alpha, windF >= 0 && curF >= windF ? wind : 0, curF / 60f, curF);
        if (release && !launched && curF >= launchF - 14) for (int k = 0; k < N; k++) { X[k] = Vector3.Lerp(X[k], X0[k], 0.3f); V[k] *= 0.5f; }
        if (dOn) { const float dt = 1f / 60; dVel.y -= 9.8f * dt; dPos += dVel * dt; if (dPos.y <= R) { dPos.y = R; if (dVel.y < 0) dVel.y = -dVel.y * 0.45f; dVel.x *= 1 - 2.5f * dt; dVel.z *= 1 - 2.5f * dt; } } curF++; }
    }
    // the dots that the ball touches sit on its front surface; nothing else has moved yet
    void Push(Vector3[] A, Vector3 c) { float rc = R + PR; for (int k = 0; k < N; k++) { A[k] = X0[k]; if (W[k] == 0) continue; float d = new Vector2(X0[k].x - c.x, X0[k].y - c.y).magnitude; if (d < rc) A[k].z = Mathf.Max(0, c.z + Mathf.Sqrt(rc * rc - d * d)); } }
    // one pass over every string: each string that is off its rest length moves its two ends towards that length (touched dots stay on the ball)
    void Pass(Vector3[] A) {
      for (int k = 0; k < N; k++) { dP[k] = Vector3.zero; cnt[k] = 0; }
      for (int c = 0; c < ca.Length; c++) { int a = ca[c], b = cb[c]; float wa = held[a] ? 0 : W[a], wbb = held[b] ? 0 : W[b], w = wa + wbb; if (w == 0) continue; var d = A[a] - A[b]; float len = d.magnitude, e = len - SP; if (Mathf.Abs(e) < 1e-4f) continue; var n = d / len; if (wa > 0) { dP[a] -= wa / w * e * n; cnt[a]++; } if (wbb > 0) { dP[b] += wbb / w * e * n; cnt[b]++; } }
      for (int k = 0; k < N; k++) if (cnt[k] > 0) A[k] += dP[k] / cnt[k];
    }
    void Render() {
      for (int k = 0; k < N; k++) { bool pin = pinOn[k]; dot[k].position = X[k]; dot[k].localScale = Vector3.one * dotS[k] * (pin ? 0.21f : 0.15f); dot[k].gameObject.SetActive(dotS[k] > 0.01f); dotR[k].sharedMaterial = pin ? mPin : mDot; }
      for (int c = 0; c < ca.Length; c++) { if (rodS[c] <= 0.01f) { rod[c].SetActive(false); continue; } var a = X[ca[c]]; var b = X[cb[c]]; float strain = (a - b).magnitude / SP - 1; Stage.SetRod(rod[c], a, b, 0.024f * thick * rodS[c] * (c == hiRod ? 2.4f : 1)); rodR[c].sharedMaterial = c == hiRod ? mY : strain > 0.15f ? mR : strain > 0.04f ? mO : mW; }
      ball.gameObject.SetActive(ballShow); ball.position = bc; ball2.gameObject.SetActive(dShow && dOn); ball2.position = dPos;
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string snd = ""; Vector3 at = AT; float fov = 30; hiRod = -1; ballShow = false; dShow = false; { float e = Stage.Ease((t - 0.15f) / 0.5f); thick = s.name == "D7" ? Mathf.Lerp(1, 0.65f, e) : s.name == "D8" ? Mathf.Lerp(0.65f, 1.6f, e) : 1; }
      for (int k = 0; k < N; k++) { dotS[k] = 1; pinOn[k] = false; } for (int c = 0; c < ca.Length; c++) rodS[c] = 1; foreach (var a in arr) a.root.SetActive(false);
      var zoomAt = new Vector3(0.18f, 1.6f, 0.2f);
      if (s.name == "D1") { curShot = ""; float a = 0.2f * T, b = 0.5f * T, gone = Stage.Ease((t - 0.52f * T) / (0.26f * T)); for (int k = 0; k < N; k++) { X[k] = X0[k]; dotS[k] = Pop((t - (a + (b - a) * (k % NX) / (NX - 1f))) / 0.22f); } for (int c = 0; c < ca.Length; c++) rodS[c] = 1 - gone; if (Cross(t, a)) snd = "knock"; if (Cross(t, 0.52f * T)) snd = "whoosh"; Stage.Val("vGone", gone); }
      if (s.name == "D2") { curShot = ""; for (int k = 0; k < N; k++) X[k] = X0[k]; for (int c = 0; c < ca.Length; c++) rodS[c] = Stage.Ease((t - (0.06f * T + 0.46f * T * (ca[c] % NX) / (NX - 1f))) / 0.25f); if (t > 0.6f * T) hiRod = HI; if (Cross(t, 0.06f * T)) snd = "whoosh"; if (Cross(t, 0.6f * T)) snd = "knock"; Stage.Val("vHi", hiRod >= 0 ? 1 : 0); }
      if (s.name == "D3") { int wf = Mathf.RoundToInt(0.52f * T * 60); Sim("D3", f, A_BASE, -1, 22f, wf); float done = 0; for (int k = 0; k < N; k++) { if (W[k] > 0) continue; float tk = 0.08f * T + 0.3f * T * per[k]; pinOn[k] = t >= tk; if (pinOn[k]) dotS[k] = 0.6f + 0.4f * Pop((t - tk) / 0.2f); done = Mathf.Max(done, t >= tk ? per[k] : 0); } if (Cross(t, 0.08f * T)) snd = "drum"; if (f == wf + 1) snd = "whoosh"; Stage.Val("vPin", done); Stage.Val("vWind", f > wf ? 1 : 0); }
      if (s.name == "D4") { curShot = ""; float t0 = 0.1f * T, t1 = 0.52f * T, e = Mathf.Clamp01((t - t0) / (t1 - t0)), ez = 1 - (1 - e) * (1 - e); bc = new Vector3(HOLD.x, HOLD.y, Mathf.Lerp(-4.2f, HOLD.z, ez)); ballShow = true; Push(X, bc); float tc = t0 + 0.62f * (t1 - t0); if (Cross(t, t0)) snd = "whoosh"; if (Cross(t, tc)) snd = "hit"; Stage.Val("vPush", t > tc + 0.1f ? 1 : 0); fov = Mathf.Lerp(30, 15, Stage.Ease((t - t0) / (t1 - t0))); at = Vector3.Lerp(AT, zoomAt, Stage.Ease((t - t0) / (t1 - t0))); }
      if (s.name == "D5") { curShot = ""; bc = HOLD; ballShow = true; fov = Mathf.Lerp(15, 21, Stage.Ease((t - 0.5f * T) / (0.4f * T))); at = zoomAt; int p = 0; while (p < PMAX && t >= Tp(p + 1, T)) p++; Push(Sa, bc); for (int q = 1; q < p; q++) Pass(Sa); for (int k = 0; k < N; k++) Sb[k] = Sa[k]; if (p > 0) Pass(Sb);
        float fr = p == 0 ? 0 : Stage.Ease((t - Tp(p, T)) / ((Tp(p + 1, T) - Tp(p, T)) * 0.7f)); for (int k = 0; k < N; k++) X[k] = Vector3.Lerp(Sa[k], Sb[k], fr);
        if (p < 2) { int[] pd = { Id(7, 4), Id(8, 5), Id(7, 5), Id(8, 4) }, nb = { Id(6, 4), Id(9, 5), Id(7, 6), Id(8, 3) }; var off = (EYE - zoomAt).normalized * 0.09f; float grow = Stage.Ease((t - 0.03f * T) / 0.3f); for (int i = 0; i < 4; i++) { var A = X[nb[i]]; var B = X[pd[i]]; arr[i].root.SetActive(grow > 0.02f); Stage.SetArrow(arr[i], A + (B - A) * 0.12f + off, A + (B - A) * (0.12f + 0.55f * grow) + off, 0.035f); } }
        for (int q = 1; q <= 3; q++) if (Cross(t, Tp(q, T))) snd = "knock"; Stage.Val("vPass", p); }
      if (s.name == "D6" || s.name == "D7" || s.name == "D8") { bool rel = s.name == "D6"; int lf = Mathf.RoundToInt((rel ? 0.42f : s.name == "D7" ? 0.3f : 0.25f) * T * 60); Sim(s.name, f, rel ? A_BASE : s.name == "D7" ? A_SOFT : A_STIFF, lf, 0, -1, rel); ballShow = rel || launched; dShow = rel;
        if (rel) { float e = Stage.Ease(t / 0.7f); fov = Mathf.Lerp(21, 30, e); at = Vector3.Lerp(zoomAt, AT, e); if (f == 1) snd = "whoosh"; }
        if (f == lf + 1) snd = "whoosh"; if (launched && contactF >= 0 && f == contactF + 1) snd = "hit"; Stage.Val("vMax", launched ? maxZ : 0); Stage.Val("vBase", baseDepth); Stage.Val("vHit", launched && contactF >= 0 && f > contactF + 18 ? 1 : 0); Stage.Val("vL", launched ? 1 : 0); }
      Render(); Stage.Look(EYE, at, fov);
      int deep = 0; for (int k = 0; k < N; k++) if (X[k].z > X[deep].z) deep = k;
      Mk("mBall", bc + Vector3.up * (R + 0.2f)); Mk("mDeep", X[deep]); Mk("mStr", (X[ca[HI]] + X[cb[HI]]) * 0.5f); Mk("mPin", X[Id(7, NY - 1)]); Mk("mFree", X[Id(4, 5)]); Mk("mHot", (X[Id(6, 4)] + X[Id(7, 4)]) * 0.5f); Mk("mDot", X[Id(10, 6)]);
      foreach (var m in pend) Stage.Mark(m.Key, m.Value); pend.Clear(); Stage.Txt("snd", snd);
    }
  }
}
