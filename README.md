# 地牢枪火 (Dungeon Gunfire) — 俯视角 Roguelite 射击

> 交付物：可在浏览器运行的 Web 游戏 + 完整 AI 制作轨迹（mitmproxy 抓包）。
> 依据文档：`任务规划_游戏制作轨迹.md`；硬约束见 `constraints.md`。

## 玩法

俯视角 Roguelite 射击（Enter the Gungeon 范儿）：用随机掉落的武器/道具在地牢里射击敌人，逐关推进，第 3 / 5 关出现 Boss。核心循环：进入地牢 → 射击敌人 → 拾取道具 → 逐层推进击败 Boss → 死亡后带最高分重开。

- **操作**：WASD / 方向键移动，鼠标瞄准，左键射击。
- **道具**：护盾（3s 无敌）、全场减速（5s）、双倍伤害（8s）、清屏炸弹。
- **难度**：每 30 秒刷怪速率 ×1.15，5 关递进，第 3 / 5 关 Boss 检验点。
- **进度**：分数 + 本地最高分存档。

## 当前进度（第 1 轮 MVP）

已实现可玩的完整闭环：启动 → 游戏循环（WASD/方向键移动、鼠标瞄准、左键射击）→ 敌人追踪 → 死亡 → Game Over（点击重开）。包含 1 种追踪型敌人、子弹击杀、爆炸特效、HUD 生命值/得分/存活时间，以及每 30 秒刷怪速率 ×1.15 的难度递增。道具/多关卡/Boss/最高分存档等为后续轮次内容。

## 如何在浏览器运行

已导出的 Web 构建在 `build/web/`。Godot Web 需通过 HTTP 访问（不能直接双击 index.html）：

```bash
# 启动本地服务器（带 COOP/COEP 响应头）
python scripts/serve.py 8000
```

然后浏览器打开 **http://localhost:8000**

> 也可用任意静态服务器，但需设置 `Cross-Origin-Opener-Policy: same-origin` 和 `Cross-Origin-Embedder-Policy: require-corp` 响应头。

## 如何重新导出

```bash
# 1. 已安装 Godot 4.7.2 导出模板（tools/godot/ 内）
# 2. 导出 Web 版
./tools/godot/extracted/Godot_v4.7.2-stable_win64_console.exe --headless --export-release "Web" build/web/index.html
```

## 目录结构

```
game/
├── README.md           ← 本文件
├── constraints.md      ← 模型/环境硬约束
├── project.godot       ← Godot 项目配置
├── export_presets.cfg  ← Web 导出预设
├── build/web/          ← Web 构建产物（可运行）
├── docs/
│   ├── prd.md          ← 阶段 [1] PRD
│   └── screenshots/    ← 3 张截图
├── src/                ← 游戏代码（Godot GDScript）
│   ├── main.tscn / main.gd / hud.gd
│   ├── player.gd+tscn / enemy.gd+tscn / bullet.gd+tscn / explosion.gd+tscn
├── assets/             ← 角色/敌人来自 Kenney(CC0)，其余程序化 + .meta.json
│   ├── characters/  enemies/  backgrounds/  ui/  effects/  fonts/
├── scripts/            ← gen_assets.py / integrate_kenney.py / subset_font.py / check_models.py / serve.py / extract_conversation.py
├── traces/             ← mitmproxy 轨迹（session-0X.mitm + summary）+ merged-conversation.json + harness.md
└── tools/              ← 本地工具（mitmproxy / Godot，不入库）
```

## 素材说明

- **角色 / 敌人 sprite**：来自开源社区 **Kenney「Top-down Shooter」**（[CC0](https://creativecommons.org/publicdomain/zero/1.0/)，可商用、署名非强制）。由 `scripts/integrate_kenney.py` 集成：裁边 → 旋转到「朝上」→ 等比缩放。
- **中文字体**：**Noto Sans SC**（[SIL OFL 1.1](https://openfontlicense.org/)）。Godot 默认字体不含 CJK，中文会变方块/乱码，故 `scripts/subset_font.py` 把系统自带的 Noto Sans SC 可变字体子集化（仅含游戏字符 + ASCII，52KB）后捆绑进 Web 构建。
- **地面 / 特效 / 道具**：仍为**程序化生成**（`scripts/gen_assets.py`，Pillow），未使用外部素材管线（tripo3D / seedream / seedance）。
- 每个素材旁有 `.meta.json` 诚实标注来源、许可证与处理方式。

## 模型白名单

见 `constraints.md`。禁用 `claude-fable-*` / `claude-opus-*`；校验用 `python scripts/check_models.py <dir>`。
