# 沉没星环 · 深渊军团 0.32 | The Sunken Spire

一款基于 Unreal Engine 5.7 和 C++ 的 Windows 单人第一人称射击游戏。玩家穿过气闸，搭乘撤离艇，再到深渊王座斩断困住阿特拉斯的三条锁链。

![阿特拉斯在深渊王座现身](docs/v0.32/57-throne.jpg)

[Windows 试玩包与 20 秒动作演示](https://github.com/dapannnji/Sunken-Spire/releases) · [测试记录](docs/v0.32/TESTING.md) · [构建与运行](#在-windows-电脑上运行)

## 深渊军团

双刃兵会从侧翼跑近，盾卫会挡住正面射击。趁敌人抬刀时打中胸前金环，可以打断这一击。来不及瞄准时，横移或冲刺脱离挥斩范围。

| 双刃兵与盾卫 | 盾卫放盾，露出弱点 |
| --- | --- |
| ![双足敌人协同逼近](docs/v0.32/148-pair.jpg) | ![盾卫蓄力时的近战预警](docs/v0.32/143-swing.jpg) |
| **乘艇穿越瀑布** | **检视第一人称武器** |
| ![撤离艇经过瀑布](docs/v0.32/47-cascade.jpg) | ![武器与手部装甲](docs/v0.32/124-inspect.jpg) |

## 开源许可

本仓库中小组原创的源代码（包括测试和工具脚本）采用 [MIT 许可证](LICENSE)。授权范围仅限上述代码。游戏素材（包括模型、贴图、音频和其他游戏资源）、Unreal Engine 及第三方内容均不包含在本授权中，使用这些内容须遵守各自的授权条款。

## 在 Windows 电脑上运行

**直接试玩**  
从 [Releases](https://github.com/dapannnji/Sunken-Spire/releases) 下载并完整解压 `Spire-UE57-Legion-v032-Win64.zip`，保留同级的 `Engine` 和 `SunkenUE` 目录。双击 `SunkenUE.exe`，按 Enter 开始下潜，或按 B 进入巨像演练。发行包单独提供，源码中不含该程序。

**从本仓库构建**  
使用 Windows x64 和支持 DirectX 12 的显卡。安装 Unreal Engine 5.7、Visual Studio 2022 的 C++ 游戏开发工具、Windows SDK 10.0.22621.0 或更新版本，以及 .NET Framework 4.6.2 或更新版本的开发工具包。项目使用引擎内置的 Procedural Mesh Component、Python Editor Script Plugin 和 Editor Scripting Utilities。模型、贴图和音频已包含，无需先运行 Blender 脚本。

将仓库完整克隆或解压到较短的路径，例如 `C:\Games\SunkenUE`。在含有 `SunkenUE.uproject` 的目录打开 PowerShell。将下方的引擎路径改为本机安装目录。

```powershell
$ue = 'C:\Program Files\Epic Games\UE_5.7'
.\Build-UE.ps1 -EngineRoot $ue -CheckOnly
.\Build-UE.ps1 -EngineRoot $ue
```

第一条脚本命令检查工具链及资源。第二条编译编辑器模块、运行材质脚本并打包 Windows Shipping 版本。成功后执行以下命令启动游戏。

```powershell
$game = Get-ChildItem .\WindowsBuild032 -Filter SunkenUE.exe -File -Recurse | Select-Object -First 1
& $game.FullName
```

如需查看工程，完成编译后运行 `.\Open-Editor.ps1 -EngineRoot $ue`。Entry 地图初始为空，点击 Play 后由 C++ 创建场景。若画面卡顿，可在主菜单按 O 调低渲染比例和阴影质量。

## 操作与目标

| 按键 | 操作 |
| --- | --- |
| WASD、鼠标 | 移动、转向 |
| 左键、右键 | 射击、瞄准 |
| 1 / 2 / 3、滚轮 | 切换子午星环、舷炮、长针 |
| R、V | 充能、检视武器 |
| 空格、左 Shift | 跳跃、冲刺 |
| G、C、X | 潮雷、回潮、天弧 |
| E、H、Esc | 读取档案、查看作战手册、暂停 |

1. 清除外闸守卫，在 12 秒内击中两颗水晶。继续穿过印记并击破守门者。
2. 依次站入圆环充能，每个圆环需要 8 秒。沿光桥登船，躲过光幕并通过移动桥墩。
3. 破解封印，趁星核暴露时攻击。斩断三条锁链后，拦截 12 枚坠星，再击破星核。

## 源码与验证

- [DiveSim.h](Source/SunkenUE/DiveSim.h) 负责战斗和关卡状态。[InfantryAI.inl](Source/SunkenUE/InfantryAI.inl) 实现双足追击和近战，[LegionRig.h](Source/SunkenUE/LegionRig.h) 求解关节姿态。
- [DiveScene.h](Source/SunkenUE/DiveScene.h) 列出 153 个运行时网格名，`Content/Spire` 另含工具使用的 Temple.spm，共 154 个网格文件。程序入口与场景装配见 [SpireMode.cpp](Source/SunkenUE/SpireMode.cpp)。
- [Tests](Tests) 保存独立逻辑测试。可在 VS 2022 x64 开发者命令提示符中，从工程根目录执行以下命令。

```bat
cl /std:c++20 /EHsc /utf-8 Tests\Run.cpp /Fe:Run.exe
Run.exe
cl /std:c++20 /EHsc /utf-8 Tests\Legion.cpp /Fe:Legion.exe
Legion.exe
```

完成打包后在 PowerShell 运行 `.\Test-Windows.ps1`，执行离屏自检并核对 149 张测试截图。运行结果保存在 `BuildLogs`。模拟通关时间与真人游戏用时分别统计。

[版本记录与美术工具](DEVELOPMENT.md) · [关卡设计](远征版关卡设计.md) · [制作评估](制作评估.md)

本提交副本修正了原打包脚本中旧版的 88 个网格检查值，使其与 0.32 资源一致，并更新版本字段、默认路径和构建目录忽略规则。历史说明中旧版的资源数量和目录仅适用于相应版本。
