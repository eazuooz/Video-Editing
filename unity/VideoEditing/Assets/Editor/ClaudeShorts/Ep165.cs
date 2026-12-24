using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 165: one arm as a hollow tube of points with bones inside, moved by the standard blend (linear blend skinning): every point is moved
  // by each bone it listens to and the results are mixed by its weights. This code does that mixing for every point on every frame, so the
  // gap of one-bone-per-point binding, the smooth bend of shared weights, the spike of a wrongly weighted patch, the pinched wrist under a
  // twist and its recovery when helper bones take a share of the twist are all results of the same formula, not drawn shapes.
  // The arm's shape, the width of the shared zone, the wrong patch and the helper bones' shares are our own choices.
  public class Ep165 : IEpisode {
    const int M = 28, KE = 22, NB = 34, OUT = 7, FRONT = 14; const float L1 = 2f, L2 = 2f, LH = 0.95f;
    static readonly Vector3 P0 = new Vector3(-2.4f, 2.2f, 0), E = new Vector3(L1, 0, 0);
    int rings, W; float[] rx; int[] piece; Vector3[] bp, bn, vp, vn; float[] patch; Color[] vc; Mesh mesh; Material skin; Transform root;
    GameObject[] bone = new GameObject[3], joint = new GameObject[4], helper = new GameObject[3]; Color cA, cB, cH; int badRing;
    static void Radius(float x, out float ry, out float rz) {
      if (x <= L1) { float h = x / L1; ry = rz = Mathf.Lerp(0.5f, 0.42f, h) + 0.05f * Mathf.Sin(Mathf.PI * h); return; }
      if (x <= L1 + L2) { float h = (x - L1) / L2; ry = rz = Mathf.Lerp(0.42f, 0.29f, h) + 0.035f * Mathf.Sin(Mathf.PI * Mathf.Min(1, h * 1.6f)); return; }
      float g = (x - L1 - L2) / LH; float k = g < 0.55f ? 1 : Mathf.Sqrt(Mathf.Max(0.004f, 1 - Mathf.Pow((g - 0.55f) / 0.45f, 2)));
      ry = Mathf.Lerp(0.29f, 0.42f, Stage.Ease(g / 0.4f)) * k; rz = Mathf.Lerp(0.29f, 0.16f, Stage.Ease(g / 0.3f)) * k;
    }
    public void Build() {
      root = Stage.Group("arm").transform; root.position = P0;
      Material shirt = Stage.Lit(Stage.Hex(0x46536e), 0.2f), skinLit = Stage.Lit(Stage.Hex(0xf2b58a), 0.2f);
      Stage.Prim(PrimitiveType.Capsule, P0 + new Vector3(-0.85f, -1.75f, 0), new Vector3(1.7f, 1.75f, 1.15f), shirt);
      Stage.Ball(P0 + new Vector3(-0.95f, 0.95f, 0), 0.58f, skinLit); Stage.Ball(P0, 0.6f, shirt);
      rings = KE + 1 + NB; W = M + 1; rx = new float[rings]; piece = new int[rings];
      for (int i = 0; i <= KE; i++) { rx[i] = L1 * i / KE; piece[i] = 0; }
      for (int i = 0; i < NB; i++) { rx[KE + 1 + i] = L1 + (L2 + LH) * i / (NB - 1); piece[KE + 1 + i] = 1; }
      int nv = rings * W; bp = new Vector3[nv]; bn = new Vector3[nv]; vp = new Vector3[nv]; vn = new Vector3[nv]; patch = new float[nv]; vc = new Color[nv]; var uv = new Vector2[nv];
      badRing = 0;
      for (int r = 0; r < rings; r++) {
        if (Mathf.Abs(rx[r] - 1.05f) < Mathf.Abs(rx[badRing] - 1.05f)) badRing = r;
        for (int j = 0; j <= M; j++) {
          float a = Mathf.PI / 2 + 2 * Mathf.PI * j / M; Radius(rx[r], out float ry, out float rz); int v = r * W + j;
          bp[v] = new Vector3(rx[r], ry * Mathf.Cos(a), rz * Mathf.Sin(a)); uv[v] = new Vector2(r <= KE ? r : r - 1, j);
          int jj = j % M; patch[v] = rx[r] > 0.75f && rx[r] < 1.35f && jj >= 10 && jj <= 18 ? 1 : 0;
        }
      }
      for (int r = 0; r < rings; r++) for (int j = 0; j <= M; j++) {
        int v = r * W + j; int r0 = r == KE + 1 ? KE - 1 : Mathf.Max(r - 1, 0), r1 = r == KE ? KE + 2 : Mathf.Min(r + 1, rings - 1);
        Vector3 tu = bp[r1 * W + j] - bp[r0 * W + j], tv = bp[r * W + (j + 1) % M] - bp[r * W + (j + M - 1) % M];
        Vector3 nrm = Vector3.Cross(tv, tu); var radial = new Vector3(0, bp[v].y, bp[v].z); if (Vector3.Dot(nrm, radial) < 0) nrm = -nrm; bn[v] = nrm.sqrMagnitude > 1e-12f ? nrm.normalized : Vector3.right;
      }
      var tri = new List<int>();
      for (int r = 0; r < rings - 1; r++) { if (piece[r] != piece[r + 1]) continue; for (int j = 0; j < M; j++) { int a0 = r * W + j, a1 = a0 + 1, b0 = a0 + W, b1 = b0 + 1; tri.Add(a0); tri.Add(a1); tri.Add(b0); tri.Add(a1); tri.Add(b1); tri.Add(b0); } }
      mesh = new Mesh(); mesh.MarkDynamic(); mesh.vertices = bp; mesh.normals = bn; mesh.uv = uv; mesh.colors = vc; mesh.SetTriangles(tri, 0); mesh.bounds = new Bounds(new Vector3(2, 0, 0), Vector3.one * 30);
      cA = Stage.Hex(0x4fb8ff).linear; cB = Stage.Hex(0xffab3a).linear; cH = Stage.Hex(0x79e3ce).linear;
      skin = Stage.Shaded("ClaudeShorts/Skin"); skin.SetColor("_SkinBase", Stage.Hex(0xf2b58a).linear); skin.SetColor("_SkinInside", Stage.Hex(0x401c1c).linear); skin.SetVector("_SkinCount", new Vector4(0.5f, 0.5f, 0, 0));
      Stage.MeshObj(mesh, skin, root, "skin");
      Material bm = Stage.Flat(Stage.Hex(0xfff3c4), true), jm = Stage.Flat(Stage.Hex(0xffd23a), true), hm = Stage.Flat(Stage.Hex(0xff7a6b), true);
      for (int i = 0; i < 3; i++) bone[i] = Stage.MeshObj(Stage.Cone(), bm, null, "bone");
      for (int i = 0; i < 4; i++) joint[i] = Stage.Ball(Vector3.zero, 0.5f, jm);
      for (int i = 0; i < 3; i++) helper[i] = Stage.Ball(Vector3.zero, 0.5f, hm);
    }
    static void SetCone(GameObject g, Vector3 a, Vector3 b, float r) { var d = b - a; float len = d.magnitude; g.SetActive(r > 0.002f && len > 1e-4f); if (!g.activeSelf) return; g.transform.position = a; g.transform.rotation = Quaternion.FromToRotation(Vector3.up, d / len); g.transform.localScale = new Vector3(r, len, r); }
    static void SetBall(GameObject g, Vector3 p, float r) { g.SetActive(r > 0.002f); if (!g.activeSelf) return; g.transform.position = p; g.transform.localScale = Vector3.one * 2 * r; }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name;
      float shoulder = -22, skinBend = 0, boneBend = 0, blend = 0.7f, bad = 0, twist = 0, spread = 0, mix = 0, grid = 0.5f, bones = 1, helpers = 0; string snd = "";
      Vector3 at = new Vector3(-0.3f, 2.15f, 0), from = new Vector3(-0.3f, 2.15f, -10.3f); float fov = 34;
      switch (n) {
        case "D1": { bones = 0; grid = 1; float ang = 16 * Mathf.Sin(t * 0.9f); from = at + Quaternion.Euler(6, ang, 0) * new Vector3(0, 0, -10.3f); break; }
        case "D2": { bones = Stage.Ease(Stage.Seg(t, 0.2f, 0.7f)); float k = Stage.Seg(t, 0.4f * T, 0.4f * T + 1.1f); boneBend = 80 * Stage.Ease(k); if (bones > 0.05f && bones < 0.3f) snd = "knock"; if (k > 0.03f && k < 0.12f) snd = "whoosh"; break; }
        case "D3": { blend = 0; float k = Stage.Seg(t, 0.22f * T, 0.22f * T + 1.3f); skinBend = boneBend = 90 * Stage.Ease(k); float o = Stage.Ease(Stage.Seg(t, 0.22f * T + 0.9f, 0.22f * T + 1.9f)); from = at + Quaternion.Euler(-14 * o, -34 * o, 0) * new Vector3(0, 0, -10.3f); if (k > 0.03f && k < 0.1f) snd = "whoosh"; if (k > 0.55f && k < 0.62f) snd = "knock"; break; }
        case "D4": { skinBend = boneBend = 90; float k = Stage.Seg(t, 0.15f * T, 0.15f * T + 1.3f); blend = 0.7f * Stage.Ease(k); mix = Stage.Ease(Stage.Seg(t, 0.58f * T, 0.58f * T + 0.5f)); float o = 1 - Stage.Ease(Stage.Seg(t, 0.15f * T + 1.0f, 0.15f * T + 1.9f)); from = at + Quaternion.Euler(-14 * o, -34 * o, 0) * new Vector3(0, 0, -10.3f); if (k > 0.03f && k < 0.1f) snd = "whoosh"; if (mix > 0.05f && mix < 0.3f) snd = "knock"; break; }
        case "D5": { mix = 1; bad = 1; float k = Stage.Seg(t, 0.3f * T, 0.3f * T + 1.3f); skinBend = boneBend = 12 + 78 * Stage.Ease(k); if (k > 0.03f && k < 0.1f) snd = "whoosh"; if (k > 0.5f && k < 0.57f) snd = "knock"; break; }
        case "D6": { grid = 1; skinBend = boneBend = 20; float k = Stage.Seg(t, 0.22f * T, 0.22f * T + 1.6f); twist = 170 * Stage.Ease(k); at = new Vector3(0.95f, 1.5f, 0); from = new Vector3(0.95f, 1.62f, -7.0f); if (k > 0.03f && k < 0.1f) snd = "whoosh"; break; }
        case "D7": { grid = 1; skinBend = boneBend = 20; twist = 170; float k = Stage.Seg(t, 0.25f * T, 0.25f * T + 1.5f); spread = Stage.Ease(k); helpers = Stage.Ease(Stage.Seg(t, 0.1f * T, 0.1f * T + 0.4f)); at = new Vector3(0.95f, 1.5f, 0); from = new Vector3(0.95f, 1.62f, -7.0f); if (helpers > 0.05f && helpers < 0.3f) snd = "knock"; if (k > 0.03f && k < 0.1f) snd = "whoosh"; break; }
      }
      Stage.Look(from, at, fov);
      Matrix4x4 MA = Matrix4x4.Rotate(Quaternion.Euler(0, 0, shoulder));
      Matrix4x4 Bend(float deg) { return MA * Matrix4x4.Translate(E) * Matrix4x4.Rotate(Quaternion.Euler(0, 0, deg)) * Matrix4x4.Translate(-E); }
      Matrix4x4 MBs = Bend(skinBend); var MC = new Matrix4x4[5];
      for (int k = 0; k < 5; k++) MC[k] = MBs * Matrix4x4.Rotate(Quaternion.Euler(twist * (k == 4 ? 1 : spread * k / 4f), 0, 0));
      for (int r = 0; r < rings; r++) {
        float x = rx[r]; float wB0 = blend <= 0.001f ? piece[r] : Stage.Ease(Mathf.InverseLerp(L1 - blend, L1 + blend, x));
        float uu = Mathf.Clamp((x - L1) / (L2 / 4), 0, 4); int ci = Mathf.Min(3, (int)uu); float cf = uu - ci;
        for (int j = 0; j <= M; j++) {
          int v = r * W + j; float wB = Mathf.Lerp(wB0, 1, bad * patch[v]); Vector3 p = bp[v], nn = bn[v];
          Vector3 q = (1 - cf) * MC[ci].MultiplyPoint3x4(p) + cf * MC[ci + 1].MultiplyPoint3x4(p), qn = (1 - cf) * MC[ci].MultiplyVector(nn) + cf * MC[ci + 1].MultiplyVector(nn);
          vp[v] = (1 - wB) * MA.MultiplyPoint3x4(p) + wB * q; Vector3 n2 = (1 - wB) * MA.MultiplyVector(nn) + wB * qn; vn[v] = n2.sqrMagnitude > 1e-10f ? n2.normalized : nn;
          float wH = wB * (ci == 3 ? cf : 0); Color c = cA * (1 - wB) + cB * (wB - wH) + cH * wH; c.a = 1; vc[v] = c;
        }
      }
      mesh.vertices = vp; mesh.normals = vn; mesh.colors = vc;
      skin.SetFloat("_SkinMix", mix); skin.SetFloat("_SkinGrid", grid); skin.SetColor("_SkinLine", Color.Lerp(Stage.Hex(0x7a4a30).linear, Stage.Hex(0x14233c).linear, mix));
      // how thick the thinnest ring near the wrist still is, compared with the untouched arm
      float thick = 1; int thin = KE + 1;
      for (int r = KE + 1; r < rings; r++) {
        if (rx[r] < 3.2f || rx[r] > 4.05f) continue; Vector3 c = Vector3.zero, c0 = Vector3.zero; for (int j = 0; j < M; j++) { c += vp[r * W + j]; c0 += bp[r * W + j]; }
        c /= M; c0 /= M; float d = 0, d0 = 0; for (int j = 0; j < M; j++) { d += (vp[r * W + j] - c).magnitude; d0 += (bp[r * W + j] - c0).magnitude; }
        if (d / d0 < thick) { thick = d / d0; thin = r; }
      }
      Vector3 wc = Vector3.zero; for (int j = 0; j < M; j++) wc += vp[thin * W + j]; wc /= M;
      Vector3 ga = vp[KE * W + OUT], gb = vp[(KE + 1) * W + OUT]; float gap = (ga - gb).magnitude;
      // bones
      Matrix4x4 MBb = Bend(boneBend); Vector3 jS = root.TransformPoint(Vector3.zero), jE = root.TransformPoint(MA.MultiplyPoint3x4(E)), jW = root.TransformPoint(MBb.MultiplyPoint3x4(new Vector3(L1 + L2, 0, 0))), jT = root.TransformPoint(MBb.MultiplyPoint3x4(new Vector3(L1 + L2 + LH * 0.82f, 0, 0)));
      SetCone(bone[0], jS, jE, 0.17f * bones); SetCone(bone[1], jE, jW, 0.14f * bones); SetCone(bone[2], jW, jT, 0.1f * bones);
      SetBall(joint[0], jS, 0.12f * bones); SetBall(joint[1], jE, 0.12f * bones); SetBall(joint[2], jW, 0.1f * bones); SetBall(joint[3], jT, 0.06f * bones);
      for (int i = 0; i < 3; i++) { Vector3 hp = root.TransformPoint(MBb.MultiplyPoint3x4(new Vector3(L1 + L2 * (i + 1) / 4f, 0, 0))); SetBall(helper[i], hp, 0.095f * helpers); Stage.Mark("mH" + i, hp); }
      Stage.Mark("mS", jS); Stage.Mark("mE", jE); Stage.Mark("mW", jW); Stage.Mark("mA", (jS + jE) / 2); Stage.Mark("mB", (jE + jW) / 2);
      Stage.Mark("mJoint", root.TransformPoint(gb)); Stage.Mark("mGap", root.TransformPoint((ga + gb) / 2)); Stage.Mark("mBad", root.TransformPoint(vp[badRing * W + FRONT])); Stage.Mark("mWrist", root.TransformPoint(wc));
      Stage.Val("bend", skinBend); Stage.Val("boneBend", boneBend); Stage.Val("blend", blend); Stage.Val("gap", gap); Stage.Val("thick", thick * 100); Stage.Val("twist", twist); Stage.Val("spread", spread);
      Stage.Val("mix", mix); Stage.Val("bones", bones); Stage.Val("helpers", helpers); Stage.Val("pts", (rings - 1) * M); Stage.Val("wJ", blend <= 0.001f ? 1 : 0.5f); Stage.Txt("snd", snd);
    }
  }
}
