// Films the level viewport of the Unreal editor from a script, one 60 Hz frame at a time.
// UnrealEditor.exe Yam.uproject -YamStage=<script.txt>; see viewport/film.py for the command list.
#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"
#include "AssetCompilingManager.h"
#include "Async/Async.h"
#include "Containers/Ticker.h"
#include "Editor.h"
#include "Editor/EditorPerformanceSettings.h"
#include "Editor/UnrealEdEngine.h"
#include "Landscape.h"
#include "LandscapeEdit.h"
#include "LandscapeEditLayer.h"
#include "LandscapeInfo.h"
#include "LandscapeLayerInfoObject.h"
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
#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/SkeletalMeshActor.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Misc/Base64.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Slate/SceneViewport.h"
#include "Framework/Docking/TabManager.h"
#include "Widgets/Input/SMenuAnchor.h"
#include "Widgets/SToolTip.h"
#include "Widgets/SWindow.h"
#include "Widgets/Text/STextBlock.h"
#include "UObject/StrongObjectPtr.h"
#include "UObject/UObjectIterator.h"
#include "UnrealEdGlobals.h"
#include "NiagaraActor.h"
#include "NiagaraComponent.h"
#include "NiagaraEmitter.h"
#include "NiagaraEmitterHandle.h"
#include "NiagaraExternalSystemEditorUtilities.h"
#include "NiagaraScript.h"
#include "NiagaraSimCache.h"
#include "NiagaraSimCacheFunctionLibrary.h"
#include "NiagaraSpriteRendererProperties.h"
#include "NiagaraSystem.h"
#include "NiagaraSystemInstance.h"
#include "NiagaraSystemInstanceController.h"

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
    // An editor in the background puts its own "not realtime" on top at every tick; then the level stands still and particles never start.
    // Changed in memory only, for this run.
    GetMutableDefault<UEditorPerformanceSettings>()->bThrottleCPUWhenNotForeground = false;
    static const FText Mine = FText::FromString(TEXT("Stage"));
    if (!View->HasRealtimeOverride(Mine)) View->AddRealtimeOverride(true, Mine);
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
        if (A.IsValidIndex(3)) M->bUsedWithNiagaraSprites = true;          // fourth word: Sprites
        Made.Add(A[1], TStrongObjectPtr<UMaterial>(M));
        return;
    }
    const auto* M = Made.Find(A[1]);
    if (!M) { Fail(TEXT("no material ") + A[1]); return; }
    if (Do == TEXT("node"))               // material node class [material function]
    {
        UClass* Class = LoadObject<UClass>(nullptr, *(TEXT("/Script/Engine.MaterialExpression") + A[3]));
        if (!Class) Class = LoadObject<UClass>(nullptr, *(TEXT("/Script/Landscape.MaterialExpression") + A[3]));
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
        const auto Pin = [](const FString& Name) { return Name == TEXT("-") ? FString() : Name.StartsWith(TEXT("Layer_")) ? Name.Replace(TEXT("_"), TEXT(" ")) : Name; };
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

// Niagara systems made from the engine's emitters and changed like in the editor (NiagaraExternalSystemEditorUtilities).
static TMap<FString, TStrongObjectPtr<UNiagaraSystem>> Effects;
static TArray<FString> Watched;                            // actors whose particles are written down for every saved frame

static UNiagaraComponent* Fountain(const FString& Name)
{
    AActor* Actor = Find(Name);
    auto* Component = Actor ? Actor->FindComponentByClass<UNiagaraComponent>() : nullptr;
    if (!Component) Fail(TEXT("no Niagara component ") + Name);
    return Component;
}

static void Effect(const TArray<FString>& A)
{
    using Api = UNiagaraExternalEditUtilities;
    const FString& Do = A[1];
    const auto N = [&A](int32 I) { return A.IsValidIndex(I) ? FCString::Atof(*A[I]) : 0.f; };
    const auto Spaced = [](const FString& S) { return S.Replace(TEXT("_"), TEXT(" ")); };
    const auto Report = [&A](const FNiagaraExternalEditContext& C) { for (const FText& E : C.Errors) Fail(FString::Join(A, TEXT(" ")) + TEXT(": ") + E.ToString()); };
    if (Do == TEXT("new"))                // fx new system
    {
        static int32 Count = 0;
        FNiagaraExternalEditContext C;
        auto* S = Api::CreateNiagaraSystem(FString::Printf(TEXT("%s_%d"), *A[2], ++Count), TEXT("/Game/Stage"), nullptr, C);
        Report(C);
        if (S) Effects.Add(A[2], TStrongObjectPtr<UNiagaraSystem>(S));
        return;
    }
    if (Do == TEXT("restart")) { if (auto* X = Fountain(A[2])) { X->ReinitializeSystem(); X->Activate(true); } return; }
    if (Do == TEXT("stop")) { if (auto* X = Fountain(A[2])) { if (A.IsValidIndex(3)) X->DeactivateImmediate(); else X->Deactivate(); } return; }
    if (Do == TEXT("watch")) { Watched.AddUnique(A[2]); return; }
    if (Do == TEXT("state"))              // fx state actor: why does it (not) run
    {
        auto* X = Fountain(A[2]);
        if (!X) return;
        UNiagaraSystem* S = X->GetAsset();
        SAY(TEXT("FX state %s: active %d registered %d complete %d tick %d instance %d execution %d requested %d | asset %s ready %d waiting %d allowed %d | world time %.2f"), *A[2], X->IsActive(), X->IsRegistered(), X->IsComplete(),
            X->IsComponentTickEnabled(), X->GetSystemInstanceController().IsValid(), (int32)X->GetExecutionState(), (int32)X->GetRequestedExecutionState(), *GetNameSafe(S), S && S->IsReadyToRun(), S && S->HasOutstandingCompilationRequests(true),
            S && S->IsAllowedByScalability(), World()->GetTimeSeconds());
        if (auto Controller = X->GetSystemInstanceController())
            if (const FNiagaraSystemInstance* I = Controller->GetSystemInstance_Unsafe()) SAY(TEXT("FX state run: realtime %d state %d age %.2f ticks %d"), View->IsRealtime(), (int32)I->SystemInstanceState, I->GetAge(), I->GetTickCount());
        if (S) for (const FNiagaraEmitterHandle& H : S->GetEmitterHandles())
            if (const auto* Data = H.GetEmitterData()) SAY(TEXT("FX state emitter %s: enabled %d ready %d allowed %d"), *H.GetName().ToString(), H.GetIsEnabled(), Data->IsReadyToRun(), Data->IsAllowedByScalability());
        return;
    }
    if (Do == TEXT("place"))              // fx place actor system x y z pitch yaw roll
    {
        const auto* S = Effects.Find(A[3]);
        if (!S) { Fail(TEXT("no system ") + A[3]); return; }
        auto* Actor = World()->SpawnActor<ANiagaraActor>(FVector(N(4), N(5), N(6)), FRotator(N(7), N(8), N(9)));
        Actor->SetActorLabel(A[2]);
        Actor->GetNiagaraComponent()->SetAsset(S->Get());
        Actor->GetNiagaraComponent()->Activate(true);
        Known.Add(A[2], Actor);
        return;
    }
    const auto* Kept = Effects.Find(A[2]);
    if (!Kept) { Fail(TEXT("no system ") + A[2]); return; }
    UNiagaraSystem* System = Kept->Get();
    if (Do == TEXT("compile"))
    {
        System->RequestCompile(true);
        System->WaitForCompilationComplete(true, false);
        FNiagaraExternalEditContext C(System);
        FNiagaraExt_SystemCompileState State;
        Api::GetSystemCompileState(System, State, C);
        Report(C);
        for (const auto& X : State.Scripts) for (const auto& E : X.CompileEvents) SAY(TEXT("FX compile %s %s: %s"), *X.EmitterName.ToString(), *X.ScriptName.ToString(), *E.Message);
        if (State.bHasErrors) Fail(TEXT("the system does not compile: ") + A[2]);
        return;
    }
    const FName Emitter(*A[3]);
    if (Do == TEXT("emitter"))            // fx emitter system name asset
    {
        FNiagaraExternalEditContext C(System);
        FNiagaraExt_EmitterTopology T;
        Api::AddEmitter(LoadObject<UNiagaraEmitter>(nullptr, *A[4]), Emitter, T, C);
        Report(C);
        return;
    }
    if (Do == TEXT("sprite") || Do == TEXT("seed"))          // fx sprite system emitter material | @material;  fx seed system emitter number
    {
        for (FNiagaraEmitterHandle& H : System->GetEmitterHandles())
        {
            if (H.GetName() != Emitter) continue;
            FVersionedNiagaraEmitterData* Data = H.GetEmitterData();
            if (Do == TEXT("seed")) { Data->bDeterminism = true; Data->RandomSeed = FCString::Atoi(*A[4]); return; }
            const auto* Own = Made.Find(A[4].Mid(1));
            auto* Material = A[4][0] == TEXT('@') ? (Own ? Own->Get() : nullptr) : LoadObject<UMaterialInterface>(nullptr, *A[4]);
            for (UNiagaraRendererProperties* R : Data->GetRenderers())
                if (auto* Sprite = Cast<UNiagaraSpriteRendererProperties>(R)) { SAY(TEXT("FX sprite was %s"), *GetPathNameSafe(Sprite->Material)); if (Material) Sprite->Material = Material; }
            return;
        }
        Fail(TEXT("no emitter ") + A[3]);
        return;
    }
    if (Do == TEXT("dump"))               // fx dump system emitter: every module with its values
    {
        const FNiagaraExt_StackItemReference Ref(System, Emitter);
        FNiagaraExternalEditContext C(Ref);
        FNiagaraExt_EmitterTopology T;
        Api::GetEmitterTopology(Ref, T, C);
        FString Text;
        FNiagaraExt_EmitterTopology::StaticStruct()->ExportText(Text, &T, nullptr, nullptr, PPF_None, nullptr);
        SAY(TEXT("FX topology %s"), *Text);
        TArray<FNiagaraExt_ModuleInputValues> All;
        Api::GetEmitterInputValues(Ref, All, C);
        for (const auto& M : All) for (const auto& I : M.Inputs)
        {
            FString Value;
            if (I.Value.IsValid()) I.Value.GetScriptStruct()->ExportText(Value, I.Value.GetMemory(), nullptr, nullptr, PPF_None, nullptr);
            SAY(TEXT("FX %s | %s | %s %s"), *M.ModuleName.ToString(), *I.Name.ToString(), I.Value.IsValid() ? *I.Value.GetScriptStruct()->GetName() : TEXT("-"), *Value);
        }
        Report(C);
        return;
    }
    if (Do == TEXT("grow"))               // fx grow system emitter amount [second]: the lesson's own module, adds to the sprite size at every update (second: per second)
    {
        const FName Script(TEXT("ParticleUpdateScript"));
        const FNiagaraExt_StackItemReference Where(System, Emitter, Script);
        FNiagaraExternalEditContext C(Where);
        FNiagaraExt_SetParameterEntry Entry;
        Entry.Variable.Name = TEXT("Particles.SpriteSize");
        Entry.Variable.Type = FNiagaraTypeDefinition::GetVec2Def();
        const FVector2f Ten(10.f, 10.f);
        Entry.DefaultValue.InitializeAs(FNiagaraTypeDefinition::GetVec2Struct(), reinterpret_cast<const uint8*>(&Ten));
        FNiagaraExt_ModuleTopology T;
        Api::AddSetParametersModule(Where, {Entry}, T, C);
        if (!T.Inputs.Num()) { Report(C); Fail(TEXT("nothing was added to ") + A[3]); return; }
        FNiagaraExt_StackItemReference Input(System, Emitter, Script, T.ModuleName);
        Input.InputNameStack.Add(T.Inputs[0].Name);
        FNiagaraExt_StackInputValue Sum;
        Sum.InitializeAs<FNiagaraExt_StackInputData_HlslExpression>().HlslExpression = FString::Printf(TEXT("Particles.SpriteSize + float2(%f, %f)%s"), N(4), N(4), A.IsValidIndex(5) ? TEXT(" * Engine.DeltaTime") : TEXT(""));
        Api::SetStackInputData(Input, Sum, C);
        Report(C);
        return;
    }
    // the rest names a module: system emitter script module ...
    FNiagaraExt_StackItemReference Ref(System, Emitter, FName(*A[4]), A.IsValidIndex(5) ? FName(*A[5]) : NAME_None);
    if (Do == TEXT("module")) { FNiagaraExternalEditContext C(Ref); Api::SetModuleEnabled(Ref, N(6) != 0, C); Report(C); return; }
    if (Do == TEXT("add"))                // fx add system emitter script module asset (the name is given by Niagara)
    {
        Ref.ModuleName = NAME_None;
        FNiagaraExternalEditContext C(Ref);
        FNiagaraExt_ModuleTopology T;
        Api::AddModule(Ref, LoadObject<UNiagaraScript>(nullptr, *A[5]), T, C);
        Report(C);
        return;
    }
    TArray<FString> Inputs;
    A[6].ParseIntoArray(Inputs, TEXT("/"));
    for (const FString& X : Inputs) Ref.InputNameStack.Add(FName(*Spaced(X)));
    FNiagaraExternalEditContext C(Ref);
    FNiagaraExt_StackInputValue Value;
    if (Do == TEXT("read"))               // fx read system emitter script module input[/inner]
    {
        FNiagaraExt_StackInputTopology T;
        Api::GetStackInputTopology(Ref, T, C);
        Api::GetStackInputData(Ref, Value, C);
        FString Text, All;
        if (Value.IsValid()) Value.GetScriptStruct()->ExportText(Text, Value.GetMemory(), nullptr, nullptr, PPF_None, nullptr);
        if (UEnum* Enum = T.Type.GetEnum()) for (int32 I = 0; I < Enum->NumEnums() - 1; ++I) All += Enum->GetDisplayNameTextByIndex(I).ToString() + TEXT(" | ");
        SAY(TEXT("FX read %s %s = %s %s"), *A[5], *A[6], *Text, *All);
        Report(C);
        return;
    }
    if (Do == TEXT("dynamic"))            // fx dynamic system emitter script module input[/inner] asset
    {
        auto* Asset = LoadObject<UNiagaraScript>(nullptr, *A[7]);
        if (!Asset) { Fail(TEXT("no dynamic input ") + A[7]); return; }
        Value.InitializeAs<FNiagaraExt_StackInputData_DynamicInput>().DynamicInputAsset = Asset;
    }
    else if (Do == TEXT("value"))         // fx value system emitter script module input[/inner] numbers | name of an enum value | true | false
    {
        FNiagaraExt_StackInputTopology T;
        Api::GetStackInputTopology(Ref, T, C);
        if (UEnum* Enum = T.Type.GetEnum())
        {
            auto& E = Value.InitializeAs<FNiagaraExt_StackInputData_Enum>();
            E.Enum = Enum;
            FString Known2;
            for (int32 I = 0; I < Enum->NumEnums() - 1; ++I)
            {
                const FString Shown = Enum->GetDisplayNameTextByIndex(I).ToString();
                Known2 += Shown + TEXT(" | ");
                if (Shown == Spaced(A[7])) E.EnumName = Enum->GetNameByIndex(I);
            }
            if (E.EnumName.IsNone()) { Fail(A[7] + TEXT(" is not one of ") + Known2); return; }
        }
        else if (T.Type == FNiagaraTypeDefinition::GetBoolDef()) Value.InitializeAs<FNiagaraBool>().SetValue(A[7] == TEXT("true"));
        else if (T.Type == FNiagaraTypeDefinition::GetIntDef()) Value.InitializeAs<FNiagaraInt32>().Value = FCString::Atoi(*A[7]);
        else if (UScriptStruct* Struct = T.Type.GetScriptStruct())
        {
            Value.InitializeAs(Struct);
            for (int32 I = 0; I < Struct->GetStructureSize() / 4; ++I) reinterpret_cast<float*>(Value.GetMutableMemory())[I] = N(7 + I);
        }
        else { Fail(TEXT("unknown type of ") + A[6]); return; }
    }
    else if (Do == TEXT("curve"))         // fx curve system emitter script module input/inner cubic|linear time value time value ...
    {
        FString Keys;
        for (int32 I = 8; I + 1 < A.Num(); I += 2)
            Keys += FString::Printf(TEXT("%s{\"interpMode\":\"%s\",\"tangentMode\":\"RCTM_Auto\",\"tangentWeightMode\":\"RCTWM_WeightedNone\",\"time\":%s,\"value\":%s,\"arriveTangent\":0,\"arriveTangentWeight\":0,\"leaveTangent\":0,\"leaveTangentWeight\":0}"),
                I > 8 ? TEXT(",") : TEXT(""), A[7] == TEXT("linear") ? TEXT("RCIM_Linear") : TEXT("RCIM_Cubic"), *A[I], *A[I + 1]);
        Value.InitializeAs<FNiagaraExt_StackInputData_DataInterface>().PropertyValues = FString::Printf(TEXT("{\"Curve\":{\"keys\":[%s]}}"), *Keys);
    }
    else { Fail(TEXT("unknown fx command ") + Do); return; }
    Api::SetStackInputData(Ref, Value, C);
    Report(C);
}

// One line per watched actor: frame, actor, emitter, then for each particle id age lifetime x y z size alpha
static void Note(int32 Frame)
{
    FString Text;
    for (const FString& Name : Watched)
    {
        AActor* Actor = Find(Name);
        auto* Component = Actor ? Actor->FindComponentByClass<UNiagaraComponent>() : nullptr;
        if (!Component) continue;
        UNiagaraSimCache* Cache = UNiagaraSimCacheFunctionLibrary::CreateNiagaraSimCache(World());
        UNiagaraSimCache* Out = nullptr;
        if (!UNiagaraSimCacheFunctionLibrary::CaptureNiagaraSimCacheImmediate(Cache, FNiagaraSimCacheCreateParameters(), Component, Out, false) || !Out) { Text += FString::Printf(TEXT("%d %s -\n"), Frame, *Name); continue; }
        for (const FName& Emitter : Out->GetEmitterNames())
        {
            TArray<FVector> Position; TArray<float> Age, Life; TArray<FVector2D> Size; TArray<int32> Id; TArray<FLinearColor> Color;
            Out->ReadPositionAttribute(Position, TEXT("Position"), Emitter);
            Out->ReadFloatAttribute(Age, TEXT("Age"), Emitter);
            Out->ReadFloatAttribute(Life, TEXT("Lifetime"), Emitter);
            Out->ReadVector2Attribute(Size, TEXT("SpriteSize"), Emitter);
            Out->ReadIntAttribute(Id, TEXT("UniqueID"), Emitter);
            Out->ReadColorAttribute(Color, TEXT("Color"), Emitter);
            Text += FString::Printf(TEXT("%d %s %s"), Frame, *Name, *Emitter.ToString());
            for (int32 I = 0; I < Position.Num(); ++I)
                Text += FString::Printf(TEXT(" %d,%.4f,%.4f,%.1f,%.1f,%.1f,%.1f,%.3f"), Id.IsValidIndex(I) ? Id[I] : -1, Age.IsValidIndex(I) ? Age[I] : -1.f, Life.IsValidIndex(I) ? Life[I] : -1.f,
                    Position[I].X, Position[I].Y, Position[I].Z, Size.IsValidIndex(I) ? Size[I].X : -1., Color.IsValidIndex(I) ? Color[I].A : -1.f);
            Text += TEXT("\n");
        }
    }
    if (Text.Len()) FFileHelper::SaveStringToFile(Text, *(Folder / TEXT("particles.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
}

// Landscapes, made like with the Create button of the Landscape mode. The take computes the heights and the layer weights.
struct FGround { TWeakObjectPtr<ALandscape> Actor; FIntPoint Size = FIntPoint::ZeroValue; TMap<FString, TStrongObjectPtr<ULandscapeLayerInfoObject>> Layers; };
static TMap<FString, FGround> Grounds;

static void Ground(const TArray<FString>& A)
{
    const FString& Do = A[1];
    const auto I = [&A](int32 K) { return A.IsValidIndex(K) ? FCString::Atoi(*A[K]) : 0; };
    const auto N = [&A](int32 K) { return A.IsValidIndex(K) ? FCString::Atod(*A[K]) : 0.; };
    if (Do == TEXT("new"))                // land new name quads sections countX countY  x y z (its middle)  sx sy sz
    {
        FGround G;
        const int32 Quads = I(3), Sections = I(4);
        G.Size = FIntPoint(I(5) * Quads * Sections + 1, I(6) * Quads * Sections + 1);
        const FVector Scale(N(10), N(11), N(12));
        auto* L = World()->SpawnActor<ALandscape>(FVector(N(7) - (G.Size.X - 1) * Scale.X / 2, N(8) - (G.Size.Y - 1) * Scale.Y / 2, N(9)), FRotator::ZeroRotator);
        L->SetActorLabel(A[2]);
        L->SetActorRelativeScale3D(Scale);
        TMap<FGuid, TArray<uint16>> Heights;
        TMap<FGuid, TArray<FLandscapeImportLayerInfo>> Weights;
        Heights.Add(FGuid()).Init(32768, G.Size.X * G.Size.Y);
        Weights.Add(FGuid());
        L->Import(FGuid::NewGuid(), 0, 0, G.Size.X - 1, G.Size.Y - 1, Sections, Quads, Heights, nullptr, Weights, ELandscapeImportAlphamapType::Additive, TArrayView<const FLandscapeLayer>());
        L->GetLandscapeInfo()->UpdateLayerInfoMap(L);
        if (!L->GetEditLayersConst().Num()) L->CreateDefaultLayer();
        G.Actor = L;
        Grounds.Add(A[2], MoveTemp(G));
        Known.Add(A[2], L);
        return;
    }
    FGround* G = Grounds.Find(A[2]);
    ALandscape* L = G ? G->Actor.Get() : nullptr;
    if (!L) { Fail(TEXT("no landscape ") + A[2]); return; }
    ULandscapeInfo* Info = L->GetLandscapeInfo();
    if (Do == TEXT("material"))           // land material name asset | @material made by this script
    {
        const auto* Own = Made.Find(A[3].Mid(1));
        auto* Material = A[3][0] == TEXT('@') ? (Own ? Own->Get() : nullptr) : LoadObject<UMaterialInterface>(nullptr, *A[3]);
        if (!Material) { Fail(TEXT("material ") + A[3]); return; }
        FProperty* Property = L->GetClass()->FindPropertyByName(TEXT("LandscapeMaterial"));
        L->PreEditChange(Property);
        L->LandscapeMaterial = Material;
        FPropertyChangedEvent Event(Property);
        L->PostEditChangeProperty(Event);
    }
    else if (Do == TEXT("layer"))         // land layer name Grass none|advanced: its layer info, with the Blend Method of 5.8
    {
        auto* Layer = NewObject<ULandscapeLayerInfoObject>(GetTransientPackage(), MakeUniqueObjectName(GetTransientPackage(), ULandscapeLayerInfoObject::StaticClass(), *(A[3] + TEXT("_LayerInfo"))), RF_Public);
        Layer->SetLayerName(*A[3], false);
        Layer->SetBlendMethod(A[4] == TEXT("none") ? ELandscapeTargetLayerBlendMethod::None : ELandscapeTargetLayerBlendMethod::PremultipliedAlphaBlending, false);
        Info->CreateTargetLayerSettingsFor(Layer);
        if (L->HasTargetLayer(FName(*A[3]))) L->UpdateTargetLayer(FName(*A[3]), FLandscapeTargetLayerSettings(Layer));
        else L->AddTargetLayer(FName(*A[3]), FLandscapeTargetLayerSettings(Layer));
        Info->UpdateLayerInfoMap(L);
        G->Layers.Add(A[3], TStrongObjectPtr<ULandscapeLayerInfoObject>(Layer));
    }
    else if (Do == TEXT("height") || Do == TEXT("weight"))          // land height name data | land weight name layer data: base64 of zlib of uint16 | uint8
    {
        const bool bHeight = Do == TEXT("height");
        TArray<uint8> Packed, Raw;
        Raw.SetNumUninitialized(G->Size.X * G->Size.Y * (bHeight ? 2 : 1));
        if (!FBase64::Decode(A[bHeight ? 3 : 4], Packed) || !FCompression::UncompressMemory(NAME_Zlib, Raw.GetData(), Raw.Num(), Packed.GetData(), Packed.Num())) { Fail(TEXT("ground data of ") + A[2]); return; }
        const auto* Layer = bHeight ? nullptr : G->Layers.Find(A[3]);
        if (!bHeight && !Layer) { Fail(TEXT("no layer ") + A[3]); return; }
        const int32 X = G->Size.X - 1, Y = G->Size.Y - 1;
        {
            FScopedSetLandscapeEditingLayer Scope(L, L->GetEditLayerConst(0)->GetGuid(), [L] { L->RequestLayersContentUpdate(ELandscapeLayerUpdateMode::Update_All); });
            if (bHeight) { FHeightmapAccessor<false> Data(Info); Data.SetData(0, 0, X, Y, reinterpret_cast<const uint16*>(Raw.GetData())); Data.Flush(); }
            else { TAlphamapAccessor<false> Data(Info, Layer->Get()); Data.SetData(0, 0, X, Y, Raw.GetData(), ELandscapeLayerPaintingRestriction::None); Data.Flush(); }
        }
        L->ForceUpdateLayersContent();
    }
    else Fail(TEXT("unknown land command ") + Do);
}

// People made of bones (lessons 5.3 and 5.4). `new`: plays animations; `doll`: its bones are turned one by one.
static void Person(const TArray<FString>& A)
{
    const FString& Do = A[1];
    const auto N = [&A](int32 I, double Default = 0.) { return A.IsValidIndex(I) ? FCString::Atod(*A[I]) : Default; };
    if (Do == TEXT("new") || Do == TEXT("doll"))          // body new|doll name mesh  x y z  pitch yaw roll
    {
        auto* Mesh = LoadObject<USkeletalMesh>(nullptr, *A[3]);
        if (!Mesh) { Fail(TEXT("skeletal mesh ") + A[3]); return; }
        const FVector Where(N(4), N(5), N(6));
        const FRotator Turn(N(7), N(8), N(9));
        AActor* Actor = nullptr;
        if (Do == TEXT("new"))
        {
            auto* Walker = World()->SpawnActor<ASkeletalMeshActor>(Where, Turn);
            Walker->GetSkeletalMeshComponent()->SetMobility(EComponentMobility::Movable);
            Walker->GetSkeletalMeshComponent()->SetSkeletalMeshAsset(Mesh);
            Actor = Walker;
        }
        else
        {
            Actor = World()->SpawnActor<AActor>();
            auto* Doll = NewObject<UPoseableMeshComponent>(Actor, TEXT("Doll"));
            Actor->SetRootComponent(Doll);
            Doll->SetMobility(EComponentMobility::Movable);
            Doll->SetSkinnedAssetAndUpdate(Mesh);
            Doll->RegisterComponent();
            Actor->SetActorLocationAndRotation(Where, Turn);
        }
        Actor->SetActorLabel(A[2]);
        Known.Add(A[2], Actor);
        return;
    }
    AActor* Actor = Find(A[2]);
    if (!Actor) return;
    if (Do == TEXT("turn"))               // body turn name bone  pitch yaw roll: on top of the reference pose, in the bone's own axes
    {
        auto* Doll = Actor->FindComponentByClass<UPoseableMeshComponent>();
        const int32 I = Doll ? Doll->GetBoneIndex(*A[3]) : INDEX_NONE;
        if (I == INDEX_NONE) { Fail(TEXT("bone ") + A[3]); return; }
        const FTransform& Rest = Doll->GetSkinnedAsset()->GetRefSkeleton().GetRefBonePose()[I];
        Doll->BoneSpaceTransforms[I] = Rest;
        Doll->BoneSpaceTransforms[I].SetRotation(Rest.GetRotation() * FRotator(N(4), N(5), N(6)).Quaternion());
        Doll->MarkRefreshTransformDirty();
        Doll->RefreshBoneTransforms();
        return;
    }
    auto* Body = Actor->FindComponentByClass<USkeletalMeshComponent>();
    if (!Body) { Fail(TEXT("no body ") + A[2]); return; }
    const auto Pose = [Body](UAnimSequence* Anim, float Time)
    {
        if (Body->GetAnimationMode() != EAnimationMode::AnimationSingleNode) Body->SetAnimationMode(EAnimationMode::AnimationSingleNode);
        auto* Player = Body->GetSingleNodeInstance();
        if (!Player || Player->GetAnimationAsset() != Anim) Body->SetAnimation(Anim);
        Body->SetPosition(Time, false);
        Body->TickAnimation(0.f, false);
        Body->RefreshBoneTransforms();
        Body->RefreshFollowerComponents();
        Body->UpdateComponentToWorld();
        Body->FinalizeBoneTransform();
        Body->MarkRenderTransformDirty();
        Body->MarkRenderDynamicDataDirty();
    };
    auto* Anim = A[3] == TEXT("-") ? nullptr : LoadObject<UAnimSequence>(nullptr, *A[3]);
    if (!Anim && A[3] != TEXT("-")) { Fail(TEXT("animation ") + A[3]); return; }
    if (Do == TEXT("pose")) Pose(Anim, N(4));          // body pose name animation|- seconds
    else if (Do == TEXT("bones"))         // body bones name animation|- pictures-per-second file: every bone in the space of the mesh
    {
        const FReferenceSkeleton& Bones = Body->GetSkeletalMeshAsset()->GetRefSkeleton();
        const double Length = Anim ? Anim->GetPlayLength() : 0.;
        FString Out = FString::Printf(TEXT("{\"length\": %.6f, \"root_motion\": %s, \"bones\": ["), Length, Anim && Anim->bEnableRootMotion ? TEXT("true") : TEXT("false"));
        for (int32 I = 0; I < Bones.GetNum(); ++I) Out += FString::Printf(TEXT("%s[\"%s\", %d]"), I ? TEXT(", ") : TEXT(""), *Bones.GetBoneName(I).ToString(), Bones.GetParentIndex(I));
        Pose(Anim, 0.f);
        Out += TEXT("], \"turns\": [");          // which way the axes of every bone point in the first pose, in the space of the mesh
        for (int32 I = 0; I < Bones.GetNum(); ++I)
        {
            const FQuat Q = Body->GetSocketTransform(Bones.GetBoneName(I), RTS_Component).GetRotation();
            Out += FString::Printf(TEXT("%s[%.5f, %.5f, %.5f, %.5f]"), I ? TEXT(", ") : TEXT(""), Q.X, Q.Y, Q.Z, Q.W);
        }
        Out += TEXT("], \"poses\": [");
        const int32 Count = FMath::FloorToInt(Length * N(4)) + 1;
        for (int32 K = 0; K < Count; ++K)
        {
            Pose(Anim, K / N(4, 60));
            Out += K ? TEXT(",\n[") : TEXT("\n[");
            for (int32 I = 0; I < Bones.GetNum(); ++I)
            {
                const FVector P = Body->GetSocketTransform(Bones.GetBoneName(I), RTS_Component).GetLocation();
                Out += FString::Printf(TEXT("%s[%.2f, %.2f, %.2f]"), I ? TEXT(", ") : TEXT(""), P.X, P.Y, P.Z);
            }
            Out += TEXT("]");
        }
        Out += TEXT("]}\n");
        if (!FFileHelper::SaveStringToFile(Out, *A[5])) Fail(TEXT("cannot write ") + A[5]);
        SAY(TEXT("BONES %s length %f poses %d"), *A[3], Length, Count);
    }
    else Fail(TEXT("unknown body command ") + Do);
}

// --- the editor's own windows: pictures of toolbars and menus ------------------------------------
// ui free                 the level viewport takes the size of its panel again (films force 1920 x 1080)
// ui size w h [x y]       size of the editor window, and where its corner sits on the screen (menus must fit on the screen)
// ui alone                hides every other top-level window (floating windows of the saved layout); nothing is saved
// ui windows              every window with its place and size
// ui tree file            every visible widget: index, depth, type, place, size, text, tool tip
// ui open index           opens the menu of a combo button or menu anchor (index from the tree)
// ui click x y [right]    a mouse press and release at a point of the screen (as in the tree), on a menu there or else the editor window
// ui move x y             the mouse moves there (opens a submenu after some ticks)
// ui wheel x y turns      the mouse wheel over a point (scrolls a long menu; down is negative)
// ui close                closes every menu
// ui shot folder name     every visible window as name-<n>.png, its place in the log
static void UiWindows(TArray<TSharedRef<SWindow>>& Out)
{
    Out = FSlateApplication::Get().GetTopLevelWindows();
    for (int32 I = 0; I < Out.Num(); ++I) { TSharedRef<SWindow> Cur = Out[I]; Out.Append(Cur->GetChildWindows()); }
}

static void UiWalk(const TSharedRef<SWidget>& W, int32 Depth, TArray<TPair<TSharedRef<SWidget>, int32>>& Out)
{
    if (!W->GetVisibility().IsVisible()) return;
    Out.Emplace(W, Depth);
    if (FChildren* C = W->GetAllChildren()) for (int32 I = 0; I < C->Num(); ++I) UiWalk(C->GetChildAt(I), Depth + 1, Out);
}

static void UiAll(TArray<TPair<TSharedRef<SWidget>, int32>>& Out)
{
    TArray<TSharedRef<SWindow>> Ws;
    UiWindows(Ws);
    for (const TSharedRef<SWindow>& W : Ws) if (W->IsVisible()) UiWalk(W, 0, Out);
}

static void UiPress(const FVector2D P, const bool bRight)
{
    FSlateApplication& App = FSlateApplication::Get();
    const FKey Key = bRight ? EKeys::RightMouseButton : EKeys::LeftMouseButton;
    TSet<FKey> None, Down;
    Down.Add(Key);
    App.ProcessMouseMoveEvent(FPointerEvent(0, P, P, None, EKeys::Invalid, 0, FModifierKeysState()));
    TSharedPtr<FGenericWindow> Native;
    TArray<TSharedRef<SWindow>> Ws;
    UiWindows(Ws);
    const TSharedPtr<SWindow> Main = FGlobalTabmanager::Get()->GetRootWindow();
    for (const TSharedRef<SWindow>& W : Ws)          // a menu under the point, else the main window: other floating windows of the saved layout are never meant
    {
        const FVector2D Pos(W->GetPositionInScreen()), Size(W->GetSizeInScreen());
        const bool bMenu = W->GetType() == EWindowType::Menu;
        if (!W->IsVisible() || !(bMenu || W == Main) || P.X < Pos.X || P.Y < Pos.Y || P.X >= Pos.X + Size.X || P.Y >= Pos.Y + Size.Y) continue;
        Native = W->GetNativeWindow();          // the last one is the topmost: menus come after their owner
    }
    App.ProcessMouseButtonDownEvent(Native, FPointerEvent(0, P, P, Down, Key, 0, FModifierKeysState()));
    App.ProcessMouseButtonUpEvent(FPointerEvent(0, P, P, None, Key, 0, FModifierKeysState()));
}

static void Ui(const TArray<FString>& A)
{
    const FString Do = A.IsValidIndex(1) ? A[1] : FString();
    const auto N = [&A](int32 I) { return A.IsValidIndex(I) ? FCString::Atod(*A[I]) : 0.; };
    if (Do == TEXT("free")) { if (View && View->Viewport) static_cast<FSceneViewport*>(View->Viewport)->SetFixedViewportSize(0, 0); }
    else if (Do == TEXT("size"))
    {
        if (TSharedPtr<SWindow> Main = FGlobalTabmanager::Get()->GetRootWindow()) { Main->MoveWindowTo(FVector2D(N(4), N(5))); Main->Resize(FVector2D(N(2), N(3))); }
    }
    else if (Do == TEXT("alone"))         // floating windows of the saved layout lie over the screen and would take the clicks: hide them for this run
    {
        const TSharedPtr<SWindow> Main = FGlobalTabmanager::Get()->GetRootWindow();
        for (const TSharedRef<SWindow>& W : FSlateApplication::Get().GetTopLevelWindows()) if (W != Main && W->IsVisible()) W->HideWindow();
    }
    else if (Do == TEXT("windows"))
    {
        TArray<TSharedRef<SWindow>> Ws;
        UiWindows(Ws);
        for (const TSharedRef<SWindow>& W : Ws)
            SAY(TEXT("UI WINDOW %s | visible %d | at %s | size %s"), *W->GetTitle().ToString(), W->IsVisible() ? 1 : 0, *FVector2D(W->GetPositionInScreen()).ToString(), *FVector2D(W->GetSizeInScreen()).ToString());
    }
    else if (Do == TEXT("tree"))
    {
        TArray<TPair<TSharedRef<SWidget>, int32>> All;
        UiAll(All);
        FString Out;
        for (int32 I = 0; I < All.Num(); ++I)
        {
            const TSharedRef<SWidget>& W = All[I].Key;
            const FGeometry& G = W->GetTickSpaceGeometry();
            const FVector2D Pos(G.GetAbsolutePosition()), Size(G.GetAbsoluteSize());
            FString Text, Tip;
            if (W->GetType() == FName(TEXT("STextBlock"))) Text = StaticCastSharedRef<STextBlock>(W)->GetText().ToString();
            if (TSharedPtr<IToolTip> T = W->GetToolTip()) if (T->AsWidget()->GetType() == FName(TEXT("SToolTip"))) Tip = StaticCastSharedRef<SToolTip>(T->AsWidget())->GetTextTooltip().ToString();
            Out += FString::Printf(TEXT("%d\t%d\t%s\t%.0f\t%.0f\t%.0f\t%.0f\t%s\t%s\t%s\n"), I, All[I].Value, *W->GetType().ToString(), Pos.X, Pos.Y, Size.X, Size.Y,
                                   *W->GetTag().ToString(), *Text.Replace(TEXT("\n"), TEXT(" ")).Replace(TEXT("\t"), TEXT(" ")), *Tip.Replace(TEXT("\n"), TEXT(" ")).Replace(TEXT("\t"), TEXT(" ")));
        }
        if (!A.IsValidIndex(2) || !FFileHelper::SaveStringToFile(Out, *A[2], FFileHelper::EEncodingOptions::ForceUTF8)) Fail(TEXT("ui tree"));
        else SAY(TEXT("UI TREE %d widgets"), All.Num());
    }
    else if (Do == TEXT("open"))
    {
        TArray<TPair<TSharedRef<SWidget>, int32>> All;
        UiAll(All);
        const int32 I = FCString::Atoi(*A[2]);
        if (!All.IsValidIndex(I)) { Fail(TEXT("ui open: no such widget")); return; }
        const FName Type = All[I].Key->GetType();
        if (Type != FName(TEXT("SComboButton")) && Type != FName(TEXT("SMenuAnchor"))) { Fail(TEXT("ui open: ") + Type.ToString()); return; }
        StaticCastSharedRef<SMenuAnchor>(All[I].Key)->SetIsOpen(true, false);
    }
    else if (Do == TEXT("click")) UiPress(FVector2D(N(2), N(3)), A.IsValidIndex(4));
    else if (Do == TEXT("move"))
    {
        const FVector2D P(N(2), N(3));
        TSet<FKey> None;
        FSlateApplication::Get().ProcessMouseMoveEvent(FPointerEvent(0, P, P, None, EKeys::Invalid, 0, FModifierKeysState()));
    }
    else if (Do == TEXT("wheel"))         // x y turns (down is negative)
    {
        const FVector2D P(N(2), N(3));
        TSet<FKey> None;
        for (int32 I = 0; I < FMath::Abs(FMath::RoundToInt(N(4))); ++I)
            FSlateApplication::Get().ProcessMouseWheelOrGestureEvent(FPointerEvent(0, P, P, None, EKeys::Invalid, N(4) < 0 ? -1.f : 1.f, FModifierKeysState()), nullptr);
    }
    else if (Do == TEXT("close")) FSlateApplication::Get().DismissAllMenus();
    else if (Do == TEXT("shot"))
    {
        TArray<TSharedRef<SWindow>> Ws;
        UiWindows(Ws);
        int32 Count = 0;
        for (const TSharedRef<SWindow>& W : Ws)
        {
            const FVector2D Pos(W->GetPositionInScreen()), Size(W->GetSizeInScreen());
            if (!W->IsVisible() || Size.X < 8 || Size.Y < 8) continue;
            if (W->GetType() != EWindowType::Menu && W != FGlobalTabmanager::Get()->GetRootWindow()) continue;          // the editor and its open menus only
            TArray<FColor> Pixels;
            FIntVector Dim;
            if (!FSlateApplication::Get().TakeScreenshot(W, Pixels, Dim) || Pixels.Num() != Dim.X * Dim.Y) { SAY(TEXT("UI SHOT missed %s"), *W->GetTitle().ToString()); continue; }
            for (FColor& C : Pixels) C.A = 255;
            TArray64<uint8> Png;
            FImageUtils::PNGCompressImageArray(Dim.X, Dim.Y, Pixels, Png);
            const FString File = FString::Printf(TEXT("%s/%s-%d.png"), *A[2], *A[3], Count);
            if (!FFileHelper::SaveArrayToFile(Png, *File)) { Fail(TEXT("ui shot ") + File); return; }
            SAY(TEXT("UI SHOT %s-%d | at %.0f %.0f | size %d %d | %s"), *A[3], Count, Pos.X, Pos.Y, Dim.X, Dim.Y, *W->GetTitle().ToString());
            ++Count;
        }
    }
    else Fail(TEXT("unknown ui command ") + Do);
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
        Watched.Empty();
        Grounds.Empty();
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
    else if (Do == TEXT("fx")) Effect(A);
    else if (Do == TEXT("land")) Ground(A);
    else if (Do == TEXT("body")) Person(A);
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
    else if (Do == TEXT("ui")) Ui(A);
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
    if (Watched.Num()) Note(Saved);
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
