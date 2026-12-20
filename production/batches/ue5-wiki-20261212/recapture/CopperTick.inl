// The original lab used a continuous 30 Hz reel. Recreate each cue separately,
// with a 3-second preroll at 60 Hz. Only the requested section writes frames.
void ACopperMode::Tick(float deltaSeconds)
{
    Super::Tick(deltaSeconds);
    const int32 f = ++Frame - 181;
    const FString& Clip = LessonClip();
    const int32 Length = Clip == TEXT("c61") ? 360 : Clip == TEXT("c62") ? 420 :
                         Clip == TEXT("c63") ? 360 : Clip == TEXT("c64") ? 480 : 0;
    if (!Length || f >= Length)
    {
        if (!Length || f >= Length+5) FPlatformMisc::RequestExit(false);
        return;
    }

    if (f == -60 && (Clip == TEXT("c63") || Clip == TEXT("c64")))
    {
        Mywidget=CreateWidget<UMyWidget1>(Controller,UMyWidget1::StaticClass());
        Mywidget->AddToViewport();
        Mywidget->message=TEXT("Hello Widget!");
        if (Clip == TEXT("c64"))
        {
            SetCamera({-285,0,730},FRotator(-38.8,0,0),51);
            Mywidget->message=TEXT("Count:0");
            AddTriggers();
        }
    }
    if (f < 0) return;
    // Preserve time windows measured on the 30 Hz reference timeline.
    const auto Span = [f](int32 Start, int32 End){ return f >= 2*Start && f < 2*End; };
    if (Clip == TEXT("c61"))
    {
        if (f==0)
            UKismetSystemLibrary::PrintString(this,TEXT("This is Sample Message!"),true,true,FLinearColor(0.0f,0.66f,1.0f),2.f);
        if (Span(10,170)) Sphere->AddActorLocalOffset({100.f*deltaSeconds,0,0});
    }
    else if (Clip == TEXT("c62"))
    {
        // FRotator is Pitch, Yaw, Roll. The wiki exercise sets LOCAL X.
        // 72 active ticks at 10 degrees = two full turns in 1.2 seconds.
        if (f>=12 && f<84) Sphere->AddActorLocalRotation(FRotator(0,0,10));
        if (Span(75,95) || Span(151,171)) Camera->AddActorLocalOffset(FVector(0,5,0));
        if (Span(105,145)) Camera->AddActorLocalOffset(FVector(0,-5,0));
        if (Span(174,185)) Camera->AddActorLocalOffset(FVector(5,0,0));
        if (Span(191,202)) Camera->AddActorLocalOffset(FVector(-5,0,0));
    }
    else if (Clip == TEXT("c63"))
    {
        if (Span(6,50)) Camera->AddActorLocalOffset(FVector(0,-2,0));
        if (Span(51,139)) Camera->AddActorLocalOffset(FVector(0,2,0));
        if (Span(139,173)) Camera->AddActorLocalOffset(FVector(0,-2.5,0));
    }
    else
    {
        if (Span(7,39)) Sphere->AddActorLocalOffset(FVector(2.5,0,0));
        if (Span(39,75)) Sphere->AddActorLocalOffset(FVector(0,-2.5,0));
        if (Span(85,157)) Sphere->AddActorLocalOffset(FVector(0,2.5,0));
        if (Span(161,225)) Sphere->AddActorLocalOffset(FVector(-2.5,0,0));
        DisplayZones();
    }
    FScreenshotRequest::RequestScreenshot(LessonFrame(f),true,false);
    if (f%30==0 || f==Length-1)
    {
        UE_LOG(LogTemp,Display,TEXT("WIKI %s f=%d dt=%.6f sphere=%s turn=%s camera=%s widget=%s"),
            *Clip,f,deltaSeconds,*Sphere->GetActorLocation().ToString(),
            *Sphere->GetActorRotation().ToString(),*Camera->GetActorLocation().ToString(),
            Mywidget ? *Mywidget->Caption->GetText().ToString() : TEXT("--"));
    }
}
