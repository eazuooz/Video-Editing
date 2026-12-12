// UE material Custom A (float2). ViewportUV, Grid, Stage, Phase, WaterRow are inputs.
// Stage 0 = original, 1 = blue, 2 = offset, 3 = ripple, 4 = haze, 5 = falloff.
// The output is normalized viewport UV. Feed a separate SceneTexture PostProcessInput0
// via the engine's viewport-to-scene conversion, never the destination render target.
float2 cell = clamp(floor(ViewportUV * Grid), float2(0,0), Grid - 1.0);
if (cell.y >= WaterRow && Stage >= 2.0)
{
    float amount = Stage < 3.0 ? 2.0 : round(2.0 * sin(cell.y * 1.37 + Phase));
    cell.x = clamp(cell.x + amount, 0.0, Grid.x - 1.0);
}
return (cell + 0.5) / Grid;
