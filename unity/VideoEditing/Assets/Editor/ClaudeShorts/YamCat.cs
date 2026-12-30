// The channel's black-and-white cat as a small 3D figure, the player stand-in of the level-design demos (episodes 10001 and up). Own drawing from simple shapes: white face, pink ears, green collar with a gold buckle.
// It looks along +x, stands on y = 0 and is about 1.35 units tall with its ears.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class YamCat {
    public readonly Transform root, body, head; readonly Transform[] leg = new Transform[4]; readonly List<Transform> tail = new List<Transform>(); readonly Transform[] eye = new Transform[2]; readonly GameObject[] shut = new GameObject[2];
    static Material black, white, pink, iris, pupil, collar, gold;
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    public void Beret(int c) { var m = Stage.Lit(Stage.Hex(c), 0.1f); var b = Stage.Prim(PrimitiveType.Sphere, V(-0.03f, 0.30f, 0.02f), V(0.44f, 0.15f, 0.42f), m, head); b.transform.localRotation = Quaternion.Euler(8, 0, 8); Stage.Box(V(-0.03f, 0.39f, 0.02f), V(0.03f, 0.07f, 0.03f), m, head); }
    public void Helmet(int c) { var m = Stage.Lit(Stage.Hex(c), 0.4f); Stage.Prim(PrimitiveType.Sphere, V(-0.03f, 0.17f, 0), V(0.62f, 0.42f, 0.66f), m, head); Stage.Prim(PrimitiveType.Cylinder, V(0.03f, 0.17f, 0), V(0.78f, 0.022f, 0.74f), m, head); Stage.Box(V(-0.03f, 0.375f, 0), V(0.46f, 0.05f, 0.09f), m, head); }
    // Other coats make the other animals of a scene; dog = hanging ears, a longer snout, dark round eyes and a short curled tail.
    public YamCat(Transform parent = null, string name = "cat", int coat = 0x35302f, int face = 0xfaf5ea, int scarf = 0x1f6b4a, bool dog = false) {
      black = Stage.Lit(Stage.Hex(coat), 0.25f); white = Stage.Lit(Stage.Hex(face), 0.2f); pink = Stage.Lit(Stage.Hex(0xf59a80), 0.2f); iris = Stage.Glow(Stage.Hex(0xf2c94c), 0.25f); pupil = Stage.Lit(Stage.Hex(0x17120f), 0.7f); collar = Stage.Lit(Stage.Hex(scarf), 0.3f); gold = Stage.Glow(Stage.Hex(0xf6c445), 0.2f);
      root = Stage.Group(name, parent).transform; body = Stage.Group("body", root).transform; body.localPosition = V(0, 0.42f, 0);
      Stage.Prim(PrimitiveType.Capsule, V(-0.02f, 0.05f, 0), V(0.46f, 0.44f, 0.44f), black, body).transform.localRotation = Quaternion.Euler(0, 0, 90); Stage.Prim(PrimitiveType.Sphere, V(0.17f, -0.02f, 0), V(0.46f, 0.42f, 0.40f), white, body);
      head = Stage.Group("head", body).transform; head.localPosition = V(0.36f, 0.42f, 0);
      Stage.Prim(PrimitiveType.Sphere, V(0, 0, 0), V(0.62f, 0.58f, 0.66f), black, head); Stage.Prim(PrimitiveType.Sphere, V(0.075f, -0.065f, 0), V(0.54f, 0.46f, 0.585f), white, head); Stage.Prim(PrimitiveType.Sphere, V(0.10f, 0.10f, 0), V(0.42f, 0.38f, 0.13f), white, head);
      for (int s = -1; s <= 1; s += 2) { int k = s < 0 ? 0 : 1;
        if (dog) { var fl = Stage.Prim(PrimitiveType.Capsule, V(-0.05f, 0.02f, 0.325f * s), V(0.20f, 0.23f, 0.10f), Stage.Lit(Stage.Hex(coat) * 0.72f, 0.2f), head); fl.transform.localRotation = Quaternion.Euler(-16 * s, 0, 10); }
        else {
        var ear = Stage.MeshObj(Stage.Cone(), black, head, "ear"); ear.transform.localPosition = V(-0.04f, 0.17f, 0.20f * s); ear.transform.localRotation = Quaternion.Euler(16 * s, 0, 4); ear.transform.localScale = V(0.12f, 0.34f, 0.15f);
        var inner = Stage.MeshObj(Stage.Cone(), pink, head, "inner"); inner.transform.localPosition = V(0.015f, 0.17f, 0.20f * s); inner.transform.localRotation = Quaternion.Euler(16 * s, 0, 4); inner.transform.localScale = V(0.08f, 0.26f, 0.095f); }
        var e = Stage.Group("eye", head).transform; e.localPosition = V(0.262f, 0.0f, 0.145f * s); eye[k] = e; Stage.Prim(PrimitiveType.Sphere, Vector3.zero, dog ? V(0.075f, 0.14f, 0.11f) : V(0.09f, 0.17f, 0.14f), dog ? pupil : iris, e); Stage.Prim(PrimitiveType.Sphere, V(0.022f, 0, 0.005f * s), V(0.07f, 0.13f, 0.095f), pupil, e); Stage.Ball(V(0.056f, 0.035f, 0.022f * s), 0.015f, white, e);
        shut[k] = Stage.Prim(PrimitiveType.Cube, V(0.30f, 0.0f, 0.145f * s), V(0.03f, 0.022f, 0.13f), pupil, head); shut[k].SetActive(false);
        Stage.Prim(PrimitiveType.Sphere, V(0.255f, -0.12f, 0.175f * s), V(0.05f, 0.06f, 0.09f), pink, head); }
      if (dog) { Stage.Prim(PrimitiveType.Sphere, V(0.29f, -0.11f, 0), V(0.30f, 0.21f, 0.27f), white, head); Stage.Prim(PrimitiveType.Sphere, V(0.43f, -0.055f, 0), V(0.08f, 0.075f, 0.11f), pupil, head); }
      else Stage.Prim(PrimitiveType.Sphere, V(0.345f, -0.075f, 0), V(0.045f, 0.045f, 0.06f), pink, head);
      var c = Stage.Prim(PrimitiveType.Cylinder, V(0.245f, 0.18f, 0), V(0.40f, 0.035f, 0.40f), collar, body); c.transform.localRotation = Quaternion.Euler(0, 0, -30); Stage.Box(V(0.425f, 0.085f, 0), V(0.05f, 0.10f, 0.10f), gold, body);
      for (int i = 0; i < 4; i++) { var l = Stage.Group("leg", body).transform; l.localPosition = V(i < 2 ? 0.22f : -0.24f, -0.06f, i % 2 == 0 ? -0.13f : 0.13f); leg[i] = l; Stage.Prim(PrimitiveType.Capsule, V(0, -0.15f, 0), V(0.15f, 0.17f, 0.15f), black, l); Stage.Prim(PrimitiveType.Sphere, V(0.025f, -0.30f, 0), V(0.20f, 0.13f, 0.17f), white, l); }
      Transform at = body; for (int i = 0; i < (dog ? 3 : 6); i++) { var t = Stage.Group("tail", at).transform; t.localPosition = i == 0 ? V(-0.40f, 0.10f, 0) : V(0, 0.13f, 0); Stage.Prim(PrimitiveType.Capsule, V(0, 0.07f, 0), V(0.095f, 0.10f, 0.095f), i == (dog ? 2 : 5) ? white : black, t); tail.Add(t); at = t; }
      Stand(0);
    }
    void Tail(float t, float lift) { for (int i = 0; i < tail.Count; i++) tail[i].localRotation = Quaternion.Euler(8 * Mathf.Sin(t * 3 - i * 0.6f), 0, i == 0 ? lift : -13 + 9 * Mathf.Sin(t * 3.4f - i * 0.8f)); }
    public void Eyes(bool open) { for (int i = 0; i < 2; i++) { eye[i].gameObject.SetActive(open); shut[i].SetActive(!open); } }
    public void Stand(float t) { Eyes(t % 3.1f > 0.12f || t < 0.2f); body.localPosition = V(0, 0.42f + 0.008f * Mathf.Sin(t * 3), 0); body.localRotation = Quaternion.identity; head.localRotation = Quaternion.Euler(3 * Mathf.Sin(t * 1.7f), 0, 2 * Mathf.Sin(t * 2.3f)); foreach (var l in leg) l.localRotation = Quaternion.identity; Tail(t, 48); }
    // phase: one full stride per unit
    public void Run(float phase, float t) { Eyes(true); float a = phase * Mathf.PI * 2; body.localPosition = V(0, 0.42f + 0.05f * Mathf.Abs(Mathf.Sin(a)), 0); body.localRotation = Quaternion.Euler(0, 0, 4 * Mathf.Sin(a + 0.6f)); head.localRotation = Quaternion.Euler(0, 0, -4 * Mathf.Sin(a + 0.6f)); for (int i = 0; i < 4; i++) leg[i].localRotation = Quaternion.Euler(0, 0, 48 * Mathf.Sin(a + (i < 2 ? 0 : Mathf.PI * 0.85f) + (i % 2) * 0.55f)); Tail(t, 62); }
    // u: 0 take-off, 1 landing
    public void Jump(float u, float t) { Eyes(true); body.localPosition = V(0, 0.42f, 0); body.localRotation = Quaternion.Euler(0, 0, Mathf.Lerp(24, -22, Mathf.Clamp01(u))); head.localRotation = Quaternion.Euler(0, 0, Mathf.Lerp(-16, 14, Mathf.Clamp01(u))); for (int i = 0; i < 4; i++) leg[i].localRotation = Quaternion.Euler(0, 0, i < 2 ? Mathf.Lerp(62, 28, u) : Mathf.Lerp(-58, -20, u)); Tail(t, 78); }
    // k: 0 on all fours, 1 upright with the front paws stretched up to grab something
    public void Reach(float k, float t) { Eyes(true); body.localPosition = V(0, 0.42f + 0.16f * k, 0); body.localRotation = Quaternion.Euler(0, 0, 64 * k); head.localRotation = Quaternion.Euler(0, 0, -34 * k); for (int i = 0; i < 4; i++) leg[i].localRotation = Quaternion.Euler(0, 0, i < 2 ? 112 * k : -52 * k + 8 * Mathf.Sin(t * 9 + i)); Tail(t, 48 + 40 * k); }
    public void Tumble(float angle, float t) { Eyes(false); body.localPosition = V(0, 0.45f, 0); body.localRotation = Quaternion.Euler(0, 0, angle); head.localRotation = Quaternion.Euler(0, 0, 10 * Mathf.Sin(t * 20)); for (int i = 0; i < 4; i++) leg[i].localRotation = Quaternion.Euler(0, 0, i < 2 ? 70 : -70); Tail(t, 60); }
    // call after a pose: turns only the tail (for example flat along the floor when the cat lies on its back)
    public void TailAt(float t, float a) { Tail(t, a); }
    public void Sit(float t) { Eyes(t % 2.7f > 0.12f); body.localPosition = V(0, 0.40f, 0); body.localRotation = Quaternion.Euler(0, 0, 38); head.localRotation = Quaternion.Euler(4 * Mathf.Sin(t * 1.4f), 0, -38 + 3 * Mathf.Sin(t * 2)); for (int i = 0; i < 4; i++) leg[i].localRotation = Quaternion.Euler(0, 0, i < 2 ? -34 : 44); Tail(t, 40); }
  }
}
