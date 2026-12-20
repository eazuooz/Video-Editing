// Included after the original mode's headers in an isolated project copy.
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

static const FString& LessonClip()
{
    static const FString Clip = []{
        FString Value;
        FParse::Value(FCommandLine::Get(), TEXT("YYClip="), Value);
        return Value;
    }();
    return Clip;
}

static FString LessonFrame(int32 Index)
{
    static const FString Root = []{
        int32 Take = 0;
        FParse::Value(FCommandLine::Get(), TEXT("YYTake="), Take);
        checkf(Take > 0, TEXT("Specify -YYTake with the capture script"));
        return FPaths::ConvertRelativePathToFull(
            FPaths::ProjectDir()/TEXT("Takes")/FString::FromInt(Take)/TEXT("png"));
    }();
    return Root/FString::Printf(TEXT("%05d.png"), Index);
}
