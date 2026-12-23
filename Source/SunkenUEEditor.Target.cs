using UnrealBuildTool;
public class SunkenUEEditorTarget : TargetRules
{
    public SunkenUEEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("SunkenUE");
    }
}
