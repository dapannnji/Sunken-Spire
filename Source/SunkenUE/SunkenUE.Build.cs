using UnrealBuildTool;
public class SunkenUE : ModuleRules
{
    public SunkenUE(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.NoPCHs;
        PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","SlateCore","ProceduralMeshComponent"});
    }
}
