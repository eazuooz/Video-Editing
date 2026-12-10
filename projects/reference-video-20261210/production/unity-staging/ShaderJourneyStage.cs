using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

namespace Yamyam.ShaderJourney
{
    // Capture runner calls Evaluate with the final narration clock. No wall-clock Update.
    [ExecuteAlways]
    public sealed class ShaderJourneyStage : MonoBehaviour
    {
        public string mode="overview";
        public GameObject actor;
        public AnimationClip sourceClip;
        public Camera shotCamera;
        public Light keyLight;
        public Renderer wall;
        public Renderer water;
        public ComputeShader waveCompute;
        public Material waterMaterial;
        public Renderer[] sceneRenderers;
        public Material[] surfaceMaterials;
        public SkinnedMeshRenderer skin;
        public Transform selectionMarker;
        public LineRenderer normalArrow;
        public int selectedVertex;
        public int selectedBone;
        public LineRenderer[] boneLines;
        public Transform[] boneParents, boneChildren;
        public Transform normalPlate;
        public LineRenderer plateNormalLine;
        public MeshFilter wireSurface;
        public MeshFilter[] wireSurfaces;
        public SkinnedMeshRenderer[] wireSources;
        public int gridSize=128;
        public float lambdaSquared=0.22f, damping=0.997f;
        public float latestSelectedWeight;
        public Vector2 latestSelectedUV;
        public Vector3 latestSelectedPosition;
        PlayableGraph graph;
        AnimationClipPlayable clipPlayable;
        Mesh baked,runtimeWire;
        RenderTexture previous,current,next;
        int lastSimulationFrame=-1;
        [SerializeField] List<Transform> vertexMarkers=new List<Transform>();
        [SerializeField] List<int> markerIndices=new List<int>();
        [SerializeField] List<SkinnedMeshRenderer> markerSources=new List<SkinnedMeshRenderer>();
        readonly Dictionary<SkinnedMeshRenderer,Mesh> posedMeshes=new Dictionary<SkinnedMeshRenderer,Mesh>();
        readonly Dictionary<MeshFilter,Mesh> posedWires=new Dictionary<MeshFilter,Mesh>();

        void EnsureAnimation()
        {
            if(graph.IsValid()||!actor||!sourceClip)return;
            Animator animator=actor.GetComponentInChildren<Animator>();
            if(!animator)throw new InvalidOperationException("Imported actor has no Animator; select a working rig instead of manually moving joints.");
            graph=PlayableGraph.Create("ShaderJourney_ImportedClip");graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
            clipPlayable=AnimationClipPlayable.Create(graph,sourceClip);
            var output=AnimationPlayableOutput.Create(graph,"Actual imported clip",animator);output.SetSourcePlayable(clipPlayable);graph.Play();
        }
        void EnsureWater()
        {
            if(current||!waveCompute||!waterMaterial)return;
            previous=MakeBuffer("previous");current=MakeBuffer("current");next=MakeBuffer("next");ResetWater();
        }
        RenderTexture MakeBuffer(string suffix)
        {
            var rt=new RenderTexture(gridSize,gridSize,0,RenderTextureFormat.RFloat){enableRandomWrite=true,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,name="Height_"+suffix};rt.Create();return rt;
        }
        void ClearBuffer(RenderTexture rt){var old=RenderTexture.active;RenderTexture.active=rt;GL.Clear(false,true,Color.clear);RenderTexture.active=old;}
        void ResetWater()
        {
            ClearBuffer(previous);ClearBuffer(current);ClearBuffer(next);lastSimulationFrame=0;
            int k=waveCompute.FindKernel("Impulse");waveCompute.SetInt("_Size",gridSize);waveCompute.SetInts("_ImpulseAt",gridSize/2,gridSize/2);waveCompute.SetFloat("_ImpulseAmplitude",-0.8f);
            waveCompute.SetTexture(k,"_Current",current);waveCompute.SetTexture(k,"_Next",next);waveCompute.Dispatch(k,(gridSize+7)/8,(gridSize+7)/8,1);
            var swap=current;current=next;next=swap;
        }
        void StepWater(int target)
        {
            EnsureWater();if(!current)return;if(target<lastSimulationFrame)ResetWater();
            int k=waveCompute.FindKernel("Step");waveCompute.SetInt("_Size",gridSize);waveCompute.SetFloat("_LambdaSquared",lambdaSquared);waveCompute.SetFloat("_Damping",damping);
            while(lastSimulationFrame<target){
                waveCompute.SetTexture(k,"_Previous",previous);waveCompute.SetTexture(k,"_Current",current);waveCompute.SetTexture(k,"_Next",next);
                waveCompute.Dispatch(k,(gridSize+7)/8,(gridSize+7)/8,1);var swap=previous;previous=current;current=next;next=swap;lastSimulationFrame++;
            }
            waterMaterial.SetTexture("_Height",current);waterMaterial.SetFloat("_Resolution",gridSize);
        }
        public RenderTexture CurrentHeight=>current;
        public void RegisterVertexMarker(Transform marker,int index,SkinnedMeshRenderer source){vertexMarkers.Add(marker);markerIndices.Add(index);markerSources.Add(source);}
        public void Evaluate(double seconds)
        {
            EnsureAnimation();if(graph.IsValid()){clipPlayable.SetTime(Math.Max(0,seconds)%Math.Max(0.1,sourceClip.length));graph.Evaluate(0);}
            if(mode=="interior"&&shotCamera){shotCamera.transform.position=new Vector3(Mathf.Sin((float)seconds*.5f)*1.1f,1.6f,1.2f);shotCamera.transform.LookAt(new Vector3(0,1.45f,4));}
            if(normalPlate&&keyLight){
                float angle=45+40*Mathf.Sin((float)seconds*.7f);var face=Quaternion.LookRotation(keyLight.transform.forward);
                normalPlate.rotation=Quaternion.AngleAxis(-angle,Vector3.up)*face;
                if(plateNormalLine){plateNormalLine.SetPosition(0,normalPlate.position);plateNormalLine.SetPosition(1,normalPlate.position-normalPlate.forward*.65f);}
            }
            for(int b=0;b<(boneLines?.Length??0);b++)if(boneParents[b]&&boneChildren[b]){boneLines[b].SetPosition(0,boneParents[b].position);boneLines[b].SetPosition(1,boneChildren[b].position);}
            var posedPositions=new Dictionary<SkinnedMeshRenderer,Vector3[]>();
            foreach(var source in actor.GetComponentsInChildren<SkinnedMeshRenderer>()){
                if(!posedMeshes.TryGetValue(source,out var pose)){pose=new Mesh();posedMeshes[source]=pose;}
                source.BakeMesh(pose);posedPositions[source]=pose.vertices;
            }
            for(int w=0;w<(wireSurfaces?.Length??0);w++){
                var filter=wireSurfaces[w];if(!posedWires.TryGetValue(filter,out var mesh)){mesh=Instantiate(filter.sharedMesh);posedWires[filter]=mesh;filter.sharedMesh=mesh;}
                mesh.vertices=posedPositions[wireSources[w]];mesh.RecalculateBounds();
            }
            if(skin&&skin.sharedMesh){
                if(!baked)baked=new Mesh{name="Selected live baked pose"};skin.BakeMesh(baked);
                var positions=baked.vertices;var normals=baked.normals;int ix=Mathf.Clamp(selectedVertex,0,Math.Max(0,positions.Length-1));
                if(wireSurface){if(!runtimeWire){runtimeWire=Instantiate(wireSurface.sharedMesh);wireSurface.sharedMesh=runtimeWire;}runtimeWire.vertices=positions;runtimeWire.RecalculateBounds();}
                if(positions.Length>0){
                    latestSelectedPosition=skin.transform.TransformPoint(positions[ix]);if(selectionMarker)selectionMarker.position=latestSelectedPosition;
                    var uv=skin.sharedMesh.uv;if(ix<uv.Length)latestSelectedUV=uv[ix];
                    var weights=skin.sharedMesh.boneWeights;if(ix<weights.Length)latestSelectedWeight=weights[ix].weight0;
                    if(normalArrow&&ix<normals.Length){normalArrow.SetPosition(0,latestSelectedPosition);normalArrow.SetPosition(1,latestSelectedPosition+skin.transform.TransformDirection(normals[ix]).normalized*0.3f);}
                }
                for(int n=0;n<vertexMarkers.Count;n++){var source=markerSources[n];var points=posedPositions[source];if(markerIndices[n]<points.Length)vertexMarkers[n].position=source.transform.TransformPoint(points[markerIndices[n]]);}
            }
            foreach(var m in surfaceMaterials??Array.Empty<Material>()){
                if(!m)continue;m.SetFloat("_Cut",mode=="effects"?Mathf.PingPong((float)seconds*0.13f,0.75f):0);
            }
            if(mode.StartsWith("water"))StepWater(Mathf.FloorToInt((float)Math.Max(0,seconds)*60));
        }
        public void ExportSelection(string path)
        {
            if(!skin||!skin.sharedMesh)throw new InvalidOperationException("No actual mesh selected");
            var weights=skin.sharedMesh.boneWeights[selectedVertex];
            var report=new SelectionReport{mode=mode,mesh=skin.sharedMesh.name,clip=sourceClip.name,vertex=selectedVertex,uv=latestSelectedUV,position=latestSelectedPosition,primaryWeight=latestSelectedWeight,bone0=skin.bones[weights.boneIndex0].name,bone1=skin.bones[weights.boneIndex1].name,bone2=skin.bones[weights.boneIndex2].name,bone3=skin.bones[weights.boneIndex3].name,weights=new[]{weights.weight0,weights.weight1,weights.weight2,weights.weight3},note="Values from this imported mesh and sampled animation; not fabricated50/50 weights."};
            System.IO.File.WriteAllText(path,JsonUtility.ToJson(report,true));
        }
        [Serializable]class SelectionReport{public string mode,mesh,clip,note,bone0,bone1,bone2,bone3;public int vertex;public Vector2 uv;public Vector3 position;public float primaryWeight;public float[] weights;}
        void OnDestroy(){if(graph.IsValid())graph.Destroy();foreach(var r in new[]{previous,current,next})if(r){r.Release();DestroyImmediate(r);}if(baked)DestroyImmediate(baked);if(runtimeWire)DestroyImmediate(runtimeWire);foreach(var mesh in posedMeshes.Values)if(mesh)DestroyImmediate(mesh);foreach(var mesh in posedWires.Values)if(mesh)DestroyImmediate(mesh);}
    }
}
