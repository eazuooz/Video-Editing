// Same finite-difference update as the reference film's verified height grid.
// Each dispatch reads two immutable previous states and writes a third buffer.
@group(0) @binding(0) var<storage,read> previous:array<f32>;
@group(0) @binding(1) var<storage,read> current:array<f32>;
@group(0) @binding(2) var<storage,read_write> next:array<f32>;
@compute @workgroup_size(8,8)
fn impulse(@builtin(global_invocation_id) id:vec3<u32>){
  if(id.x>=128u || id.y>=128u){return;}
  let d=vec2<f32>(id.xy)-vec2<f32>(64.,64.);
  next[id.y*128u+id.x]=-0.8*exp(-dot(d,d)/8.0);
}
@compute @workgroup_size(8,8)
fn step(@builtin(global_invocation_id) id:vec3<u32>){
  if(id.x>=128u || id.y>=128u){return;}
  let i=id.y*128u+id.x;
  if(id.x==0u || id.x==127u || id.y==0u || id.y==127u){next[i]=0.;return;}
  let c=current[i];
  let lap=current[i-1u]+current[i+1u]+current[i-128u]+current[i+128u]-4.*c;
  next[i]=(2.*c-previous[i]+0.22*lap)*0.997;
}
