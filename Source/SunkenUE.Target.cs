using UnrealBuildTool;
public class SunkenUETarget : TargetRules
{
    public SunkenUETarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("SunkenUE");
    }
}
