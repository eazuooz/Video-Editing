# 126: the same smoke update (x += vx*dt, y += vy*dt, age += 1) on the same number of puffs. Only the record size and its place differ:
#  A  256-byte records, visited in a fixed shuffled order (each record is somewhere else in memory)
#  B  256-byte records, visited in memory order
#  C   32-byte records, visited in memory order (packed)
# Prints medians of 41 interleaved passes. Single thread, .NET Framework JIT. Byte sizes are the ones Wube gave in FFF #209; the code is ours.
$src = @'
using System; using System.Diagnostics; using System.Runtime.InteropServices;
public static class SmokeBench {
  [StructLayout(LayoutKind.Sequential, Size = 256)] struct Big { public float x, y, vx, vy; public int age; }
  [StructLayout(LayoutKind.Sequential, Size = 32)] struct Small { public float x, y, vx, vy; public int age; }
  static double RunBig(Big[] a, int[] idx) { var w = Stopwatch.StartNew(); float dt = 1f/60; for (int i = 0; i < idx.Length; i++) { int k = idx[i]; a[k].x += a[k].vx * dt; a[k].y += a[k].vy * dt; a[k].age++; } w.Stop(); return w.Elapsed.TotalMilliseconds; }
  static double RunSmall(Small[] a, int[] idx) { var w = Stopwatch.StartNew(); float dt = 1f/60; for (int i = 0; i < idx.Length; i++) { int k = idx[i]; a[k].x += a[k].vx * dt; a[k].y += a[k].vy * dt; a[k].age++; } w.Stop(); return w.Elapsed.TotalMilliseconds; }
  public static string Go(int n, int trials) {
    var a = new Big[n]; var c = new Small[n]; var rnd = new Random(7); for (int i = 0; i < n; i++) { a[i].x = c[i].x = i; a[i].vx = c[i].vx = (float)rnd.NextDouble(); a[i].vy = c[i].vy = (float)rnd.NextDouble(); }
    var s = new int[n]; for (int i = 0; i < n; i++) s[i] = i; var q = (int[])s.Clone(); for (int i = n - 1; i > 0; i--) { int j = rnd.Next(i + 1); int t = q[i]; q[i] = q[j]; q[j] = t; }
    for (int i = 0; i < 3; i++) { RunBig(a, s); RunBig(a, q); RunSmall(c, s); } var A = new double[trials]; var B = new double[trials]; var C = new double[trials];
    for (int t = 0; t < trials; t++) { A[t] = RunBig(a, q); B[t] = RunBig(a, s); C[t] = RunSmall(c, s); } Array.Sort(A); Array.Sort(B); Array.Sort(C); int m = trials / 2;
    return String.Format("{0,8} puffs  A scattered 256B {1:F3} ms ({2:F3}-{3:F3})  B in order 256B {4:F3} ms ({5:F3}-{6:F3})  C packed 32B {7:F3} ms ({8:F3}-{9:F3})  A/C {10:F1}  B/C {11:F1}", n, A[m], A[0], A[trials-1], B[m], B[0], B[trials-1], C[m], C[0], C[trials-1], A[m] / C[m], B[m] / C[m]);
  }
}
'@
Add-Type -TypeDefinition $src -ReferencedAssemblies 'System'
Get-CimInstance Win32_Processor | Select-Object -First 1 | ForEach-Object { "$($_.Name.Trim())  L2 $($_.L2CacheSize) KB  L3 $($_.L3CacheSize) KB  load $($_.LoadPercentage)%" }
foreach ($r in 1..3) { foreach ($n in 10000, 100000, 1000000) { [SmokeBench]::Go($n, 41) } }
