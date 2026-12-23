# 沉没星环 · 深渊军团 0.32

第一关和最终战加入双足敌人。双刃兵会从侧翼跑近，盾兵举盾推进。第二关保留空中敌群。对付盾兵可以绕侧、瞄准头部，或按 3 切到长针打穿正面防御。盾牌脱落后不会恢复。
看到红色扇区，移出范围、冲刺或起跳。双刃兵出刀前有 0.67 秒预警，盾兵有 0.84 秒。蓄力期间射击胸前金环中心可以打断攻击。敌人出刀时不会跟着你转向，挥空后会后撤。

## 0.32 双足敌人

- InfantryAI.inl 处理追击、抬盾、锁定方向、近战、收招和脚步。多个近战敌人轮流蓄力。LegionRig.h 使用双骨骼逆向运动学计算肘膝，脚掌落地时固定在世界坐标。游戏直接驱动分件网格，不依赖 Blender 或 UE 动画蓝图。
- Tools/Legion.blend 包含两套骨架及两段五秒动作，可在时间轴播放。Parts 集合保存共享的原始网格。动画取自游戏运行数据，修改 Blender 动画不会自动写回 AI。更新游戏动作后在 SunkenUE 目录用 C++20 编译并运行 Tests/LegionPose.cpp，再运行 blender -b --factory-startup --python Tools/LegionWorkshop.py 可重建工程。重建会覆盖原文件，请先另存手工调整。
- Tools/BuildLegion.py 与 Tools/LegionAudio.py 可重建模型及声音。Tests/Legion.cpp 验证举盾方位、破盾、头部与胸部判定、闪避、落脚与群攻。-SpireShowcase -LegionTour 输出 400 帧动作演示。-SpireCheck 输出 138 至 149 号近战画面。

按 V 检视手里的武器。射击、开镜、充能、使用技能或冲刺可提前结束检视。枪尾数字显示当前剩余弹量。按住右键瞄准时换枪，镜头会过渡到新倍率。

按 R 手动充能。左手会握住侧面的能量芯，拔出充能后重新插入。打空会自动充能，末尾多一次复位。换弹全程仍为 1.2 秒。左键可按住连发，冷却或换弹即将结束时提前轻点一次也会在就绪后开火。

## 0.31 第一人称武器

署名与工程文件沿用本项目。Tools/Arsenal.blend 含 29 件网格，分成六组。枪体、运动件、手掌、指组、护臂、芯体和弹量数字分开装配，三枚瞄具沿用 0.30。手部使用分件关节动画。ArsenalView.inl 按厘米定义局部握点，抬枪时以镜心作为旋转支点。

Tools/BuildArsenal.py 与 Tools/ArsenalAudio.py 依赖 Python 和 NumPy，分别生成模型与采样。Tools/ArsenalWorkshop.py 通过 Blender 后台模式重建编辑文件，export 模式会覆盖对应网格。模型的生成结果已随源代码提供。

Tests/Arsenal.cpp 验证三把枪的换弹时长、检视打断、后坐复位、换枪倍率过渡和点射输入。Windows 自检还会模拟 V、2、3，检查镜心、左手与芯体位置、弹量显示以及 123 至 137 号截图。用 -SpireShowcase -ArmoryTour -RenderOffscreen -windowed -ResX=960 -ResY=540 可输出 400 张无界面分镜到 Saved/Showcase。

## 0.30 潮汐回响

1 / 2 / 3 或滚轮切枪，每把枪分别保留弹量。切枪有 0.22 秒准备时间，精准闪避会补满当前弹匣。

1 子午星环，40 发自动步枪，适合持续压制。普通伤害 11，弱点 16。
2 舷炮，8 发，对敌人直接伤害 39，命中后对 4.2 米内的其他敌人造成 25 点溅射伤害。
3 长针，12 发，开镜视野更窄，可穿透圣盾守卫的正面减伤。普通伤害 35，弱点 64。两把新枪每发都能对多段水晶造成 3 点结构伤害。

G 潮雷，瞄向敌群投掷。0.38 秒后在 5.6 米内引爆，冷却 9 秒。枪械每命中一次弱点可缩短 0.4 秒冷却。
C 回潮，恢复最多 35 点护盾并清除飞弹，无敌 1.15 秒，冷却 14 秒。
X 天弧，武器命中积攒能量。满格时对前方敌群造成 116 点伤害，或对准裸露星核造成 152 点伤害。没有目标时能量会保留。精准闪避还能获得 25 点能量。
H 打开作战手册，暂停战斗并查看当前任务提示。再按 H 或 Esc 收起。

Tools/BuildEbb.py 使用 Python 3 和 NumPy 生成本版 16 件模型。项目已包含生成结果。Tests/Ebb.cpp 验证武器、技能、锁血与持剑位置。Windows 自检的第 109 至 122 张覆盖新武器、手册、水晶、技能、坠星、握剑及演出。

## 0.30 可编辑素材

用 Blender 5.3 打开 Tools/Ebb.blend。16 件模型按封印、巨像、剑和武器分为四组，按局部原点装配。运行时握柄与手指使用同一个变换。Tools/EbbWorkshop.py 的 export 模式会用打开的工程覆盖同名网格，先备份素材，再按脚本顶部说明操作。重跑 BuildEbb.py 会还原程序生成的版本。

## 0.28 界面与设置

在主菜单或暂停时按 O 打开「画面与操作」。可用鼠标点击选项左右两端的箭头，也可以按上下键选择、左右键调整。按 Enter 保存，按 Esc 放弃本次修改，按 R 可先恢复默认值再保存。暂停时按 Esc 从设置页回到暂停菜单，再按一次即可继续。

渲染比例可在 60% 到 100% 之间调节，界面保持桌面分辨率。画面卡顿时可以先试 85% 和中等阴影。帧率上限可选不限制、60、90、120、144、165 或 240。可单独开关垂直同步、帧率显示，调节鼠标灵敏度。画面和操作设置在本机保留，章节解锁记录也会保留。

战斗时左下方显示五段护盾和冲刺冷却，右下方的能量条按当前弹匣容量等分。屏幕侧边显示目标方位与距离。巨像血条按四个阶段显示，金色为当前阶段，青色表示星核暴露，过载时会变红。结算时可以查看本局用时、击破、精准闪避、复活次数以及三份档案的收集情况。

Tests/Helm.cpp 覆盖键盘选择、设置范围、取消与五种屏幕尺寸的点击区域。Windows 自检会模拟主菜单和暂停时打开设置、取消，并在测试进程中切换渲染比例、阴影和帧率后还原。104 至 108 号截图展示设置、暂停、站圈任务、星核暴露与充能。

## 0.27 敌人协同与破甲

外闸第一波仍可练习瞄准。第二波起，猎杀者会从两侧逼近。看到屏幕边缘的来袭提示时，转向对应一侧找到目标。金环亮起时命中环心，可以让普通敌人踉跄并延迟开火。同一次蓄力只能打断一次。

圣盾守卫降至半血时，双侧护甲会脱落。织光者可以修复生命，但无法补回已经脱落的护甲。出现青色修复光束时，沿光束寻找后排的织光者。

外闸三波分别有 3、4、5 架守卫。王座的封印守卫每批有 6 架。第一与第三关的猎杀者按本次出场方位分配左右目标，圣盾守卫压住正面，织光者在有护甲的守卫后方寻找位置。第二关保留既有护航和俯冲路径。侧翼提示在攻击前 0.93 秒内根据玩家朝向显示。普通弱点命中延迟开火 0.26 秒，破甲首次打断可延迟 0.39 秒。每轮蓄力只计算一次打断。

Tests/Pincer.cpp 验证分路、侧翼预警、移动边界、破甲后的修复、连续命中和三类击破动作。Windows 自检的 96 至 103 号画面分别记录队形、预警、踉跄、护甲飞离、护甲脱落后的核心、猎杀者翻滚、圣盾守卫坠落与织光者收拢。

## 0.26 第一人称武器

按住左键连续射击，右键开镜。子午星环每次开火时，瞄具外环转过一格，枪身两侧的护板向后滑动。金色火花表示弱点或星核命中，护甲拦截会出现一圈扩散的光。

弹匣剩余 5 发时，枪侧能量匣会亮起琥珀色，后续每一发都有短促的提示音。按 R 或打空弹匣后，左手取出能量匣，充能再锁回。全程 1.2 秒。按住右键可在充能结束后自动恢复开镜。

Tools/BuildMeridian.py 通过 NumPy 生成瞄具外环、双侧护板、能量匣、枪口焰和四段 24 kHz 单声道音效。瞄具沿用原有光轴，弹道从第一人称枪口延伸到开火瞬间记录的命中点，伤害仍在开火时结算。Tests/Meridian.cpp 验证 145 个装填姿态、射击间隔、回弹和命中方向。Windows 自检的 88 至 95 号机位记录腰射、开镜、低弹量、充能和装甲命中。

## 0.25 精准闪避

巨掌或横扫锁定时，按画面提示的W、A、S 或 D移出危险区。冲击波同时接近时，下方会单独提示按空格跳跃。

想冒险补弹，可以留在危险区内。进度条进入青色区域、准星两侧箭头向内合拢时，按一下左 Shift。命中前最后 0.30 秒内成功冲刺，可立即补满当前弹匣，恢复最多 12 点护盾。冲刺冷却期间请提前走开。星核过载依然要跳跃躲避。

从主菜单按 B 进入巨像战。冲刺按下时需位于攻击区域内，奖励在命中时发放。若攻击被转阶段或星核过载取消，则不计次数。结算页显示本局精准闪避次数。

Tests/Undertow.cpp 覆盖两种攻击、冷却、取消、充能中断、护盾上限与 1,296 组方向测试。Windows 自检的 84 至 87 号画面分别展示双重提示、闪避窗口、补弹和横扫落点。

## 0.24 最终战

按 B 从菜单进入首领战。空格可跳过出场和退场，Esc 或 P 可暂停。巨掌锁定后有 1.6 秒离开红圈。每斩断一条锁链，巨像会失去一部分护甲，王座两侧的钟塔也会随之倒塌。最后阶段清完坠星后，星核将在剩余 400 和 200 点生命时各释放一次脉冲。看到“现在跳跃”时按空格，成功躲过可恢复最多 14 点护盾。通关用时统计到最后一击。

Tools/BuildRequiem.py 在 Blender 中生成六种网格，Tools/RequiemScore.py 生成 24 kHz 的十二秒退场配乐。Tests/Requiem.cpp 检查预警范围、伤害、躲避、断甲、双脉冲和退场镜头。Windows 自检的 75 至 83 号定点画面记录巨掌、钟塔、装甲、过载及四个退场时刻。用 -SpireShowcase -RequiemTour 可单独采集退场镜头，输出为 240 帧，每秒 20 帧。

## 0.23 场景美术

外闸、中继厅和日蚀厅的侧墙分别刻有航标、枝叶和日食。出港后沿着航道望向两岸，可以看到残缺的高架拱廊、没入海水的巨兽肋骨和远处的钟楼。王座地面新增扇形镶嵌，破碎石块和灯台位于战斗区外围。

场景材质 M_Abbey 使用三种采样尺度表现干湿石材、铜锈和缓慢变化的水纹。用 Blender 后台运行 Tools/BuildRelics.py 可以重建七组附加网格。修改大厅、两岸、甲板、沿海建筑、王座或守望者主体网格后，使用 Blender 运行 Tools/BakeShelter.py 刷新十二份顶点遮蔽文件。Tools/Bake.py 在环境变量 SPIRE_REBAKE=M_Abbey 下单独重建场景材质。Tests/Art.cpp 验证运行时网格、顶点遮蔽范围及通路净空，Tests/Passage.cpp 以真实网格检测航道视线。打包自检的 68 至 74 号画面是隐藏武器和界面的环境机位。

## 0.22 战斗反馈与新敌人

第一关首波可以练习瞄准。敌人开火前约 1.1 秒会亮起金环，使用子午星环击中环心可造成 16 点伤害。普通命中为 11 点，圣盾守卫合甲时为 5 点。蓝环亮起时可以转火。猎杀者发射高速弹后会俯冲，注意侧移。织光者会用青色光束修复受损同伴，建议先击破它。3.25 秒内连续击破会触发连杀提示。

用 Blender 运行 Tools/BuildSentinels.py 可生成 Tools/Sentinels.blend、九个独立运行时网格和对应的遮蔽数据。Tests/Sentinels.cpp 覆盖合甲、开甲、弱点与普通命中、修复上限、俯冲回位和碎片回收。新增 62 至 67 号截图用于检查三个模型、弱点反馈、击破碎片和修复光束。这些是可复现的测试场景。

## 0.21 第二关通行调整

沿金线步行到桥头，无需起跳。先站进左侧亮起的圆环，再进入右侧圆环，各停留 8 秒。离开时进度保留，光桥会从船尾向岸边延伸。等金色拦线消失，沿桥面中央走进船尾开口。靠岸后再跳过露出水面的移动桥墩。

在 SunkenUE 目录编译并运行 Tests/Passage.cpp，检查连续步行、蓄能暂停与恢复、船尾通道和敌人视线。视线测试从多个站位向敌人中心发射线段，检测与船体、两岸和沿途建筑的网格相交情况。截图 58 至 61 分别记录到达圆环、恢复提示、船尾入口与移动桥墩。

UE 5.7 单人第一人称闯关游戏。关卡提示和机制见 [远征版关卡设计](远征版关卡设计.md)。

第二关登船后，航程依次经过沉没港口、水下遗城、深渊裂谷和王座入口。抬头看沉船断裂的龙骨，进入蓝色裂谷后留意左前方的鲸鸣。海兽不会攻击，仍要优先看光幕缺口。最后一段看向两扇闸门之间，雾里会亮起一双眼睛。

## 0.20 潮汐冠冕

主菜单按 B 直接查看阿特拉斯的新面甲、月相冠和护甲。约第 8 秒查看眼部，第 10 秒查看手背，最后 4 秒检查双翼、躯干和肩甲。战斗继续使用原有星核和封印命中判定。

### 编辑巨像外层模型

使用 Blender 5.3.1 打开 Tools/Regent.blend。00 集合只用于显示旧模型底层和对称预览，游戏按另一侧的关节变换镜像装甲。八组可导出网格分别是 TideHelm 面甲、MoonComb 冠饰、RibMantle 胸甲、ConchGuard 肩甲、DeepBracer 臂甲、HandSeal 手背、Pinion 翼羽和 GiltDigits 指甲。编辑时保留集合名、集合上的 origin 坐标和材质 pigment。保存后在 SunkenUE 目录执行下列命令，再运行 Build-UE.ps1。

```powershell
& 'D:\Tools\blender\blender.exe' --background Tools/Regent.blend --python-exit-code 1 --python Tools/ExportRegent.py
```

Tools/BuildRegent.py 可从头生成默认外甲。它会覆盖 Regent.blend 和对应的八个 .spm 文件。手动修改前可先另存副本。模型在 Blender 中按中立姿势展示，运行时关节运动由 AtlasRig.h 和 DiveScene.h 计算。旧版 Crown 和 Reliquary 文件仍保留用于历史工程。新冠饰和护甲使用 M_Regalia，底层身体继续使用原有烘焙贴图。

Tests/Throne.cpp 遍历 2,401 个出场姿势，检查左右手、指节、肩甲、面甲、胸甲和羽翼的装配与镜像。Test-Windows.ps1 检查七个分镜里的网格可见性和材质绑定。使用 -SpireShowcase -ThroneTour 可以导出与上版同机位的演出序列。

## 0.19 深渊王座

按 B 从菜单直接进入王座，或按 Enter 从头游玩。进入第三关后，双扇闸门会在身后合拢。20 秒出场镜头可用空格跳过，Esc 或 P 可以暂停。正常播放和跳过都会从相同的战斗状态开始。三道锁链对应四段生命值，先打双臂封印，随后处理守卫和印记、环绕封印与坠星。

- 第三关使用独立的 Tools/Throne.blend。Basilica 是主平台和远景，Watcher 是双侧守卫的原型，Meridian 是星环，CrownGate 是活动门，Reliquary 为面甲，Quill 为外翼，Shoal 是浮空碎石，Votive 是剑脊与金色铭文。保留集合上的 origin 和材质 pigment。使用 Blender 5.3.1 保存修改后，在 SunkenUE 目录执行以下命令，再按下文构建。
  
```powershell
& 'D:\Tools\blender\blender.exe' --background Tools/Throne.blend --python-exit-code 1 --python Tools/ExportThrone.py
```

- Tools/BuildThrone.py 可以重新生成默认场景和八个网格，会覆盖同名 Blender 工程及导出文件。Tools/ThroneScore.py 用 NumPy 生成 20 秒单声音轨，闸门、掌击和展翼都使用片内时间。旧版 SunkenPassage.blend 仍提供第二关对岸和早期场景。
- Chronicle.h 定义运镜和字幕，AtlasRig.h 与 DiveScene.h 控制双臂、面甲和翼片。SpireStory.inl 在演出副本中播放动作，恢复时调用 finishEntry。5.4 秒的原有模拟起身段已包含在演出内，不再单独播放。四段剧情共 55 秒，结算时钟仍计入 5.41 秒的模拟起身时间。
- Tests/Throne.cpp 以 120 Hz 检查出场动作和双手锚点。Test-Windows.ps1 额外验证 51 至 57 号画面。使用独立的 -UserDir 并传入 -SpireShowcase -ThroneTour -windowed -ResX=960 -ResY=540 -RenderOffscreen -unattended -nosplash，可在 Saved/Showcase 导出 400 帧无界面序列，按每秒 20 帧对齐 Content/Spire/Coronation.pcm。

## 运行与操作

首次按 Enter 体验完整故事。每个大关按 E 阅读一份档案，读齐三份可听到额外的音乐并看到副官的留言。四段演出可按空格跳过。结算后按 Enter 返回菜单或按 Q 退出。

连续命中同一个敌人，伤害数字会累加。青色数字代表击破，金色“星核”代表击中首领暴露的核心。护盾拦截和需要按次数解除的机关不计生命伤害。

可以先在第一关移动、跳跃、按左 Shift 冲刺，消耗能量后按 R 观察左手充能。第二关能听到甲板脚步和渡船靠岸声。主菜单按 B 可以直接体验首领战。

按住鼠标右键，星环瞄具会移至屏幕中央。充能时会暂时放下，按住右键即可在充能完成后重新开镜。

第二关沿第一座光桥登船。到达对岸并解除航道锁、清空拦截机后，等船头的舷梯伸出，走到甲板中间，沿金线下船。到岸后可以留在船上观察移动桥墩，准备好再出发。

默认使用无边框全屏，适配 2560×1600 屏幕，渲染比例为 100%。其他屏幕会跟随当前桌面分辨率，不会改动 Windows 显示设置。

请将压缩包完整解压到新文件夹，保留 Engine 和 SunkenUE 两个目录。双击同级的 SunkenUE.exe 即可游玩，无需安装虚幻编辑器。

子午星环每个弹匣 40 发，单发伤害比 0.8 提高 10%。手动充能和打空后自动充能均需 1.2 秒。

Enter  从头出发，暂停时继续

B      在菜单直达巨像战，会重置本次进度。首次推荐看完出场，之后可按空格跳过。

WASD   移动    空格  跳跃    左 Shift  冲刺

左键   持续攻击    右键  聚焦    R  充能，耗尽后自动充能

[ 和 ]  降低或提高灵敏度，初始 1.5，每次调 0.1，范围 0.2 至 4.0

P 或 Esc  暂停    Q  在菜单退出    F  帧率    E  阅读档案    T  前两关返回安全点



迷路时留意目标文字和方向箭头。中继大厅跑过青色印记即可，重型守门者有红线连接的护卫。摆渡船上要左右移动穿过光幕缺口。巨像战没有守台任务，破除封印后集中攻击胸前星核。三个区域各有一份档案，读全可解锁补充结局。

当前为单人流程，主菜单按 L 可从已到达的最远章节起点重新开始，恢复收集过的档案。章内位置、战斗数据和计时会重置。巨像演练不推进章节。

## 从源码构建

在 Windows x64 上安装 UE 5.7、VS 2022 C++ 工具、.NET Framework 4.6.2 或更高版本的 SDK 和 Windows SDK。此工程使用内置 ProceduralMeshComponent、PythonScriptPlugin 和 EditorScriptingUtilities。源码压缩包不含引擎、微软安装器或编译缓存。

在工程根目录打开 PowerShell，执行以下命令。路径可替换成本地 UE 目录。

```powershell
.\Build-UE.ps1 -CheckOnly
.\Build-UE.ps1 -EngineRoot 'D:\Tools\UE_5.7'
.\Test-Windows.ps1
```

Build-UE.ps1 依次编译编辑器模块、通过 Tools/Bake.py 生成材质、打包到 WindowsBuild032。本机可以用 `.\Open-Editor.ps1` 启动编辑器，脚本会指定项目本地文件缓存。编辑器默认打开空的 Entry 地图，点击运行后由 C++ 构造场景。独立游戏从 WindowsBuild032/SunkenUE.exe 启动，分发时保留整个 WindowsBuild032 文件夹。

## 素材与测试

- Source/SunkenUE/DiveSim.h 是固定 120 Hz 逻辑，DiveScene.h 计算模型变换。1 米对应 100 个 UE 单位。SpireMode.cpp 处理相机、输入与场景，SpireHUD.cpp 负责界面，SpireSound.cpp 负责音效。
- Content/Spire 已含运行所需数据。.spm 按三角形排列，每顶点为 9 个小端浮点数，依次是位置、法线和 RGB。Temple 是原始场景，Expedition 是扩展场景。第一关由 Blender 单独导出；第二、三关的场景由 Tools/BuildPassage.py 和 Tools/BuildCrossing.py 生成（见 0.17）。Tools/Expand.py 会调用 Forge.py，仍用于星庭角色、Ark、Glove、Sky、Tide 和 .ao，但其场景导出会把第二、三关写回旧风格。Tools/Score.py 和 Tools/VoyageScore.py 可重建音频。音频为 24 kHz 单声道 16 位 PCM。
- Tests/Run.cpp 和 Tests/Movement.cpp 是可独立编译的 C++17 测试。前者用脚本输入从出生点走完流程，检查三道门、三段桥、三条锁链及通关用时。后者测试移动、跳跃、冲刺、架桥暂停、跌落、印记激活和断链、40 发弹匣和命中次数等。Tests/Expedition.cpp 逐帧检查抽样回放的物件编号、场景数值、守台时间和巨像出场，也覆盖跳过演出、场地边界、守门者防护与星核超时。
- UE 包使用 -SpireCheck 检查控制器输入，随后运行抽样画面回放，逻辑每六步取一帧。Test-Windows.ps1 收集输出。finish_s 为直接瞄准的模拟通关时间，direct_over_5min 为该路径是否超过五分钟。miss_1_in_8_s 记录另一条每八发故意射偏一次的路径。此回放的墙钟时长和帧时间不代表完整真人操作用时。

## 星庭美术与动画

- Forge.py 生成阿特拉斯的分件盔甲、面甲、机械臂、胸环和星核，以及飞行护卫、守门者、眼部转环和翼片。DiveScene.h 根据攻击预警、硬直和移动状态计算关节变换。受击脉冲使用动态材质参数，战斗数值和碰撞判定仍由 DiveSim.h 处理。
- Court、RelayVault、SunVault 分别保存第一关的三个大厅。Viaduct 和 Expedition 分别保存断桥和王座的几何，各自可单独通过视锥裁剪。Sky 是低面数天空球。Tools/Surface.py 使用 Python 3、NumPy 和 Pillow 生成 T_Patina 磨纹及坡度数据和 T_Zenith 天空纹理，已附生成的 TGA 和已导入资源。
- 材质 M_Astral 读取局部投影坐标、金属度、粗糙度和自发光强度，M_Daybreak 负责天空。常规构建使用已保存的材质。修改 Bake.py 后可在执行 Build-UE.ps1 前设置环境变量 SPIRE_REBAKE=1。还需重新导入两张贴图时，同时设置 SPIRE_TEXTURES=1。重新生成后清除这两个变量即可。
- 在工程根目录运行编译好的 Tests/Art.cpp 测试程序，可检查全部运行时模型的三角形数据、两类护卫的造型和展翼状态，以及双臂连接点。按 B 在实机查看首领出场，按 F 显示当前帧率。

## 0.10 角色动作与特效

- Tools/Forge.py 用三次贝塞尔曲线生成弧面甲片和嵌线，并分开导出手甲、指节和指尖。AtlasRig.h 提供局部坐标的正向运动学。手臂与指节采用刚性骨骼，两片披挂采用线性混合蒙皮。动作由游戏时钟与攻击状态驱动，无需导入额外的动画文件。
- SpireAtmosphere.inl 将环境微粒和命中火花合并为一个网格，披挂单独使用一个网格。三个可移动点光源不投射阴影。M_Motes 使用加法混合。
- 在工程根目录编译并运行 Tests/Art.cpp，可检查 87 种运行时网格、蓄力时前臂方向、1,200 个连接样本和 7,800 个披挂网格间距。运行 Test-Windows.ps1 可独立检查场景坐标、材质、特效资源和整局通关。
- 使用参数 `-SpireShowcase -windowed -ResX=960 -ResY=540 -RenderOffscreen -unattended -nosplash` 可在 Saved/Showcase 中导出两段无界面的原生渲染序列。共 149 帧，每秒 20 帧，依次展示巨像升起、蓄力和落击。重复运行会覆盖同名帧。此模式仅供拍摄，帧时间测试使用独立的 -SpireCheck 回放。

## 0.11 剧情与验收

Chronicle.h 保存章节、镜头轨迹和对白。SpireStory.inl 调度游戏内的信标、撤离艇和断桥演出。SpireHUD.cpp 显示中文字幕、档案和结算。M_Daybreak 的 Dawn 参数控制天空变化。五段原创配乐由 Tools/Score.py 生成，人物对白以字幕呈现。

在项目根目录编译运行 Tests/Chronicle.cpp，验证正常播放与跳过时的章节顺序、完整流程、练习入口、结局分支和镜头数值。Test-Windows.ps1 使用 BuildLogs/TestProfile32 隔离测试显示设置，自动核对 149 张截图都是 2560×1600。Windows 自检会额外导出 14 至 21 号演出截图。行动用时不计四段新增演出、暂停和查阅档案的时间。开始新游戏可重新收集档案。

## 0.13 共鸣

- 伤害数字采用生命值的整数单位，0.29 秒内对同一目标的连续命中合并计数，保留最多四个标签。普通敌人、重型守门者和首领有各自的受击动作。阶段切换时，场地上出现短暂的金色或蓝色光环。红色地面预警仍然代表危险。
- 手套与第一人称主体现在各有独立网格，使用程序动画。充能总时间仍为 1.2 秒。起跳、冲刺、充能和落地时的姿态由游戏时间驱动，瞄具锁定时保留中心对齐。
- 游戏加载 44 个 PCM 文件，其中包含 9 个航行音频。旧版 Echo 音频保留供参考，第三关现用 Coronation。石面、光桥、甲板使用不同脚步声。战斗打击乐与背景乐的循环周期均为 32 秒。敌人攻击声使用 UE 三维空间定位，音乐、玩家动作和界面音效保持居中。
- 在工程根目录编译运行 Tests/Feedback.cpp，检查实际扣血、星核阶段上限、翼甲分离、护盾破裂、左手动作、着陆、空间声源事件。Test-Windows.ps1 输出 28 至 33 号截图，其中 28 至 31 使用固定动作状态检查画面，32、33 来自通关回放。离屏回放测量画面帧间隔，实际音频和输入感受需要在游戏里体验。

## 0.14 潮汐

- M_TidalStone 用两种采样尺度区分湿润石面、磨损金属和发光镶线。M_Tide 使用顶点位移、天空采样与航标的近似反射。水面只影响画面，掉落判定、甲板边界和跳跃高度不变。
- Tide 网格沿航道加密。渡船固定在局部坐标，水面和岸墙使用同一航程。船尾浪强度取自四秒加速与制动曲线，泊船时降到零。两岸灯柱的间距为 68/3 米，光晕复用已有的粒子批次。
- Test-Windows.ps1 新增 34 至 36 号构图检查，分别查看气闸地面、甲板外侧和首领场地。自动回放在这些帧临时调整相机或角色位置，下一帧恢复记录状态。用同分辨率的中位数与第 95 百分位帧时间比较渲染开销。

## 0.15 日蚀

- 角色曲面由 Forge.py 的 shell 函数生成。面甲、肩甲、胸甲及护卫外壳分为连续曲面、釉面、镶边和底座。普通护卫与重型守门者共用一组动作，后者有额外的绛红外甲和头冠。
- 运行 Tools/Expand.py 会同时生成 16 份同名 .ao 文件。每个顶点用一个字节记录从 32 个方向估算的环境可见度，仅反映同一部件内的遮蔽。重新生成几何时请一起更新。Build-UE.ps1 和 Tests/Art.cpp 分别检查文件长度及采样范围。
- M_Regalia 读取顶点透明度通道中的可见度与发光标记，区分金属和瓷面，并对局部磨损添加铜绿。M_Umbra 以球面法线和视线计算流动光环，复用原有星核阶段色。星核的可命中半径仍为 7.3 米。光环动画采用引擎时间，不同回放的纹理相位会有差异。
- Test-Windows.ps1 的 37、38 号截图在固定机位摆放单个护卫供美术验收，39 号使用巨像战的近距离视角。这些检查只在自动回放中生效。

## 0.16 沉钟圣殿

直接运行游戏不需要 Blender。可编辑场景在 Tools/SunkenHalls.blend，由 Blender 5.3.1 制作。以米为单位，Z 向上，Y 指向通关方向。文件包含按房间命名的三个集合和 LightVeil 光束代理，灯光和相机用于预览。活动闸门、敌人、目标和最终着色由 UE5 运行时生成。

### 编辑美术

打开 .blend，保留集合名称和材质的 pigment 自定义属性。新增几何时可直接复用材质。保存后，在工程根目录运行下面的命令导出编辑结果。请将 Blender 路径换成本机路径。

```powershell
& 'D:\Tools\blender\blender.exe' --background Tools/SunkenHalls.blend --python-exit-code 1 --python Tools/ExportVault.py
```

导出会应用可见修改器，写入位置、法线和材质色。LightVeil 使用第一套 UV 坐标控制光束衰减。更新 .spm 后按前文重新构建游戏即可。Tools/BuildVault.py 从零生成默认场景，会覆盖同名 .blend 文件和四份 .spm，手工编辑过的工程请先另存。Tools/Expand.py 不覆盖这四份文件。

### 运行时

- M_Abbey 根据高度、色板和表面方向添加水渍、铜绿、湿石反光和水下焦散。M_Veil 在每厅用 20 个三角形显示加法混合光束，近镜头淡出。光束采用美术预设，不计算体积散射。
- 角色活动边界沿用 DiveSim.h。第一关的展示网格不参与碰撞，脚下星盘和外缘碎石均为视觉装饰。Tests/Art.cpp 检查中央通道内的顶点高度、地面采样、光束坐标和各厅三角形数。
- 自动回放的 40 至 43 号截图分别查看外闸、中继厅、日蚀厅与穹顶。使用 -SpireShowcase -VaultTour -windowed -ResX=960 -ResY=540 -RenderOffscreen -unattended -nosplash 可在 Saved/Showcase 下导出第一关的 149 帧无界面序列，沿用 atlas 编号。请用不同的 -UserDir 保留原有序列。

## 0.17 深海遗城

- 航线由 DiveScene.h 的 Voyage 根据渡船里程驱动。四个区域按距离显示，延伸到相邻区域以避免空隙。海兽摆鳍与尾部形变由 M_Sounder 实现，M_Tide 同步表面阴影和波纹。渡船两舷保留灯架，中央留给射击与下船。
- Tools/Crossing.blend 包含 Harbour、LostCity、DeepRift、KingsReach、FloodDoor、Cascade、Sounder、Omen 八个集合。沉船与钟楼同在 LostCity。可动部件保留集合的 origin 属性。修改并保存后，在工程根目录导出，再运行 Build-UE.ps1。
  
```powershell
& 'D:\Tools\blender\blender.exe' --background Tools/Crossing.blend --python-exit-code 1 --python Tools/ExportCrossing.py
```

- Tools/BuildCrossing.py 可从头生成上述八组模型，会覆盖 Crossing.blend 和同名网格。Tools/VoyageScore.py 使用 Python 与 NumPy 生成四段配乐与五种环境音。重建美术或音频之前请备份自定义修改。
- Test-Windows.ps1 的 44 至 50 号截图依次检查港口、沉船、龙骨、瀑布、海兽、巨像与闸门。Tests/Ferry.cpp 以 120 Hz 采样航程，Tests/Art.cpp 检查航道和船头顶点、模型局部坐标、法线与材质数据。
- 使用独立的 -UserDir 目录并指定 -SpireShowcase -CrossingTour -windowed -ResX=960 -ResY=540 -RenderOffscreen -unattended -nosplash 可导出 298 张无界面画面。该序列分七个镜头，按 20 帧每秒播放约 15 秒，正常航行用时 70 秒。

### 渡船、两岸与王座

- 第二关（断桥、渡船、海沟、登岸）与第三关（王座）的静态场景由 Blender 5.3.1 通过 Tools/BuildPassage.py 生成，可编辑工程为 Tools/SunkenPassage.blend。它包含 Skiff、Trench、Outbound、Inbound、Expedition、Viaduct 六个集合，导出为 Content/Spire 下同名的六份 .spm。场景采用第一关的 M_Abbey 着色（绿松石湿石、金边、发光镶线与铺地），光幕沿用 M_Veil。
- 原有 Trench 资源保留供编辑，实际航行使用 Crossing.blend 中的四个区域。渡船、两岸和王座仍由 SunkenPassage.blend 导出。
- 重新生成六份场景网格：

```powershell
& 'D:\Tools\blender\blender.exe' --factory-startup --background --python-exit-code 1 --python Tools/BuildPassage.py
```

手工修改 SunkenPassage.blend 后只重新导出：

```powershell
& 'D:\Tools\blender\blender.exe' --background Tools/SunkenPassage.blend --python-exit-code 1 --python Tools/ExportPassage.py
```

- Tools/Expand.py 和 Forge.py 是旧版场景流水线，重建场景后不要再次运行 Expand.py；若更新了角色，请重跑 BuildPassage.py 把场景恢复为新风格。
- 自动回放的 03、04、25、26、27、35 号截图覆盖第二关的断桥、摆渡、靠岸、舷梯与尾浪，第三关的 04、07、08、09、13、32、36 号截图覆盖王座场地与巨像战。

## 巨像造型与动作

- 本版保留巨像的基础骨架、披风与星核。可动外层使用圆弧肩甲、扇形翼面、双层镜环、瓷质面甲和掌心握持的单剑。旧版模型保留作早期制作记录。
- 运行时接口保持不变：DiveScene.h 的 Willbreaker 为部件 1，背后五柄巨剑为部件 118–122；王冠随头部姿态摆动。SpireMode.cpp 把 Willbreaker 纳入高频纹理组，Build-UE.ps1 期望 66 份 .spm 与 17 份 .ao。
- 只重建巨像：在工程根目录用 Blender 自带 Python 运行 `Tools/ForgeBoss.py`，生成巨像相关 .spm/.ao（旧版 `Tools/Forge.py` 末尾也会调用它，不会把巨像还原成旧造型）。`Tools/PreviewBoss.py` 可在 Blender 中渲染正面、四分之三与头部预览；重建场景仍用 BuildPassage.py 与 ExportPassage.py。

## 巨像贴图与高模烘焙

- 巨像改用贴图材质 M_Boss：`Tools/BossBake.py` 在 Blender 5.3 里为 11 个巨像网格（Warden、Mask、Crown、Arm0、Arm1、Gauntlet、Palm、Digits、Claws、Fan、Willbreaker）生成细分置换高模，烘焙 2048 图集的底色、切线法线、AO/粗糙度/金属、发光四张贴图（`Tools/T_Boss_D.tga`、`T_Boss_N.tga`、`T_Boss_M.tga`、`T_Boss_E.tga`），并按 .spm 顶点顺序写出 `Content/Spire/<Shape>.buv`（每顶点两个小端 float 的 UV，V 已翻转为引擎方向）。
- `Tools/Bake.py` 的 `M_Boss` 分支导入四张贴图并连接底色、法线、粗糙度、金属度、自发光（含环境色与轮廓光补偿）；自发光通道来自源顶点色中的冷光色。`.buv` 缺失或损坏时 SpireMode 回退到旧的顶点色材质，不会崩溃。SpireMode 用切线从贴图 UV 现场计算。
- 更新巨像后的顺序：`ForgeBoss.py` → `BossBake.py` → `SPIRE_TEXTURES=1 SPIRE_REBAKE=M_Boss`（环境变量）运行 `Tools/Bake.py` 或先删除 `Content/Art/T_Boss_*.uasset` 再运行 → `Build-UE.ps1`。`Build-UE.ps1` 现在还会核对 11 份 `.buv` 的长度与 `M_Boss.uasset`。`Tools/PreviewBoss.py` 仍用于 Blender 预览。
