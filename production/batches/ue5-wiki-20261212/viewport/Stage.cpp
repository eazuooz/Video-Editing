// Films the level viewport of the Unreal editor from a script, one 60 Hz frame at a time.
// UnrealEditor.exe Yam.uproject -YamStage=<script.txt>; see viewport/film.py for the command list.
#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"
#include "AssetCompilingManager.h"
#include "Async/Async.h"
#include "Containers/Ticker.h"
#include "Editor.h"
#include "Editor/UnrealEdEngine.h"
#include "EditorModeManager.h"
#include "EngineUtils.h"
#include "FileHelpers.h"
#include "Framework/Application/SlateApplication.h"
#include "ImageUtils.h"
#include "LevelEditorViewport.h"
#include "MaterialEditingLibrary.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionMaterialFunctionCall.h"
#include "Materials/MaterialFunctionInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture.h"
#include "Components/StaticMeshComponent.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Slate/SceneViewport.h"
#include "UObject/StrongObjectPtr.h"
#include "UObject/UObjectIterator.h"
#include "UnrealEdGlobals.h"

#define SAY(...) UE_LOG(LogTemp, Display, __VA_ARGS__)

static TArray<FString> Lines;
static int32 At = 0, Wait = 0, Saved = 0;
static bool Shoot = false, Bad = false;
static FString Folder;
static FLevelEditorViewportClient* View = nullptr;
static TMap<FString, TWeakObjectPtr<AActor>> Known;
static TAtomic<int32> Writing(0);
// Materials built from a lesson's own nodes (viewport/surfaces.py); each is made once and kept until the editor closes.
static TMap<FString, TStrongObjectPtr<UMaterial>> Made;
static TSet<FString> Compiled;
static TMap<FString, UMaterialExpression*> Nodes;          // "Material.Node"

static UWorld* World() { return GEditor->GetEditorWorldContext().World(); }

static void Fail(const FString& Why)
{
    Bad = true;
    UE_LOG(LogTemp, Error, TEXT("STAGE line %d: %s"), At, *Why);
}

static AActor* Find(const FString& Name)
{
    if (auto* Seen = Known.Find(Name)) if (Seen->IsValid()) return Seen->Get();
    for (TActorIterator<AActor> It(World()); It; ++It)
        if (It->GetActorLabel().Replace(TEXT(" "), TEXT("_")) == Name || It->GetName() == Name) { Known.Add(Name, *It); return *It; }
    for (TActorIterator<AActor> It(World()); It; ++It)          // e.g. DirectionalLight, whatever its label is
        if (It->GetClass()->GetName() == Name) { Known.Add(Name, *It); return *It; }
    Fail(TEXT("no actor ") + Name);
    return nullptr;
}

static UPrimitiveComponent* Body(AActor* Actor)
{
    return Actor ? Actor->FindComponentByClass<UPrimitiveComponent>() : nullptr;
}

// The gizmo sits at the pivot of the selection; moving an actor from code does not move the pivot.
static void Follow(AActor* Actor) { if (GUnrealEd && Actor && Actor->IsSelected()) GUnrealEd->UpdatePivotLocationForSelection(); }

static void Redraw() { if (View) View->Invalidate(); }

static void Pick()
{
    View = nullptr;
    for (auto* Client : GEditor->GetLevelViewportClients())
        if (Client && Client->Viewport && Client->IsPerspective()) { View = Client; break; }
    if (!View) for (auto* Client : GEditor->GetLevelViewportClients()) if (Client && Client->Viewport) { View = Client; break; }
    if (!View) { Fail(TEXT("no viewport")); return; }
    GCurrentLevelEditingViewportClient = View;
    static_cast<FSceneViewport*>(View->Viewport)->SetFixedViewportSize(1920, 1080);
    View->bDrawAxes = false;
    View->SetRealtime(true);
    // The gizmo of 5.4 and earlier (Gizmos.Version 0) is drawn on top of everything; the new one of 5.8 fades inside objects.
    if (auto* Which = IConsoleManager::Get().FindConsoleVariable(TEXT("Gizmos.Version"))) Which->Set(0, ECVF_SetByConsole);
    GLevelEditorModeTools().SetWidgetScale(2.2f);          // readable on a phone
    // Rendering without a window: the 5.8 transform gizmo is made only for a visible viewport with focus.
    View->VisibilityDelegate.BindLambda([] { return true; });
    GLevelEditorModeTools().ReceivedFocus(View, View->Viewport);
    GLevelEditorModeTools().MouseEnter(View, View->Viewport, 8, 8);
    GAreScreenMessagesEnabled = false;
}

static UObject* Target(const FString& Path, FString& Property)
{
    // Actor.Property, Actor.Component.Property or a full object path followed by :Property
    FString Left, Right;
    if (Path.Split(TEXT(":"), &Left, &Right)) { Property = Right; return LoadObject<UObject>(nullptr, *Left); }
    TArray<FString> Part;
    Path.ParseIntoArray(Part, TEXT("."));
    if (Part.Num() < 2) { Fail(TEXT("bad path ") + Path); return nullptr; }
    AActor* Actor = Find(Part[0]);
    if (!Actor) return nullptr;
    Property = Part.Last();
    if (Part.Num() == 2) return Actor;
    for (UActorComponent* Component : Actor->GetComponents())
        if (Component->GetName() == Part[1] || Component->GetClass()->GetName() == Part[1]) return Component;
    Fail(TEXT("no component ") + Path);
    return nullptr;
}

static void Write(UObject* Object, const FString& Name, const FString& Value)
{
    FProperty* Property = Object->GetClass()->FindPropertyByName(*Name);
    if (!Property) { Fail(TEXT("no property ") + Name + TEXT(" in ") + Object->GetName()); return; }
    Object->PreEditChange(Property);
    if (!Property->ImportText_InContainer(*Value, Object, Object, PPF_None)) Fail(TEXT("bad value ") + Name + TEXT(" ") + Value);
    FPropertyChangedEvent Event(Property);
    Object->PostEditChangeProperty(Event);
    if (auto* Component = Cast<UActorComponent>(Object)) Component->MarkRenderStateDirty();
}

static void Set(const FString& Path, const FString& Value)
{
    FString Name;
    if (UObject* Object = Target(Path, Name)) Write(Object, Name, Value);
}

static UMaterialExpression* Node(const FString& Material, const FString& Name)
{
    auto** Found = Nodes.Find(Material + TEXT(".") + Name);
    if (!Found) Fail(TEXT("no node ") + Material + TEXT(".") + Name);
    return Found ? *Found : nullptr;
}

static void Shade(const FString& Do, const TArray<FString>& A)
{
    if (Compiled.Contains(A[1])) return;
    if (Do == TEXT("material"))           // name Opaque | Masked | Translucent
    {
        auto* M = NewObject<UMaterial>(GetTransientPackage(), MakeUniqueObjectName(GetTransientPackage(), UMaterial::StaticClass(), *A[1]), RF_Public);
        M->BlendMode = A[2] == TEXT("Translucent") ? BLEND_Translucent : A[2] == TEXT("Masked") ? BLEND_Masked : BLEND_Opaque;
        Made.Add(A[1], TStrongObjectPtr<UMaterial>(M));
        return;
    }
    const auto* M = Made.Find(A[1]);
    if (!M) { Fail(TEXT("no material ") + A[1]); return; }
    if (Do == TEXT("node"))               // material node class [material function]
    {
        UClass* Class = LoadObject<UClass>(nullptr, *(TEXT("/Script/Engine.MaterialExpression") + A[3]));
        if (!Class) { Fail(TEXT("node class ") + A[3]); return; }
        auto* E = UMaterialEditingLibrary::CreateMaterialExpression(M->Get(), Class);
        Nodes.Add(A[1] + TEXT(".") + A[2], E);
        if (auto* Call = Cast<UMaterialExpressionMaterialFunctionCall>(E))
            if (!A.IsValidIndex(4) || !Call->SetMaterialFunction(LoadObject<UMaterialFunctionInterface>(nullptr, *A[4]))) Fail(TEXT("function of ") + A[2]);
    }
    else if (Do == TEXT("value"))         // material node property value
    {
        FString Value;
        for (int32 I = 4; I < A.Num(); ++I) Value += (I > 4 ? TEXT(" ") : TEXT("")) + A[I];
        if (auto* E = Node(A[1], A[2])) Write(E, A[3], Value);
    }
    else if (Do == TEXT("link"))          // material from output to input (- = the first); without `to` an input of the material: BaseColor, Metallic, ...
    {
        auto* From = Node(A[1], A[2]);
        const auto Pin = [](const FString& Name) { return Name == TEXT("-") ? FString() : Name; };
        const bool bNode = A.IsValidIndex(5);
        if (!From || !(bNode ? UMaterialEditingLibrary::ConnectMaterialExpressions(From, Pin(A[3]), Node(A[1], A[4]), Pin(A[5]))
                             : UMaterialEditingLibrary::ConnectMaterialProperty(From, Pin(A[3]), (EMaterialProperty)StaticEnum<EMaterialProperty>()->GetValueByNameString(TEXT("MP_") + A[4]))))
            Fail(TEXT("link ") + FString::Join(A, TEXT(" ")));
    }
    else                                  // compile material
    {
        for (const FString& Error : UMaterialEditingLibrary::RecompileMaterial(M->Get())) Fail(TEXT("material ") + A[1] + TEXT(": ") + Error);
        Compiled.Add(A[1]);
    }
}

static void Run(const FString& Line)
{
    TArray<FString> A;
    Line.ParseIntoArrayWS(A);
    if (!A.Num() || A[0].StartsWith(TEXT("#"))) return;
    const FString& Do = A[0];
    const auto N = [&A](int32 I, double Default = 0.) { return A.IsValidIndex(I) ? FCString::Atod(*A[I]) : Default; };
    const auto V = [&N](int32 I) { return FVector(N(I), N(I + 1), N(I + 2)); };
    const auto R = [&N](int32 I) { return FRotator(N(I), N(I + 1), N(I + 2)); };          // pitch yaw roll
    if (Do == TEXT("map"))
    {
        Known.Empty();
        GEditor->SelectNone(false, true);
        const FString File = FPackageName::LongPackageNameToFilename(A[1], FPackageName::GetMapPackageExtension());
        if (!FEditorFileUtils::LoadMap(File, true, false)) Fail(TEXT("map ") + A[1]);
        Pick();
        if (View)          // nothing of the take before stays
        {
            View->SetViewportType(LVT_Perspective);
            View->EngineShowFlags = FEngineShowFlags(ESFIM_Editor);
            View->SetViewMode(VMI_Lit);
        }
    }
    else if (Do == TEXT("mesh"))          // name asset  x y z  pitch yaw roll  sx sy sz
    {
        auto* Mesh = LoadObject<UStaticMesh>(nullptr, *A[2]);
        if (!Mesh) { Fail(TEXT("mesh ") + A[2]); return; }
        auto* Actor = World()->SpawnActor<AStaticMeshActor>(V(3), R(6));
        Actor->SetActorLabel(A[1]);
        Actor->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
        Actor->GetStaticMeshComponent()->SetStaticMesh(Mesh);
        Actor->SetActorScale3D(FVector(N(9, 1), N(10, 1), N(11, 1)));
        Known.Add(A[1], Actor);
    }
    else if (Do == TEXT("actor"))         // name class  x y z  pitch yaw roll
    {
        UClass* Class = LoadObject<UClass>(nullptr, *A[2]);
        if (!Class) { Fail(TEXT("class ") + A[2]); return; }
        const FVector Where = V(3);
        const FRotator Turn = R(6);
        AActor* Actor = World()->SpawnActor(Class, &Where, &Turn);
        if (!Actor) { Fail(TEXT("spawn ") + A[2]); return; }
        Actor->SetActorLabel(A[1]);
        if (Actor->GetRootComponent()) Actor->GetRootComponent()->SetMobility(EComponentMobility::Movable);
        Known.Add(A[1], Actor);
    }
    else if (Do == TEXT("remove"))        // every actor with this label (spaces written as _)
    {
        TArray<AActor*> Gone;
        for (TActorIterator<AActor> It(World()); It; ++It) if (It->GetActorLabel().Replace(TEXT(" "), TEXT("_")) == A[1]) Gone.Add(*It);
        Known.Remove(A[1]);
        for (AActor* X : Gone) World()->EditorDestroyActor(X, false);
        if (!Gone.Num()) Fail(TEXT("nothing to remove ") + A[1]);
    }
    else if (Do == TEXT("movable")) { if (AActor* X = Find(A[1])) X->GetRootComponent()->SetMobility(EComponentMobility::Movable); }
    else if (Do == TEXT("loc")) { if (AActor* X = Find(A[1])) { X->SetActorLocation(V(2)); X->InvalidateLightingCache(); Follow(X); } }
    else if (Do == TEXT("rot")) { if (AActor* X = Find(A[1])) { X->SetActorRotation(R(2)); Follow(X); } }
    else if (Do == TEXT("scale")) { if (AActor* X = Find(A[1])) { X->SetActorScale3D(V(2)); Follow(X); } }
    else if (Do == TEXT("hide")) { if (AActor* X = Find(A[1])) X->SetIsTemporarilyHiddenInEditor(N(2) != 0); }
    else if (Do == TEXT("attach")) { AActor* X = Find(A[1]); AActor* Y = Find(A[2]); if (X && Y) X->AttachToActor(Y, FAttachmentTransformRules::KeepWorldTransform); }
    else if (Do == TEXT("material") || Do == TEXT("node") || Do == TEXT("value") || Do == TEXT("link") || Do == TEXT("compile")) Shade(Do, A);
    else if (Do == TEXT("mat"))           // name slot asset | @material made by this script
    {
        const auto* Own = Made.Find(A[3].Mid(1));
        auto* Material = A[3][0] == TEXT('@') ? (Own ? Own->Get() : nullptr) : LoadObject<UMaterialInterface>(nullptr, *A[3]);
        if (!Material) { Fail(TEXT("material ") + A[3]); return; }
        if (auto* X = Body(Find(A[1]))) X->SetMaterial(FCString::Atoi(*A[2]), Material);
    }
    else if (Do == TEXT("param"))         // name slot parameter value | r g b
    {
        if (auto* X = Body(Find(A[1])))
        {
            const int32 Slot = FCString::Atoi(*A[2]);
            auto* Dynamic = Cast<UMaterialInstanceDynamic>(X->GetMaterial(Slot));
            if (!Dynamic) Dynamic = X->CreateDynamicMaterialInstance(Slot);
            if (A.Num() > 5) Dynamic->SetVectorParameterValue(*A[3], FLinearColor(N(4), N(5), N(6)));
            else Dynamic->SetScalarParameterValue(*A[3], N(4));
        }
    }
    else if (Do == TEXT("set")) { Set(A[1], Line.Mid(Line.Find(A[1]) + A[1].Len()).TrimStart()); }
    else if (Do == TEXT("select"))
    {
        GEditor->SelectNone(false, true);
        for (int32 I = 1; I < A.Num(); ++I) if (A[I] != TEXT("-")) if (AActor* X = Find(A[I])) GEditor->SelectActor(X, true, false);
        GEditor->NoteSelectionChange();
    }
    else if (Do == TEXT("gizmo"))
    {
        const auto Mode = A[1] == TEXT("move") ? UE::Widget::WM_Translate : A[1] == TEXT("rotate") ? UE::Widget::WM_Rotate
                        : A[1] == TEXT("scale") ? UE::Widget::WM_Scale : UE::Widget::WM_None;
        GLevelEditorModeTools().SetWidgetMode(Mode);
        View->SetWidgetMode(Mode);
    }
    else if (Do == TEXT("axis"))          // the axis being dragged is drawn in yellow
    {
        const FString& X = A[1];
        View->SetCurrentWidgetAxis(X == TEXT("x") ? EAxisList::X : X == TEXT("y") ? EAxisList::Y : X == TEXT("z") ? EAxisList::Z
                                   : X == TEXT("all") ? EAxisList::XYZ : EAxisList::None);
    }
    else if (Do == TEXT("space")) GLevelEditorModeTools().SetCoordSystem(A[1] == TEXT("local") ? COORD_Local : COORD_World);
    else if (Do == TEXT("view"))
    {
        static const TMap<FString, EViewModeIndex> Modes = {
            {TEXT("lit"), VMI_Lit}, {TEXT("unlit"), VMI_Unlit}, {TEXT("wireframe"), VMI_BrushWireframe}, {TEXT("detail"), VMI_Lit_DetailLighting},
            {TEXT("lighting"), VMI_LightingOnly}, {TEXT("reflections"), VMI_ReflectionOverride}, {TEXT("collision"), VMI_CollisionPawn}};
        if (A[1] == TEXT("buffer")) View->ChangeBufferVisualizationMode(*A[2]);          // Metallic, Roughness, ...
        else if (const auto* Mode = Modes.Find(A[1])) View->SetViewMode(*Mode); else Fail(TEXT("view ") + A[1]);
    }
    else if (Do == TEXT("show"))
    {
        const int32 Flag = FEngineShowFlags::FindIndexByName(*A[1]);
        if (Flag == INDEX_NONE) Fail(TEXT("show flag ") + A[1]); else View->EngineShowFlags.SetSingleFlag(Flag, N(2) != 0);
    }
    else if (Do == TEXT("game")) View->SetGameView(N(1) != 0);
    else if (Do == TEXT("cam"))           // x y z  pitch yaw roll  fov
    {
        View->SetViewLocation(V(1)); View->SetViewRotation(R(4)); View->ViewFOV = N(7, 90); View->FOVAngle = N(7, 90);
    }
    else if (Do == TEXT("ortho"))         // top | front | right | persp, zoom, x y z
    {
        View->SetViewportType(A[1] == TEXT("top") ? LVT_OrthoTop : A[1] == TEXT("front") ? LVT_OrthoFront : A[1] == TEXT("right") ? LVT_OrthoRight : LVT_Perspective);
        if (A[1] != TEXT("persp")) { View->SetOrthoZoom(N(2)); View->SetViewLocation(V(3)); }
    }
    else if (Do == TEXT("cmd")) GEditor->Exec(World(), *Line.Mid(4));
    else if (Do == TEXT("out")) { Folder = Line.Mid(4).TrimStartAndEnd(); Saved = 0; }
    else if (Do == TEXT("settle")) Wait = FMath::Max(1, FCString::Atoi(*A[1]));
    else if (Do == TEXT("frame")) { Shoot = true; Wait = 1; }
    else if (Do == TEXT("dump"))          // texture file: the imported picture itself
    {
        FImage Picture;
        auto* T = LoadObject<UTexture>(nullptr, *A[1]);
        if (!T || !T->Source.GetMipImage(Picture, 0) || !FImageUtils::SaveImageByExtension(*A[2], Picture)) Fail(TEXT("dump ") + A[1]);
        else SAY(TEXT("DUMP %s %d x %d"), *A[1], Picture.SizeX, Picture.SizeY);
    }
    else if (Do == TEXT("where"))
    {
        for (TActorIterator<AActor> It(World()); It; ++It)
        {
            FVector Center, Extent;
            It->GetActorBounds(false, Center, Extent);
            SAY(TEXT("WHERE %s | %s | loc %s | rot %s | scale %s | center %s | half %s"), *It->GetActorLabel(), *It->GetClass()->GetName(),
                *It->GetActorLocation().ToCompactString(), *It->GetActorRotation().ToCompactString(), *It->GetActorScale3D().ToCompactString(),
                *Center.ToCompactString(), *Extent.ToCompactString());
        }
    }
    else Fail(TEXT("unknown command ") + Do);
}

static void Save()
{
    TArray<FColor> Pixels;
    FViewport* Port = View->Viewport;
    const FIntPoint Size = Port->GetSizeXY();
    if (!Port->ReadPixels(Pixels) || Size != FIntPoint(1920, 1080)) { Fail(FString::Printf(TEXT("pixels %d x %d"), Size.X, Size.Y)); return; }
    const FString File = FString::Printf(TEXT("%s/%05d.png"), *Folder, Saved++);
    ++Writing;
    Async(EAsyncExecution::ThreadPool, [File, Size, Data = MoveTemp(Pixels)]() mutable
    {
        for (FColor& C : Data) C.A = 255;
        TArray64<uint8> Png;
        FImageUtils::PNGCompressImageArray(Size.X, Size.Y, Data, Png);
        if (!FFileHelper::SaveArrayToFile(Png, *File)) UE_LOG(LogTemp, Error, TEXT("STAGE not saved %s"), *File);
        --Writing;
    });
}

static bool Tick(float)
{
    static double Ready = 0;
    if (!GEditor || !GEditor->GetEditorWorldContext().World() || !FSlateApplication::IsInitialized()) return true;
    if (!Ready) Ready = FPlatformTime::Seconds() + 8;
    if (FPlatformTime::Seconds() < Ready) return true;
    static bool Clock = false;
    if (!Clock) { Clock = true; FApp::SetFixedDeltaTime(1. / 60.); FApp::SetUseFixedTimeStep(true); Pick(); }
    // While settling, wait for shaders and meshes: a shadow drawn before its shader exists stays empty.
    static double Since = 0;
    if (Wait > 1 && FAssetCompilingManager::Get().GetNumRemainingAssets() > 0)
    {
        if (!Since) Since = FPlatformTime::Seconds();
        if (FPlatformTime::Seconds() - Since < 900) { Redraw(); return true; }
    }
    else Since = 0;
    // The engine has drawn the state set at the end of the previous tick.
    if (Wait > 0 && --Wait > 0) { Redraw(); return true; }
    if (Shoot) { Shoot = false; Save(); }
    if (Writing > 24) { while (Writing > 8) FPlatformProcess::Sleep(.005f); }
    while (At < Lines.Num() && !Wait && !Bad) Run(Lines[At++]);
    Redraw();
    if ((At >= Lines.Num() && !Wait) || Bad)
    {
        while (Writing > 0) FPlatformProcess::Sleep(.01f);
        SAY(TEXT("STAGE %s"), Bad ? TEXT("FAILED") : TEXT("FINISHED"));
        FPlatformMisc::RequestExitWithStatus(false, Bad ? 3 : 0);
        return false;
    }
    return true;
}

class FYam : public IModuleInterface
{
    virtual void StartupModule() override
    {
        FString File;
        if (!FParse::Value(FCommandLine::Get(), TEXT("YamStage="), File)) return;
        if (!FFileHelper::LoadFileToStringArray(Lines, *File)) { UE_LOG(LogTemp, Error, TEXT("STAGE no script %s"), *File); return; }
        FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick), 0.f);
    }
};
IMPLEMENT_MODULE(FYam, Yam)
