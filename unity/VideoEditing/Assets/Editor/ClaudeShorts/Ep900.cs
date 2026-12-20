// Asset preview sheet: fits each listed library asset to the same height and renders a row grid (pilot only).
using System.IO;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep900 : IEpisode {
    public void Build() {
      var names = File.ReadAllLines(System.Environment.GetEnvironmentVariable("CLAUDE_ASSETS"));
      Stage.Box(new Vector3(0, -0.05f, 0), new Vector3(60, 0.1f, 60), Stage.Lit(Stage.Hex(0x6f8f6a)));
      int cols = 4, i = 0;
      foreach (var raw in names) { var n = raw.Trim(); if (n.Length == 0) continue; int cx = i % cols, cz = i / cols;
        try { Stage.Place(n, new Vector3((cx - 1.5f) * 4.2f, 0, -cz * 4.6f), 2.6f, 25); } catch (System.Exception e) { Debug.LogWarning("CLAUDE-ASSET-MISSING " + n + " " + e.Message); Stage.Box(new Vector3((cx - 1.5f) * 4.2f, 0.5f, -cz * 4.6f), Vector3.one, Stage.Lit(Color.magenta)); }
        i++; }
      int rows = (i + cols - 1) / cols; Stage.Ortho(new Vector3(9, 13, -17 - rows * 2.3f), new Vector3(0, 1.0f, -(rows - 1) * 2.3f), 1.2f + rows * 2.35f);
    }
    public void Frame(Shot s, int f, float u, float t) { }
  }
}
