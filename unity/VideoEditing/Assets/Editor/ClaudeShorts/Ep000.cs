// Smoke test: lit primitives, shadows, a library character with a sampled walk clip, a line and anchors.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep000 : IEpisode {
    GameObject ball, hero; AnimationClip walk; LineRenderer path; List<Vector3> pts = new List<Vector3>();
    public void Build() {
      Stage.Box(new Vector3(0, -0.05f, 0), new Vector3(12, 0.1f, 12), Stage.Lit(Stage.Hex(0x3c7a66)));
      Stage.Box(new Vector3(-2, 0.75f, 1.5f), new Vector3(1.5f, 1.5f, 1.5f), Stage.Lit(Stage.Hex(0xe0a458)));
      ball = Stage.Ball(new Vector3(1.5f, 0.5f, 0), 0.5f, Stage.Lit(Stage.Hex(0xef5d60), 0.7f));
      path = Stage.Line(Stage.Flat(Stage.Hex(0xffd44e)), 0.06f);
      hero = Stage.Spawn(Stage.Find("Character_1_1_1.fbx"), new Vector3(0, 0, -1.5f), 30, 1);
      walk = Stage.Clip(Stage.Find("Walk_A.fbx"));
      Stage.Look(new Vector3(6, 5.5f, -8), new Vector3(0, 0.6f, 0), 32);
    }
    public void Frame(Shot s, int f, float u, float t) {
      ball.transform.position = new Vector3(1.5f + 2 * Mathf.Sin(u * 3), 0.5f + Mathf.Abs(Mathf.Sin(u * 9)) * 1.2f, u * 2);
      pts.Add(ball.transform.position); Stage.SetLine(path, pts);
      walk.SampleAnimation(hero, (t % walk.length));
      Stage.Mark("ball", ball.transform.position); Stage.Mark("head", hero.transform.position + Vector3.up * 1.8f); Stage.Val("u", u);
    }
  }
}
