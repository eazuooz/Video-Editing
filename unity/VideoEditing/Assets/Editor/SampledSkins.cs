// Batch captures render several animation samples per editor tick.
// Bake each sampled bone pose once so successive camera renders don't reuse the first skin.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Yamyam.Filming {
    public static class FrameStudy {
        public static void Record() {
            if(!Application.isBatchMode) throw new InvalidOperationException("Use batch mode");
            string key=Environment.GetEnvironmentVariable("YAM_SKIN_TAKE");
            if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
                throw new ArgumentException("Expected a unique take name");
            Environment.SetEnvironmentVariable("YAM_CROWN_TAKE",key);
            Environment.SetEnvironmentVariable("YAM_TOURIST_TAKE",key);
            Environment.SetEnvironmentVariable("YAM_KNIGHT_TAKE",key);
            Effects.CrownStudy.Record();
            OutlineStudy.TouristStudy19.Record();
            ArtReview.KnightStudy20.Record();
        }
    }

    internal sealed class SampledSkins : IDisposable {
        readonly List<(SkinnedMeshRenderer src, MeshRenderer dst, Mesh mesh)> layers = new();

        public SampledSkins(GameObject actor) {
            foreach(var skin in actor.GetComponentsInChildren<SkinnedMeshRenderer>(true)) {
                if(!skin.sharedMesh || skin.forceRenderingOff) continue;
                var child = new GameObject("Sample " + skin.name) {layer = skin.gameObject.layer};
                child.transform.SetParent(skin.transform, false);
                var copy = new Mesh { name = "Temporary pose", indexFormat = skin.sharedMesh.indexFormat };
                copy.MarkDynamic();
                child.AddComponent<MeshFilter>().sharedMesh = copy;
                var view = child.AddComponent<MeshRenderer>();
                view.shadowCastingMode = skin.shadowCastingMode;
                view.receiveShadows = skin.receiveShadows;
                view.sharedMaterials = skin.sharedMaterials;
                skin.forceRenderingOff = true;
                layers.Add((skin,view,copy));
            }
            if(layers.Count == 0) throw new InvalidOperationException("No skinned meshes on "+actor.name);
        }

        public void Refresh() {
            foreach(var (src,dst,mesh) in layers) {
                dst.enabled = src.enabled;
                if(!src.enabled || !src.gameObject.activeInHierarchy) continue;
                dst.sharedMaterials = src.sharedMaterials;
                src.BakeMesh(mesh,false);
                mesh.RecalculateBounds();
            }
        }

        public void Dispose() {
            foreach(var (src,dst,mesh) in layers) {
                if(src) src.forceRenderingOff = false;
                if(dst) UnityEngine.Object.DestroyImmediate(dst.gameObject);
                UnityEngine.Object.DestroyImmediate(mesh);
            }
            layers.Clear();
        }
    }
}
