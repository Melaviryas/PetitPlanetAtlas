# PetitPlanetAtlas

**《Petit Planet（星布谷地）》玩家图鉴**

收录 **139 种鱼类、96 种昆虫和 82 种赶海生物**。可按地区和出没条件查图鉴，也可以在本地记录收集进度。

**现以离线 HTML 为主，不再维护在线图鉴。**

## 关联关系与免责声明

本项目是《Petit Planet（星布谷地）》的独立玩家工具，与米哈游（miHoYo）无隶属、合作或赞助关系，也未获官方背书。游戏名称、图像和原始资料的相关权利归各自权利人所有。

**AI 使用说明**。开发过程中使用 ChatGPT（Codex）协助整理和核对图鉴数据、编写界面与程序代码，并进行功能测试。生物图片来自下方标注的资料。

## v0.6.1-fix · 离线 HTML

保留 317 张鱼类、昆虫、赶海图鉴。在主界面点「导出图鉴数据」可直接导出本地进度，无须先导入文件；支持 JSON 和 TXT，显示总进度及各类进度。

[查看 v0.6.1-fix 发布页](https://github.com/Melaviryas/PetitPlanetAtlas/releases/tag/v0.6.1-fix) · [查看 v0.6.1 发布页](https://github.com/Melaviryas/PetitPlanetAtlas/releases/tag/v0.6.1)

## 版本更新日志

[完整更新日志](CHANGELOG.md)按版本列出 **v0.4.1 之后**的改动。Windows x64 版仍可在 [v0.4.1 发布页](https://github.com/Melaviryas/PetitPlanetAtlas/releases/tag/v0.4.1)下载。

## 实际预览

<img src="https://github.com/user-attachments/assets/dba2b9e8-67d7-4b16-8c22-72b07567b9a8" width="720" alt="PetitPlanetAtlas v0.4.3 实际界面，展示左上角版本号、GitHub 链接和鱼类图鉴">

## 功能

- **图鉴与搜索**。切换鱼类、昆虫和赶海图鉴，按名称搜索，点击卡片查看出没条件。
- **组合筛选**。支持图鉴分类、稀有度、地区、出没地、季节、时间和天气。同组可选多项，跨组需同时满足。
- **排序与布局**。默认按稀有度排序，也可切换到图鉴顺序或白天优先。排序旁可设置每行卡片数。
- **本地收集记录**。勾选卡片可记录收集状态，按已收集或未收集筛选，并查看分类及总进度。
- **更新图鉴数据**。Windows 版可在编辑数据表后重新加载图鉴。

## 已知问题

个人测试暂未发现。Windows 程序已编译，尚未完成 Windows 实机验证。

## 数据与图片来源

- 图鉴分类和原始顺序参考 TapTap 社区图鉴。[鱼类图鉴](https://www.taptap.cn/moment/879761163066279530) · [昆虫图鉴](https://www.taptap.cn/moment/881139114391374620?group_id=1027731) · [赶海图鉴](https://www.taptap.cn/moment/880101016555487294)
- 条目编号和生物图片来自星布谷星笺，出没条件也参照该站校对。[星布谷星笺动物图鉴](https://xbgd.pid.im/creatures/)

## 安装与依赖

离线版和 Windows 版的历史下载可在 [GitHub Releases](https://github.com/Melaviryas/PetitPlanetAtlas/releases) 下载。

| 版本 | 打开方式 |
| --- | --- |
| 离线网页版 | 下载 HTML，用 Chrome 或 Edge 打开。数据与图片已内置。 |
| Windows x64 版 | 下载并完整解压 ZIP，双击 `PetitPlanetAtlas.exe`，保留同目录下的 `data` 和 `images`。程序优先用本机 Chrome，找不到时尝试 Edge 或系统默认浏览器。 |

日常使用无需安装 Excel 或 Go。从源码构建时需要 Go 1.24 或更新版本，程序源码位于 [src](src/) 目录。从仓库构建前，请把完整 Windows 包中的 `data` 和 `images` 文件夹放到仓库根目录，再运行 `Build.bat`。完整包另外包含应用图标资源。

## 使用方法

1. 在左侧选择鱼类、昆虫或赶海。可直接输入名称搜索，也可按 **Ctrl + F** 聚焦搜索框。
2. 在筛选面板勾选所需条件。例如在「可抓」列勾选「冬季」会包含全年和冬季跨季条目，勾选「白天」会包含全天条目。「清除筛选」可恢复当前分类的完整列表。
3. 点击卡片查看详情。点击卡片右上角的勾选框记录收集状态，再点一次即可取消。
4. 地区筛选的「常规」和「星屿」可以分别折叠。点击小标题旁的问号可查看匹配规则。
5. Windows 版如需更新图鉴，可编辑 `data` 内对应的 Excel，保留已有条目的固定编号，保存后点击「重新加载数据」。

### v0.6.1-fix 收集进度

- 「导入进度」按内容识别小黑盒快照、旧编号 JSON 及带状态的图鉴数据（JSON / TXT）。改名不影响导入。
- 原始快照和带有明确状态的图鉴文件可预览合并或按已知状态覆盖；旧编号列表只能补充已收集，不撤销已有标记。
- 主界面的「导出图鉴数据」导出当前图鉴的已收集和未收集标记。总进度置顶，各类均显示百分比和已收集数／总数。按下导出时记录北京时间，界面时间与文件名 `PetitPlanetAtlas-creature-owned-YYYYMMDD-HHMMSS` 一致。不会导出角色资料。
- 本版与 v0.6.0 在同一浏览器配置下沿用同一进度。清除操作需确认，只影响该版本线的本地收集标记，不影响图鉴、筛选及旧版独立记录。

本地构建：在仓库根目录运行 `python offline/v0.6.1-fix/build.py`，使用 v0.4.6 已发布的公共目录和图片，不读取用户进度。旧 Windows 程序版继续独立保存到 `%APPDATA%\StarAtlas\collection.json`。

## 开源许可

程序源码采用 **GNU General Public License v3.0 only（GPL-3.0-only）**。[查看完整许可证](LICENSE)

游戏图片及第三方资料的相关权利归各自权利人所有。
