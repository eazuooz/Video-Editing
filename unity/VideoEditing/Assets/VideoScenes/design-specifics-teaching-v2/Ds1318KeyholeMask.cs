using UnityEngine;
using UnityEngine.UI;
namespace Yamyam.DesignSpecificsV2 {
// CPU-built vector keyhole. No screenshot or reference-lesson image is used.
[ExecuteAlways]
[RequireComponent(typeof(CanvasRenderer))]
public sealed class Ds1318KeyholeMask : MaskableGraphic {
 public float radius=1600;
 Mesh captureMesh;
 public int ActualVertexCount { get { return captureMesh==null?0:captureMesh.vertexCount; } }
 // The saved scene must also draw during deterministic Editor capture without a UI player tick.
 public void RebuildNow(){if(captureMesh==null){captureMesh=new Mesh();captureMesh.name="Keyhole transition geometry";captureMesh.hideFlags=HideFlags.HideAndDontSave;}using(var v=new VertexHelper()){OnPopulateMesh(v);v.FillMesh(captureMesh);}canvasRenderer.cull=false;canvasRenderer.materialCount=1;canvasRenderer.SetMaterial(materialForRendering,0);canvasRenderer.SetTexture(Texture2D.whiteTexture);canvasRenderer.SetColor(Color.white);canvasRenderer.SetMesh(captureMesh);}
 protected override void OnDestroy(){if(captureMesh!=null){if(Application.isPlaying)Destroy(captureMesh);else DestroyImmediate(captureMesh);}base.OnDestroy();}
 float WidthAt(float y){if(radius<=0)return 0;float n=y/radius,circle=Mathf.Abs(n-.25f)<=.75f?Mathf.Sqrt(Mathf.Max(0,.75f*.75f-(n-.25f)*(n-.25f))):0,stem=n<=0&&n>=-1.2f?.2f+(-n/1.2f)*.35f:0;return Mathf.Max(circle,stem)*radius;}
 protected override void OnPopulateMesh(VertexHelper vh){vh.Clear();Rect r=rectTransform.rect;const int strips=340;for(int i=0;i<strips;i++){float y0=Mathf.Lerp(r.yMin,r.yMax,(float)i/strips),y1=Mathf.Lerp(r.yMin,r.yMax,(float)(i+1)/strips),w0=Mathf.Min(r.width/2,WidthAt(y0)),w1=Mathf.Min(r.width/2,WidthAt(y1));Quad(vh,new Vector2(r.xMin,y0),new Vector2(-w0,y0),new Vector2(-w1,y1),new Vector2(r.xMin,y1));Quad(vh,new Vector2(w0,y0),new Vector2(r.xMax,y0),new Vector2(r.xMax,y1),new Vector2(w1,y1));}}
 void Quad(VertexHelper v,Vector2 a,Vector2 b,Vector2 c,Vector2 d){int n=v.currentVertCount;v.AddVert(a,color,Vector2.zero);v.AddVert(b,color,Vector2.zero);v.AddVert(c,color,Vector2.zero);v.AddVert(d,color,Vector2.zero);v.AddTriangle(n,n+1,n+2);v.AddTriangle(n,n+2,n+3);}
}
}
