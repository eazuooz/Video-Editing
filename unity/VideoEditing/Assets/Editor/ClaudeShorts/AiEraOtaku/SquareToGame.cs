// "Make a game with a square that moves with WASD" -> keep asking -> a game. One persistent arena; every request adds one rule or one layer.
// Level 1 square and keys, 2 walls, 3 enemies that chase, 4 attack with hit-stop and knock-back, 5 pixel art, 6 score, hearts, coins, particles and shake.
using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class SquareToGame : IEpisode {
    const float VH = 8.4375f, X0 = -13.5f, X1 = 13.5f, Y0 = -4.6f, Y1 = 7.4f; const int MAXE = 7;
    static Vector2 V(float x, float y) { return new Vector2(x, y); }
    static readonly Vector4[] WALLS = { new Vector4(-6.5f, 3.5f, 1.5f, 1f), new Vector4(5.5f, 4f, 1f, 1.5f), new Vector4(-4.5f, -.4f, 1f, 1f), new Vector4(6.5f, -.9f, 1.5f, .75f) };   // centre, half size
    class En { public Vector2 p, k; public int hp, flash, born; public bool on; public int slip; public Vector2 side; public GameObject g, body, sq, sh; public Material m; }
    class Bit { public Vector2 p, v; public int life, max; public bool coin; public GameObject g; }
    class World {
      public Transform root; public float ox; public Vector2 p, v, face = V(1, 0), key; public int atk = -1, cool, inv, freeze, score, coins, hp = 3, way, wayAge, hit; public float shake; public bool small; uint seed; int nextSpawn;
      public En[] en = new En[MAXE]; public List<Bit> bits = new List<Bit>(); public GameObject sqr, doll, dollSh, sword, arc, hud, sweep, pad; public Pix.Doll d; public GameObject[] gridStrips, artStrips; public GameObject[,] wallSq, wallArt; public GameObject border, borderArt; public GameObject[] keys, hearts; public Material[] keyMat; public Material heartOn, heartOff, white; public TextMesh scoreText, scoreShade; public int[] at = new int[7]; public Texture2D slimeA, slimeB, slimeW; float walked; public string snd; public Vector2 camAt;
      public float Rnd() { seed = seed * 1664525u + 1013904223u; return (seed >> 8) / 16777216f; }
      public void Reset() { p = V(-9, 1); v = Vector2.zero; face = V(1, 0); atk = -1; cool = 0; inv = 0; freeze = 0; score = 0; coins = 0; hp = 3; way = 0; wayAge = 0; hit = 0; shake = 0; seed = 7; nextSpawn = 0; walked = 0; foreach (var e in en) e.on = false; foreach (var b in bits) b.life = 0; for (int i = 0; i < 7; i++) at[i] = -1; camAt = Vector2.zero; }
      bool Solid(int lv, Vector2 q, float r) { if (lv < 2) return false; foreach (var w in WALLS) if (Mathf.Abs(q.x - w.x) < w.z + r && Mathf.Abs(q.y - w.y) < w.w + r) return true; return false; }
      Vector2 Move(int lv, Vector2 a, Vector2 d, float r) {
        float bx = small ? 6.2f : X1 - 1, by0 = small ? -3.6f : Y0 + 1, by1 = small ? 5.4f : Y1 - 1; if (lv < 2 && !small) { bx = X1 - .6f; }
        var q = a + V(d.x, 0); q.x = Mathf.Clamp(q.x, -bx + r, bx - r); if (Solid(lv, q, r)) q.x = a.x; var s = q + V(0, d.y); s.y = Mathf.Clamp(s.y, by0 + r, by1 - r); if (Solid(lv, s, r)) s.y = q.y; return s;
      }
      Vector2 Around(Vector2 q, Vector2 goal) { foreach (var w in WALLS) if (Mathf.Abs(q.x - w.x) < w.z + .7f && Mathf.Abs(q.y - w.y) < w.w + .7f) { bool beside = Mathf.Abs(q.x - w.x) > w.z + .2f; if (beside) return V(0, (goal.y >= q.y) == (goal.y >= w.y) || Mathf.Abs(goal.y - w.y) > w.w ? Mathf.Sign(goal.y - w.y) : Mathf.Sign(q.y - w.y)); return V(Mathf.Abs(goal.x - w.x) > w.z ? Mathf.Sign(goal.x - w.x) : Mathf.Sign(q.x - w.x + .01f), 0); } return (goal - q).normalized; }
      int slip; Vector2 slipDir;
      static Vector2 Keys(Vector2 d) { if (d.magnitude < .05f) return Vector2.zero; d.Normalize(); return V(Mathf.Abs(d.x) > .38f ? Mathf.Sign(d.x) : 0, Mathf.Abs(d.y) > .38f ? Mathf.Sign(d.y) : 0); }
      static readonly Vector2[] PATH = { V(-3, 1), V(-3, 5), V(3, 5), V(3, 0), V(9, 0), V(9, 5.4f), V(0, 5.4f), V(0, -2.6f), V(-9, -2.6f), V(-9, 5) };
      static readonly Vector2[] BUMP = { V(-1.6f, 3.5f), V(-9, 3.5f), V(-1.6f, -.4f), V(-9, -.4f), V(3, 1), V(9, 4), V(3, 4), V(9, -.9f) };
      static readonly Vector2[] LITTLE = { V(4, 0), V(4, 4), V(-4, 4), V(-4, -2), V(2, -2), V(0, 3) };
      public void Step(int lv, int f) {
        snd = null; for (int i = 1; i <= lv; i++) if (at[i] == -1) at[i] = f; if (freeze > 0) { freeze--; return; }
        if (hit > 0) hit--; shake *= .86f; if (inv > 0) inv--; if (cool > 0) cool--;
        // ---- who is near
        En near = null; float nd = 99; foreach (var e in en) if (e.on) { float dd = (e.p - p).magnitude; if (dd < nd) { nd = dd; near = e; } }
        Vector2 want = Vector2.zero;
        if (lv < 3) { var path = small ? LITTLE : lv == 2 ? BUMP : PATH; var g = path[way % path.Length]; wayAge++; if ((g - p).magnitude < .5f || wayAge > 62) { way++; wayAge = 0; } want = g - p; }
        else if (lv == 3 || (near != null && cool > 8 && nd < 1.9f)) { if (near != null) { foreach (var e in en) if (e.on) { var r = p - e.p; want += r.normalized * (3.2f / Mathf.Max(.6f, r.magnitude)); } want += (V(0, 1.6f) - p) * .32f; } }
        else if (near != null) { want = nd > 1.45f ? near.p - p : Vector2.zero; }
        else want = V(0, 1.4f) - p;
        if (slip > 0) { slip--; want = slipDir; } key = atk >= 0 && atk < 12 ? Vector2.zero : Keys(want); float sp = lv >= 4 ? 6.2f : 5.4f; v = Vector2.Lerp(v, key.normalized * (key.sqrMagnitude > 0 ? sp : 0), .22f); var old = p; p = Move(lv, p, v / 60, .45f); walked += (p - old).magnitude; if (lv >= 3 && slip == 0 && key.sqrMagnitude > 0 && atk < 0 && v.magnitude > 2 && (p - old).magnitude < v.magnitude / 60 * .4f) { slip = 24; slipDir = near != null ? Around(p, near.p) : V(0, 1); }
        if (lv >= 4 && near != null && nd < 2.4f && atk < 0) face = (near.p - p).normalized; else if (key.sqrMagnitude > 0 && atk < 0) face = key.normalized;
        // ---- attack
        if (lv >= 4 && atk < 0 && cool == 0 && near != null && nd < 1.95f && near.born > 20) { atk = 0; cool = 26; snd = "whoosh"; }
        if (atk >= 0) {
          atk++; if (atk == 6) { bool any = false; foreach (var e in en) if (e.on && (e.p - p).magnitude < 2.35f && Vector2.Dot((e.p - p).normalized, face) > .25f) {
                e.hp--; e.flash = 9; e.k = (e.p - p).normalized * 13f; any = true; score += 10; if (lv >= 6) for (int i = 0; i < 9; i++) Emit(e.p, 7f, 22, false);
                if (e.hp <= 0) { e.on = false; score += 50; for (int i = 0; i < (lv >= 6 ? 14 : 0); i++) Emit(e.p, 9f, 30, false); if (lv >= 6) for (int i = 0; i < 2; i++) Emit(e.p, 4f, 150, true); } }
            if (any) { freeze = 5; snd = "hit"; hit = 10; if (lv >= 6) shake = .34f; } }
          if (atk > 15) atk = -1; }
        // ---- enemies
        int want_n = lv < 3 ? 0 : lv < 6 ? 3 : 5, alive = 0; foreach (var e in en) if (e.on) alive++;
        if (alive < want_n && --nextSpawn <= 0) { foreach (var e in en) if (!e.on) { float s = Rnd(); int side = (int)(Rnd() * 4); e.p = side == 0 ? V(X0 + 1.7f, Mathf.Lerp(Y0 + 2, Y1 - 2, s)) : side == 1 ? V(X1 - 1.7f, Mathf.Lerp(Y0 + 2, Y1 - 2, s)) : side == 2 ? V(Mathf.Lerp(-10, 10, s), Y1 - 1.7f) : V(Mathf.Lerp(-10, 10, s), Y0 + 1.7f); if ((e.p - p).magnitude < 5) e.p.x = p.x > 0 ? X0 + 1.7f : X1 - 1.7f; e.on = true; e.hp = 2; e.k = Vector2.zero; e.flash = 0; e.born = 0; break; } nextSpawn = lv >= 6 ? 14 : 20; }
        foreach (var e in en) if (e.on) {
            e.born++; if (e.flash > 0) e.flash--; var to = (p - e.p).normalized * (lv == 3 ? 3.1f : lv >= 6 ? 3.0f : 2.5f); foreach (var o in en) if (o.on && o != e) { var r = e.p - o.p; if (r.magnitude < 1.5f) to += r.normalized * 2.2f; }
            if (e.born < 18) to = Vector2.zero; if (e.slip > 0) { e.slip--; to = e.side * 2.8f; } var was = e.p; e.p = Move(lv, e.p, (to + e.k) / 60, .42f); if (e.slip == 0 && to.magnitude > 1 && e.k.magnitude < 1 && (e.p - was).magnitude < to.magnitude / 60 * .45f) { e.slip = 34; e.side = Around(e.p, p); } e.k *= .84f;
            if (e.born > 20 && inv == 0 && (e.p - p).magnitude < .88f) { v += (p - e.p).normalized * 13f; inv = 54; snd = "knock"; hp = hp > 1 ? hp - 1 : 3; e.k = (e.p - p).normalized * 5; } }
        foreach (var b in bits) if (b.life > 0) { b.life--; b.p += b.v / 60; b.v *= b.coin ? .90f : .92f; if (b.coin && b.life < 125) { var r = p - b.p; if (r.magnitude < 3.4f) b.v += r.normalized * 1.6f; if (r.magnitude < .7f) { b.life = 0; coins++; score += 5; snd = snd ?? "soft"; } } }
      }
      void Emit(Vector2 q, float sp, int life, bool coin) { foreach (var b in bits) if (b.life <= 0 && b.coin == coin) { float a = Rnd() * 6.283f, s = sp * (.35f + .65f * Rnd()); b.p = q; b.v = V(Mathf.Cos(a), Mathf.Sin(a)) * s; b.life = b.max = life; return; } }
      public void Draw(int lv, int f) {
        Func<float, float, float, Vector3> P3 = (x, y, z) => new Vector3(x, y, z); float age5 = at[5] == -1 ? -1 : f - at[5], wipe = age5 < 0 ? -99 : Mathf.Lerp(X0 - 1.5f, X1 + 1.5f, Stage.Ease(age5 / 40f)); bool done = age5 > 40; Func<float, bool> art = x => x < wipe;
        for (int i = 0; i < gridStrips.Length; i++) { float x = -15 + i + .5f; artStrips[i].SetActive(art(x)); gridStrips[i].SetActive(!art(x)); }
        sweep.SetActive(age5 >= 0 && !done); sweep.transform.localPosition = P3(wipe, 1.4f, -4);
        float pop2 = at[2] == -1 ? 0 : Stage.Ease((f - at[2]) / 14f), over = at[2] == -1 ? 1 : 1 + .16f * Mathf.Sin(Mathf.Clamp01((f - at[2]) / 22f) * Mathf.PI); border.SetActive(at[2] != -1 && !done); border.transform.localScale = Vector3.one; borderArt.SetActive(done);
        for (int i = 0; i < WALLS.Length; i++) { bool a = art(WALLS[i].x); wallSq[i, 0].SetActive(at[2] != -1 && !a); wallArt[i, 0].SetActive(at[2] != -1 && a); wallSq[i, 0].transform.localScale = new Vector3(WALLS[i].z * 2 * pop2 * over, WALLS[i].w * 2 * pop2 * over, 1); }
        // player
        bool pa = art(p.x), blink = inv > 0 && inv / 5 % 2 == 1; float sq = atk >= 0 && atk < 6 ? 1.12f : 1; sqr.SetActive(!pa && !blink); sqr.transform.localPosition = P3(p.x, p.y, -1); sqr.transform.localScale = P3(sq, 2 - sq, 1);
        d.g.SetActive(pa && !blink); dollSh.SetActive(pa); if (pa) { bool side = Mathf.Abs(face.x) > .5f; int st = (int)(walked * 2.2f) % 2; var pic = side ? d.side[key.sqrMagnitude > 0 ? st : 0] : d.front[0]; if (d.m.GetTexture("_BaseMap") != pic) d.m.SetTexture("_BaseMap", pic); d.g.transform.localScale = new Vector3(face.x < 0 && side ? -1 : 1, 1.5f, 1); d.g.transform.localPosition = P3(p.x, p.y + .2f + (key.sqrMagnitude > 0 && st == 1 ? .06f : 0), -1.2f); dollSh.transform.localPosition = P3(p.x, p.y - .52f, -.5f); }
        bool sw = atk >= 0 && atk < 14; sword.SetActive(sw && lv >= 4); arc.SetActive(sw && atk >= 3 && atk < 12); float fa = Mathf.Atan2(face.y, face.x) * Mathf.Rad2Deg, sweepA = Mathf.Lerp(95, -95, Stage.Ease(atk / 11f));
        if (sw) { sword.transform.localPosition = P3(p.x, p.y, -1.5f); sword.transform.localRotation = Quaternion.Euler(0, 0, fa + sweepA); arc.transform.localPosition = P3(p.x, p.y, -1.4f); arc.transform.localRotation = Quaternion.Euler(0, 0, fa); }
        foreach (var e in en) {
          e.g.SetActive(e.on); if (!e.on) continue; bool a = art(e.p.x); float pop = Stage.Ease(e.born / 14f), wob = Mathf.Sin(e.born * .22f) * .08f; e.g.transform.localPosition = P3(e.p.x, e.p.y, -.9f); e.sq.SetActive(!a); e.body.SetActive(a); e.sh.SetActive(a);
          e.sq.transform.localScale = P3(pop * .9f, pop * .9f, 1); e.sq.GetComponent<MeshRenderer>().sharedMaterial = e.flash > 3 ? white : redSq; e.body.transform.localScale = P3(1.25f * pop * (1 + wob), .94f * pop * (1 - wob), 1); var tx = e.flash > 3 ? slimeW : wob > 0 ? slimeA : slimeB; if (e.m.GetTexture("_BaseMap") != tx) e.m.SetTexture("_BaseMap", tx); }
        foreach (var b in bits) { b.g.SetActive(b.life > 0); if (b.life > 0) { b.g.transform.localPosition = P3(b.p.x, b.p.y, -2); float k = b.coin ? .5f * (b.life < 12 ? b.life / 12f : 1) : .26f * b.life / b.max; b.g.transform.localScale = P3(b.coin ? k * Mathf.Max(.2f, Mathf.Abs(Mathf.Cos(b.life * .12f))) : k, k, 1); } }
        for (int i = 0; i < 4; i++) { bool on = i == 0 ? key.y > 0 : i == 1 ? key.x < 0 : i == 2 ? key.y < 0 : key.x > 0; keyMat[i].SetColor("_Color", on ? Stage.Hex(0xe8cf83) : Stage.Hex(0x39414f)); }
        hud.SetActive(at[6] != -1); if (at[6] != -1) { scoreText.text = scoreShade.text = "SCORE " + score; for (int i = 0; i < 3; i++) hearts[i].GetComponent<MeshRenderer>().sharedMaterial = i < hp ? heartOn : heartOff; }
      }
      public Material redSq;
    }
    const float W2 = 1920f * .497f / 1080f; World a, b; Camera camB; string shot; int simF;
    static Material Flat(int c, float al = 1) { return WideStage.Flat(c, al); }
    static readonly string[] SLIME = { "................", ".....oooooo.....", "...oogggggGoo...", "..ogwwggggggGo..", ".ogwwgggggggGGo.", ".ogggggggggggGo.", "oggoogggggoogGGo", "oggoogggggoogGGo", "oggggggggggggGGo", "ogggggoooggggGGo", "oGgggggggggggGGo", ".oooooooooooooo." };
    static readonly string[] HEART = { ".oo.oo..", "orrorro.", "orwrrro.", "orrrrro.", ".orrro..", "..oro...", "...o....", "........" };
    static readonly string[] COIN = { "..oooo..", ".oyyyyo.", "oyywyyYo", "oywyyyYo", "oyyyyyYo", "oyyyyYYo", ".oYYYYo.", "..oooo.." };
    static Texture2D Art(string[] r, Func<char, Color> c) { int h = r.Length, w = r[0].Length; return Pix.Tex(w, h, (x, y) => r[h - 1 - y][x] == '.' ? Pix.NONE : c(r[h - 1 - y][x]), true); }
    World Make(string name, float ox, bool small) {
      var w = new World { ox = ox, small = small }; w.root = Stage.Group(name).transform; w.root.position = new Vector3(ox, 0, 0); var R = w.root; w.white = Flat(0xffffff); w.redSq = Flat(0xef5b5b);
      // plain floor with a faint grid / grass
      var gridT = Pix.Tex(16, 16, (x, y) => x == 0 || y == 0 ? Stage.Hex(0x262d3a) : Stage.Hex(0x171c27)); var gm = WideStage.Sprite(gridT); gm.SetTextureScale("_BaseMap", new Vector2(1, 18));
      Func<int, int, Color> grass = (x, y) => { float n = Pix.H(x / 2, y / 2, 3), n2 = Pix.H(x, y, 5); int c = 0x5f9e4e; float k = .93f + .10f * Pix.H(x / 16, y / 16, 9) + (n > .86f ? .07f : 0) - (n2 > .93f ? .12f : 0); if (Pix.H(x / 3, y / 3, 21) > .988f) return Pix.C(n2 > .5f ? 0xf7e7a0 : 0xf0b8d0); return Pix.C(c, k); };
      w.gridStrips = new GameObject[30]; w.artStrips = new GameObject[30];
      for (int i = 0; i < 30; i++) { int ii = i; w.gridStrips[i] = WideStage.Quad("grid", 1, 18, gm, R); w.gridStrips[i].transform.localPosition = new Vector3(-14.5f + i, 0, 5); w.artStrips[i] = WideStage.Quad("grass", 1, 18, WideStage.Sprite(Pix.Tex(16, 288, (x, y) => grass(x + ii * 16, y), true)), R); w.artStrips[i].transform.localPosition = new Vector3(-14.5f + i, 0, 5); }
      // walls: plain blocks / stone
      w.wallSq = new GameObject[4, 1]; w.wallArt = new GameObject[4, 1]; var gray = Flat(0x8b95a7); Func<int, int, int, int, Color> stone = (x, y, W0, H0) => { if (y < 10) return Pix.Brick(x, y, 0x77808f, 3); bool e = x < 1 || x >= W0 - 1 || y >= H0 - 1 || y == 10; return e ? Pix.C(0xcdd3dc) : Pix.C(0xa9b2bf, .94f + .1f * Pix.H(x / 2, y / 2, 8)); };
      for (int i = 0; i < 4; i++) { var q = WALLS[i]; w.wallSq[i, 0] = WideStage.Quad("wall", 1, 1, gray, R); w.wallSq[i, 0].transform.localPosition = new Vector3(q.x, q.y, 1); int W0 = (int)(q.z * 32), H0 = (int)(q.w * 32); w.wallArt[i, 0] = WideStage.Quad("stone", q.z * 2, q.w * 2, WideStage.Sprite(Pix.Tex(W0, H0, (x, y) => stone(x, y, W0, H0), true)), R); w.wallArt[i, 0].transform.localPosition = new Vector3(q.x, q.y, 1); }
      w.border = Stage.Group("border", R); w.borderArt = Stage.Group("hedge", R); var hedge = WideStage.Sprite(Pix.Tex(32, 32, (x, y) => { float n = Pix.H(x / 3, y / 3, 31); return n > .75f ? Pix.C(0x4f8a3d) : n > .3f ? Pix.C(0x3c7131) : Pix.C(0x2d5926); }));
      foreach (var q in new[] { new Vector4(0, Y1, 28, 1), new Vector4(0, Y0, 28, 1), new Vector4(X0, 1.4f, 1, 13), new Vector4(X1, 1.4f, 1, 13) }) { var g = WideStage.Quad("edge", q.z, q.w, gray, w.border.transform); g.transform.localPosition = new Vector3(q.x, q.y, 1); var hm = new Material(hedge); hm.SetTextureScale("_BaseMap", new Vector2(q.z / 2, q.w / 2)); var h = WideStage.Quad("hedge", q.z, q.w, hm, w.borderArt.transform); h.transform.localPosition = new Vector3(q.x, q.y, 1); }
      if (small) { w.border.transform.localPosition = new Vector3(0, 0, 50); }
      // player
      w.sqr = WideStage.Quad("square", 1, 1, w.white, R); w.d = new Pix.Doll { front = new[] { Pix.Person(Pix.FRONT) } }; var stride = (string[])Pix.SIDE.Clone(); for (int i = 0; i < 4; i++) stride[20 + i] = Pix.STRIDE[i]; w.d.side = new[] { Pix.Person(Pix.SIDE), Pix.Person(stride) }; w.d.m = WideStage.Sprite(w.d.front[0]); w.d.g = WideStage.Quad("person", 1, 1.5f, w.d.m, R); w.dollSh = Stage.MeshObj(Stage.Disc(), Flat(0x10240f, .35f), R, "shadow"); w.dollSh.transform.localRotation = Quaternion.Euler(-90, 0, 0); w.dollSh.transform.localScale = new Vector3(.42f, 1, .16f);
      w.sword = Stage.Group("sword", R); var blade = WideStage.Quad("blade", 1.35f, .17f, Flat(0xf5f7fb), w.sword.transform); blade.transform.localPosition = new Vector3(1.15f, 0, 0); var hilt = WideStage.Quad("hilt", .14f, .5f, Flat(0xe8cf83), w.sword.transform); hilt.transform.localPosition = new Vector3(.5f, 0, -.01f);
      var m = new Mesh(); var vv = new List<Vector3>(); var tt = new List<int>(); int N = 26; for (int i = 0; i <= N; i++) { float t = (-88 + 176f * i / N) * Mathf.Deg2Rad, th = .85f * Mathf.Sin(Mathf.PI * i / N); vv.Add(new Vector3(Mathf.Cos(t), Mathf.Sin(t), 0) * 1.95f); vv.Add(new Vector3(Mathf.Cos(t), Mathf.Sin(t), 0) * (1.95f - th)); if (i < N) { int s = i * 2; tt.AddRange(new[] { s, s + 1, s + 2, s + 1, s + 3, s + 2 }); } } m.SetVertices(vv); m.SetTriangles(tt, 0); m.RecalculateBounds(); w.arc = Stage.MeshObj(m, Flat(0xffffff, .55f), R, "arc");
      Func<char, Color> sc = c => c == 'o' ? Stage.Hex(0x3a1030) : c == 'g' ? Stage.Hex(0xe0588a) : c == 'G' ? Stage.Hex(0xb03a70) : Stage.Hex(0xffd6e6); w.slimeA = Art(SLIME, sc); w.slimeB = w.slimeA; w.slimeW = Art(SLIME, c => Color.white);
      for (int i = 0; i < MAXE; i++) { var e = new En(); e.g = Stage.Group("enemy", R); e.sq = WideStage.Quad("red", .9f, .9f, w.redSq, e.g.transform); e.m = WideStage.Sprite(w.slimeA); e.body = WideStage.Quad("slime", 1.25f, .94f, e.m, e.g.transform); e.sh = Stage.MeshObj(Stage.Disc(), Flat(0x10240f, .35f), e.g.transform, "shadow"); e.sh.transform.localRotation = Quaternion.Euler(-90, 0, 0); e.sh.transform.localScale = new Vector3(.55f, 1, .16f); e.sh.transform.localPosition = new Vector3(0, -.44f, .2f); w.en[i] = e; }
      var spark = Flat(0xffe9a8); var coin = WideStage.Sprite(Art(COIN, c => c == 'o' ? Stage.Hex(0x7a4a12) : c == 'y' ? Stage.Hex(0xffcf4a) : c == 'Y' ? Stage.Hex(0xe0a020) : Color.white)); for (int i = 0; i < 90; i++) { var q = new Bit { coin = i >= 66 }; q.g = WideStage.Quad(q.coin ? "coin" : "spark", .25f, .25f, q.coin ? coin : spark, R); w.bits.Add(q); }
      w.sweep = WideStage.Quad("sweep", .22f, 18, Flat(0xfff4c8, .85f), R);
      // key caps, bottom left; score and hearts, top right
      w.pad = Stage.Group("keys", R); w.keys = new GameObject[4]; w.keyMat = new Material[4]; string cap = "WASD"; Vector2[] kp = { V(-12.35f, -2.15f), V(-13.45f, -3.25f), V(-12.35f, -3.25f), V(-11.25f, -3.25f) }; if (small) for (int i = 0; i < 4; i++) kp[i] += V(7.4f, 0);
      for (int i = 0; i < 4; i++) { w.keyMat[i] = Flat(0x39414f); w.keys[i] = WideStage.Quad("key", 1, 1, w.keyMat[i], R); w.keys[i].transform.SetParent(w.pad.transform, false); w.keys[i].transform.localPosition = new Vector3(kp[i].x, kp[i].y, -5); var t = WideStage.Label(cap[i].ToString(), .62f, Color.white, w.pad.transform); t.transform.localPosition = new Vector3(kp[i].x, kp[i].y, -5.2f); }
      w.hud = Stage.Group("hud", R); Func<char, Color> hc = c => c == 'o' ? Stage.Hex(0x3a0d18) : c == 'w' ? Color.white : Stage.Hex(0xef4a5a); w.heartOn = WideStage.Sprite(Art(HEART, hc)); w.heartOff = WideStage.Sprite(Art(HEART, c => c == 'o' ? Stage.Hex(0x3a0d18) : Stage.Hex(0x4a4f5e))); w.hearts = new GameObject[3];
      for (int i = 0; i < 3; i++) { w.hearts[i] = WideStage.Quad("heart", .95f, .95f, w.heartOn, w.hud.transform); w.hearts[i].transform.localPosition = new Vector3(i * 1.1f, 0, 0); }
      w.scoreShade = WideStage.Label("SCORE 0", .74f, new Color(0, 0, 0, .75f), w.hud.transform, TextAnchor.MiddleRight); w.scoreText = WideStage.Label("SCORE 0", .74f, Color.white, w.hud.transform, TextAnchor.MiddleRight); w.scoreShade.transform.localPosition = new Vector3(-.95f, -.05f, .01f); w.scoreText.transform.localPosition = new Vector3(-1, 0, 0);
      return w;
    }
    public void Build() { a = Make("Arena", 0, false); b = Make("Arena-one-request", 100, true); camB = Stage.AddCamera(new Rect(0, 0, .497f, 1), Stage.Hex(0x0b0d13)); }
    static int Lv(Shot s, float t) { int n = 1; for (int i = 2; i <= 6; i++) if (t >= s.P("t" + i, 9999)) n = i; return n; }
    public void Frame(Shot s, int f, float u, float t) {
      bool split = s.P("split") > 0; if (shot != s.name || f < simF) { bool keep = s.P("carry") > 0 && f == 0 && shot != null && shot != s.name && !split; if (!keep) { a.Reset(); b.Reset(); if (split) { a.p = V(-3, 1); b.p = V(-4, -2); } for (int i = 0; i < (int)s.P("warm"); i++) { a.Step(Lv(s, 0), i - 100000); b.Step(1, i - 100000); } } else for (int i = 0; i < 7; i++) if (a.at[i] != -1) a.at[i] -= 100000; shot = s.name; simF = -1; }
      int show = (int)(s.P("appear") * 60); while (simF < f) { simF++; if (simF >= show) { a.Step(Lv(s, simF / 60f), simF); b.Step(1, simF); } if (simF == f && a.snd != null && f >= show) WideStage.Snd(a.snd); }
      int lv = Lv(s, t); a.Draw(lv, f); var cam = Stage.cam; cam.orthographic = true; cam.orthographicSize = VH; float sh = lv >= 6 ? a.shake : 0; var jit = new Vector3(Mathf.Sin(f * 2.7f), Mathf.Cos(f * 3.3f), 0) * sh * .5f;
      camB.gameObject.SetActive(split); b.root.gameObject.SetActive(split);
      if (split) { cam.rect = new Rect(.503f, 0, .497f, 1); cam.aspect = camB.aspect = W2; a.camAt = Vector2.Lerp(a.camAt, V(Mathf.Clamp(a.p.x, -6.4f, 6.4f), 0), .08f); cam.transform.position = new Vector3(a.camAt.x, 0, -10) + jit; a.hud.transform.localPosition = new Vector3(a.camAt.x + 4.3f, 7.2f, -5); a.pad.transform.localPosition = new Vector3(a.camAt.x + 7.4f, 0, 0); b.Draw(1, f); camB.orthographic = true; camB.orthographicSize = VH; camB.transform.position = new Vector3(100, 0, -10); }
      else { cam.rect = new Rect(0, 0, 1, 1); cam.aspect = 16f / 9f; cam.transform.position = new Vector3(0, 0, -10) + jit; a.hud.transform.localPosition = new Vector3(11.1f, 7.35f, -5); a.pad.transform.localPosition = Vector3.zero; }
      cam.transform.rotation = Quaternion.identity; camB.transform.rotation = Quaternion.identity;
      if (f < show) { a.sqr.SetActive(false); } else if (f < show + 14) { float k = Stage.Ease((f - show) / 14f); a.sqr.transform.localScale = new Vector3(k * (1.35f - .35f * k), k * (1.35f - .35f * k), 1); }
      WideStage.Val("level", lv); WideStage.Val("score", a.score);
    }
  }
}
