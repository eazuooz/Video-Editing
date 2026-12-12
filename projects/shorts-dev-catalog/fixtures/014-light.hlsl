// UE material Custom B (float3). Sampled is the color from the separate input texture.
// Display-referred linear RGB at fixed exposure. Educational overlays, no simulation of volumetric fog.
float2 cell = clamp(floor(ViewportUV * Grid), float2(0,0), Grid - 1.0);
float3 c = Sampled.rgb;
if (Stage == 1.0) c.b += 0.12;
if (Stage >= 4.0)
{
    float haze = 0.045 * (1.0 + sin(0.8 * cell.x + 1.1 * cell.y + Phase));
    c = lerp(c, float3(1,1,1), haze);
}
if (Stage >= 5.0)
{
    float brightness = saturate(1.0 - length(cell - LampCell) / 6.0);
    c += float3(0.32,0.22,0.0) * brightness * brightness;
}
return saturate(c);
