<h1 align="center">HKUST Panorama Game</h1>

<p align="center"><strong>香港科技大学 · 清水湾校园漫游</strong></p>
<p align="center">Windows 64 位　·　第一人称探索　·　自由飞行　·　离线运行</p>

<p align="center"><a href="#校园实景">实机截图</a>　·　<a href="#开始漫游">开始漫游</a>　·　<a href="#操作指南">操作指南</a>　·　<a href="#模型与开发">模型与开发</a></p>

从红鸟日晷沿台阶走向主楼，穿过香港赛马会大堂，抬头能看见拱形玻璃天顶。想看校园如何沿山坡向海边展开，按 **F** 切换到飞行模式，越过屋顶就能看到宿舍、运动场和海湾。

这个项目将香港科技大学清水湾校园做成了一个可步行、可飞行的三维场景。室外道路、教学楼走廊、讲厅、学习区和部分电梯相互连通。可以自己找路，也可以用机位列表直接到达想看的地方。

## 校园实景

点击下方 8 张实机截图中的任意一张，即可查看原图。

| 红鸟广场 · 环形主楼正面 | 北门 · 校名牌与回旋处 |
| :---: | :---: |
| [![从红鸟广场正面看环形学术大楼，日晷位于广场中央](docs/screenshots/sundial.jpg)](docs/screenshots/sundial.jpg) | [![从北门车道看校名牌、旗杆与树木](docs/screenshots/north-gate.jpg)](docs/screenshots/north-gate.jpg) |
| **香港赛马会大堂 · 玻璃天顶** | **工程学院 · 树形灯与展墙** |
| [![玻璃天顶下的中庭和远处拱门](docs/screenshots/atrium.jpg)](docs/screenshots/atrium.jpg) | [![工程学院树形灯与两侧展柜](docs/screenshots/engineering.jpg)](docs/screenshots/engineering.jpg) |
| **逸夫演艺中心 · 环形露台** | **LG7 · 海侧学生餐厅** |
| [![逸夫演艺中心的白色弧形外墙、玻璃幕墙与环形露台](docs/screenshots/shaw-auditorium.png)](docs/screenshots/shaw-auditorium.png) | [![LG7 海侧学生餐厅里的红色座椅、餐饮档口和扶梯](docs/screenshots/lg7-restaurant.jpg)](docs/screenshots/lg7-restaurant.jpg) |
| **海滨全景 · 宿舍与运动场** | **校园全景 · 山海之间的清水湾** |
| [![沿海岸排列的宿舍楼和运动场](docs/screenshots/seafront.jpg)](docs/screenshots/seafront.jpg) | [![从空中俯瞰香港科技大学校园](docs/screenshots/campus.jpg)](docs/screenshots/campus.jpg) |

[从高处看红鸟广场与主楼入口](docs/screenshots/academic-building.jpg)

## 开始漫游

**本机已有完整游戏**　直接双击 [启动文件](启动文件/) 里的 `Clearwater79.exe`。运行游戏无需安装 Blender。

**第一次从仓库下载**　使用有仓库访问权限的账号，在 Windows 上安装 [Git](https://git-scm.com/download/win) 和 [Git LFS](https://git-lfs.com/)，然后在 PowerShell 中运行以下命令。

```powershell
git lfs install
git clone https://github.com/escape-school/HKUST-Panorama-Game.git
cd HKUST-Panorama-Game
git lfs pull
.\Start-Game.cmd
```

首次启动会从压缩包还原约 2.36 GB 的主场景，校验文件并创建本机快捷方式。以后可以直接双击 `Start-Game.cmd` 或 `启动文件\启动游戏.lnk`。请保留模型和启动程序的相对位置。

<details>
<summary>只想先玩游戏，怎样减少下载量？</summary>

在新的 PowerShell 窗口执行下面的命令。Git 会跳过其他 Blender 工程和编译工具的大文件下载，只拉取游戏运行需要的主场景。

```powershell
git lfs install
$env:GIT_LFS_SKIP_SMUDGE = "1"
git clone https://github.com/escape-school/HKUST-Panorama-Game.git
Remove-Item Env:GIT_LFS_SKIP_SMUDGE
cd HKUST-Panorama-Game
git lfs pull --include="Blender模型/清水湾79_生活实验室与咖啡廊.blend.gz"
.\Start-Game.cmd
```

</details>

## 操作指南

| 按键 | 功能 |
| --- | --- |
| **W A S D** · 鼠标 | 移动和转动视角 |
| **Shift** · **空格** | 加速、跳跃 |
| **F** · **E / Q** | 切换飞行和步行，飞行时上升或下降 |
| **M** · **B** · **J** | 分别打开机位、楼栋和入口列表 |
| **Z** · **L** | 前往主楼电梯，进入轿厢后选层 |
| **T** · 数字 · **Enter** | 按编号自动漫游，用 WASD 接管 |
| **H** · **V** · **F11** | 隐藏界面、切换画质、切换全屏 |
| **Esc** · **X** | 暂停后退出游戏 |

**推荐先看工程学院。** 按 `Ctrl + 3` 到学习区，走向彩色展墙和树形灯。按 `Ctrl + 4` 可以从另一侧看入口，再按 `Ctrl + 6` 到一楼扶梯。更多机位见[操作说明](启动文件/操作说明.txt)。

## 模型与开发

游戏使用 C++ 和 Direct3D 11 渲染。场景依据公开航测数据、建筑模型、校方全景和现场影像制作。部分建筑内部与道路连接按照片推定，场景适合虚拟游览，不宜用于实地导航。

| 目录 | 内容 |
| --- | --- |
| [启动文件](启动文件/) | Windows 程序和按键说明 |
| [Blender模型](Blender模型/) | 游戏主工程、关联场景库和三份独立工程 |
| [游戏源码与编译](游戏源码与编译/) | C++ 源码、编译工具和历版制作记录 |
| [审查 / 游戏测试](审查/游戏测试/) | 步行、扶梯、自动导航和模型校验结果 |
| [source](source/) · [scripts](scripts/) | 建模资料及制作脚本 |
| [check](check/) · [renders](renders/) | 模型对照、场景检查及渲染图 |

如需编辑模型，先还原全部工程，再用 Blender 4.5 打开主工程。还原脚本保留已有的模型。编辑前建议另存副本，网格改动需重新导出才会反映在游戏内。

```powershell
git lfs pull
.\Setup.ps1 -AllModels -Verify
```

**当前版本的已知限制**　706 条自动导航路线中有 58 条未到达终点。遇到自动漫游停住时，用 WASD 接管或按 M 换机位。

[资料来源与建模范围](说明.md)　·　[重新编译和测试](复现.md)　·　[测试记录](审查/游戏测试/模型整合测试.txt)
