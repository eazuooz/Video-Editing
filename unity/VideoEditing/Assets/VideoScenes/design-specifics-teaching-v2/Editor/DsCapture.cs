using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Security.Cryptography;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

namespace Yamyam.DesignSpecificsV2.Editor {
// Finite, explicitly selected jobs only. No watcher, queue resumption or TTS work.
public static class DsCapture {
 [Serializable] public class Job {
  public string command="preflight",slug,cutId,stageClass,output;
  public int frames=600; public int[] sampleFrames;
 }
 [Serializable] public class Queue { public string sourceHash; public string[] sourceFiles; public Job[] jobs; }
 [Serializable] class Receipt {
  public string status,slug,cutId,command,scene,sceneSha256,output,error,sourceHash,assemblyMvid;
  public string unity=Application.unityVersion,renderPipeline="URP",classification="self-authored-explanation";
  public int width=1920,height=1080,fps=60,totalFrames,completed,queueIndex;
  public string[] assets,animations; public bool humanReviewed=false;
 }
 static Queue queue;static int index;static Job job;static Receipt receipt;
 static DsLessonStage stage;static Scene scene,prior;static RenderTexture target;static Texture2D pixels;
 static System.Diagnostics.Process encoder;static Stream pipe;static StreamWriter telemetry;
 static int cursor,warmup;static bool prepared,locked,priorAsyncShaders;static string errors="",queuePath;
 const string OutputRoot="D:/YamyamProduction/design-specifics-18-teaching-v2/unity-captures/";
 static string SourceHash(){
  using(var h=SHA256.Create()){
   if(queue.sourceFiles==null||queue.sourceFiles.Length==0)throw new Exception("Selected source inventory is required");
   var sources=queue.sourceFiles.OrderBy(x=>x,StringComparer.Ordinal).ToArray();
   string root=Path.GetFullPath(DsLessonStage.Root)+Path.DirectorySeparatorChar;
   if(sources.Any(p=>!Path.GetFullPath(p).StartsWith(root,StringComparison.OrdinalIgnoreCase)||!p.EndsWith(".cs")))throw new Exception("Invalid selected source inventory");
   var all=string.Join("\n",sources.Select(p=>p.Replace('\\','/')+"\n"+File.ReadAllText(p).Replace("\r\n","\n").Replace("\r","\n")));
   return BitConverter.ToString(h.ComputeHash(System.Text.Encoding.UTF8.GetBytes(all))).Replace("-","").ToLowerInvariant();
  }
 }
 public static void Run(){
  try {
   if(!Application.isBatchMode)throw new Exception("Use a dedicated hidden batch Editor; preserve the user's interactive scenes");
   priorAsyncShaders=ShaderUtil.allowAsyncCompilation;ShaderUtil.allowAsyncCompilation=false;
   var args=Environment.GetCommandLineArgs();var n=Array.IndexOf(args,"-dsJob");
   if(n<0||n+1>=args.Length)throw new Exception("Required scoped -dsJob JSON missing");
   queuePath=Path.GetFullPath(args[n+1]);queue=JsonUtility.FromJson<Queue>(File.ReadAllText(queuePath));
   if(queue==null||queue.jobs==null||queue.jobs.Length==0)throw new Exception("Empty capture selection");
   if(queue.sourceHash!=SourceHash())throw new Exception("Selected source code changed; rebuild queue before capture");
   index=0;EditorApplication.delayCall+=Next;
  }catch(Exception e){ShaderUtil.allowAsyncCompilation=priorAsyncShaders;Debug.LogException(e);EditorApplication.Exit(2);}
 }
 static void Next(){
  try {
   if(index>=queue.jobs.Length){File.WriteAllText(queuePath+".complete.json","{\"status\":\"complete\",\"jobs\":"+index+",\"humanReviewed\":false}");ShaderUtil.allowAsyncCompilation=priorAsyncShaders;EditorApplication.Exit(0);return;}
   if(queue.sourceHash!=SourceHash())throw new Exception("Source changed during selected job batch");
   job=queue.jobs[index];
   if(job.command!="preflight"&&job.command!="render")throw new Exception("Unsupported command");
   string output=Path.GetFullPath(job.output).Replace('\\','/');
   if(!output.StartsWith(OutputRoot,StringComparison.OrdinalIgnoreCase))throw new Exception("Output outside selected D capture root");
   if(job.frames<2||job.frames>36000)throw new Exception("Invalid frame count");
   if(job.command=="preflight"&&(job.sampleFrames==null||job.sampleFrames.Length==0||job.sampleFrames.Any(f=>f<0||f>=job.frames)))throw new Exception("Invalid observation frames");
   if(!System.Text.RegularExpressions.Regex.IsMatch(job.slug??"","^DS(0[1-9]|1[0-8])$")||!System.Text.RegularExpressions.Regex.IsMatch(job.cutId??"","^[A-Za-z0-9_-]+$"))throw new Exception("Invalid scene id");
   Directory.CreateDirectory(job.output);
   if(File.Exists(Path.Combine(job.output,job.command+"-success.json")))throw new Exception("Prior successful result preserved; choose a new version");
   receipt=new Receipt{status="building",slug=job.slug,cutId=job.cutId,command=job.command,output=job.output,totalFrames=job.frames,queueIndex=index,sourceHash=queue.sourceHash};Write();
   scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);SceneManager.SetActiveScene(scene);
   var className=job.stageClass.Contains(".")?job.stageClass:"Yamyam.DesignSpecificsV2."+job.stageClass;
   var type=AppDomain.CurrentDomain.GetAssemblies().Select(a=>a.GetType(className)).FirstOrDefault(t=>t!=null);
   if(type==null||!typeof(DsLessonStage).IsAssignableFrom(type))throw new Exception("Stage not compiled: "+job.stageClass);
   var go=new GameObject(job.slug+" / "+job.cutId+" — editable Unity explanation");SceneManager.MoveGameObjectToScene(go,scene);
   stage=(DsLessonStage)go.AddComponent(type);stage.slug=job.slug;stage.cutId=job.cutId;stage.frames=job.frames;
   stage.Initialize();stage.Build();stage.Apply(0);stage.FlushPoses();Canvas.ForceUpdateCanvases();
   receipt.assemblyMvid=type.Assembly.ManifestModule.ModuleVersionId.ToString();
   receipt.scene=DsLessonStage.Root+"/"+job.slug+"/"+job.cutId+".unity";
   Directory.CreateDirectory(Path.GetDirectoryName(receipt.scene));
   if(!EditorSceneManager.SaveScene(scene,receipt.scene))throw new Exception("Scene save failed");
   using(var hasher=SHA256.Create())using(var savedScene=File.OpenRead(receipt.scene))
    receipt.sceneSha256=BitConverter.ToString(hasher.ComputeHash(savedScene)).Replace("-","").ToLowerInvariant();
   target=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32){antiAliasing=4};target.Create();
   pixels=new Texture2D(1920,1080,TextureFormat.RGBA32,false);stage.camera.targetTexture=target;
   cursor=0;warmup=6;prepared=false;errors="";
   telemetry=new StreamWriter(Path.Combine(job.output,job.command+"-telemetry.jsonl"),false,System.Text.Encoding.UTF8);
   if(job.command=="render"){
    var movie=Path.Combine(job.output,"unity.mp4");if(File.Exists(movie))throw new Exception("Existing movie preserved");
    var start=new System.Diagnostics.ProcessStartInfo("ffmpeg",$"-hide_banner -loglevel error -n -f rawvideo -pixel_format rgba -video_size 1920x1080 -framerate 60 -i pipe:0 -vf vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -an -c:v libx264 -preset fast -crf 18 -threads 2 -g 60 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart \"{movie}\""){UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true,RedirectStandardError=true};
    encoder=new System.Diagnostics.Process{StartInfo=start};encoder.ErrorDataReceived+=(s,e)=>{if(e.Data!=null)errors+=e.Data+"\n";};encoder.Start();encoder.BeginErrorReadLine();pipe=encoder.StandardInput.BaseStream;
   }
   EditorApplication.LockReloadAssemblies();AssetDatabase.DisallowAutoRefresh();locked=true;
   receipt.status="capturing";Write();EditorApplication.update+=Tick;
  } catch(Exception e){Finish(e);}
 }
 static void Tick(){try{
  int frame=job.command=="preflight"?job.sampleFrames[cursor]:cursor;
  if(!prepared){stage.Apply(frame/60f);stage.FlushPoses();Physics.SyncTransforms();Canvas.ForceUpdateCanvases();EditorApplication.QueuePlayerLoopUpdate();prepared=true;return;}
  stage.RefreshEmbeddedViews();Canvas.ForceUpdateCanvases();
  RenderPipeline.SubmitRenderRequest(stage.camera,new UniversalRenderPipeline.SingleCameraRequest{destination=target});
  if(warmup>0){warmup--;EditorApplication.QueuePlayerLoopUpdate();return;}
  var previous=RenderTexture.active;RenderTexture.active=target;pixels.ReadPixels(new Rect(0,0,1920,1080),0,0);pixels.Apply(false);RenderTexture.active=previous;
  if(encoder!=null){var data=pixels.GetRawTextureData<byte>();pipe.Write(data.ToArray(),0,data.Length);}
  if(job.command=="preflight")File.WriteAllBytes(Path.Combine(job.output,$"frame-{frame:D5}.png"),pixels.EncodeToPNG());
  telemetry.WriteLine("{\"frame\":"+frame+",\"state\":"+stage.TelemetryJson()+"}");
  cursor++;receipt.completed=cursor;prepared=false;
  if(cursor%120==0){telemetry.Flush();Write();}
  if(cursor>=(job.command=="preflight"?job.sampleFrames.Length:job.frames))Finish(null);
 }catch(Exception e){Finish(e);}}
 static void Write(){if(receipt!=null&&job!=null)File.WriteAllText(Path.Combine(job.output,"progress.json"),JsonUtility.ToJson(receipt,true));}
 static void Finish(Exception error){
  EditorApplication.update-=Tick;
  try{if(encoder!=null){pipe.Close();encoder.WaitForExit();if(encoder.ExitCode!=0)error=new Exception(errors);encoder.Dispose();encoder=null;}}catch(Exception e){error=e;}
  try{telemetry?.Dispose();telemetry=null;}catch(Exception e){error=e;}
  if(error==null&&queue!=null&&queue.sourceHash!=SourceHash())error=new Exception("Source changed during capture");
  if(receipt!=null){receipt.status=error==null?"complete":"failed";receipt.error=error?.ToString();if(stage){receipt.assets=stage.usedAssetPaths.ToArray();receipt.animations=stage.usedAnimationPaths.ToArray();}Write();File.WriteAllText(Path.Combine(job.output,job.command+(error==null?"-success":"-failure")+".json"),JsonUtility.ToJson(receipt,true));}
  if(stage&&stage.camera)stage.camera.targetTexture=null;
  if(target){target.Release();Object.DestroyImmediate(target);}if(pixels)Object.DestroyImmediate(pixels);stage=null;
  // The next finite batch job replaces this task's saved scene. No user Editor is attached.
  if(locked){AssetDatabase.AllowAutoRefresh();EditorApplication.UnlockReloadAssemblies();locked=false;}
  if(error!=null){ShaderUtil.allowAsyncCompilation=priorAsyncShaders;Debug.LogException(error);EditorApplication.Exit(2);return;}
  index++;EditorApplication.delayCall+=Next;
 }
}
}
