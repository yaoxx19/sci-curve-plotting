# sci-curve-plotting

用 Python 和 Matplotlib 绘制、修改和检查 SCI 论文图件。仓库提供统一样式、自动校验和六类模板，涵盖折线图、散点图、直方图、箱线图、柱状图和多面板图。

## 绘图规范

### 画布与字体

| 项目 | 规则 |
| --- | --- |
| 画布尺寸 | 图宽固定为 9.0 cm，单幅曲线图标准高度为 5.2 cm。仅在内容无法清晰容纳或需要多面板布局时调整高度，记录实际高度和原因。 |
| 字体 | 英文和数字使用 Times New Roman，中文使用宋体（SimSun）。绘图前检查字体，缺少 Times New Roman 时先征得用户同意，再使用 Tinos、Liberation Serif 或 Nimbus Roman。 |
| 字号 | 坐标轴标签、刻度、图例、面板编号和注释统一为 11 pt。轴标签和图例不加粗。 |
| 版面 | 白底，默认不加图内标题、网格线或额外外框。避免阴影、渐变、立体效果和复杂纹理。 |

### 坐标轴与刻度

- 保留四边黑色轴框，建议线宽 0.8–1.0 pt。坐标轴标签和刻度使用黑色。仅在左侧和下方显示朝内的主刻度，关闭次刻度。
- 横纵轴首尾均有刻度，间隔均匀，数字清晰。用户指定的轴限与刻度间隔必须严格执行。零刻度统一显示为 `0`，其余刻度按需要保留精度。
- 轴标签采用“变量 (单位)”格式，变量用斜体，单位、说明性下标、数字下标和减号用正体。无量纲且无显示单位的变量只写符号，省略括号和占位符。

| 物理量 | Matplotlib 标签写法 |
| --- | --- |
| 位移 | `r"$s$ (mm)"` |
| 动应力 | `r"$\sigma_{\mathrm{d}}$ (kPa)"` |
| 无量纲比值 | `r"$r$"` |

### 曲线、标记与图例

- 曲线建议线宽 1.2–1.5 pt，标记大小 4–5 pt。多条曲线用不同线型或标记配合颜色区分，保证灰度打印时仍可辨认。
- 零值参考线采用 0.6–0.8 pt 的细虚线。柱状图和箱线图使用简洁、克制的配色。
- 多组数据配图例。图例用简短标签，数字用正体，边框省略或使用极细线。确定边距后调用 `place_legend()`，将图例完整放在所属绘图区内，避开数据、标注和其他图例。空间不足时精简标签、调整列数或拆分面板，再检查布局。

### 批量绘图

- 统一调用 [样式模块](assets/sci_plot_workspace/style/plot_style.py)。同批图共享尺寸、边距、字体、线宽、颜色、线型、标记和输出设置。同一物理量、试验组或模型在整批图中使用相同的颜色、线型、标记和名称。
- 直接比较同一变量时，尽量统一轴限、主刻度间隔和数值精度。图例顺序、列数与位置尽量一致。若统一范围影响比较，或共同位置遮挡数据，可逐图调整。

### 导出与检查

- 保存前调用 `validate_figure()`，核对画布尺寸、字体字号、轴标签、首尾刻度、零刻度及遮挡情况。单幅曲线图启用 `enforce_curve_height=True`，调高时用 `height_adjustment_reason` 记录原因。
- 通过校验后调用 `save_figure()`，同时导出同名的 600 dpi PNG、PDF 和 SVG。使用 `bbox_inches="tight"` 并保留适当边距，避免裁切标签。
- 打开最终图件检查文字、上下标、单位、图例和数据是否清晰，确认矢量文件保留文字。批量图件并排检查绘图区比例、留白、配色和排版。

## 使用

绘图需要 Python 3.10 或更高版本、NumPy、Matplotlib 和 Times New Roman。中文图还需要宋体（SimSun）。

### 在 Codex 中使用

解压 ZIP，将包含 `SKILL.md` 的文件夹命名为 `sci-curve-plotting`。可以直接把解压后的文件夹路径发给 Codex，请它安装技能、检查依赖并试画一张示例图。安装后在新会话中附上表格，输入以下请求。

> 使用 $sci-curve-plotting 画两条曲线。以 s 列为横轴，单位 mm，以 q_1 和 q_2 列为纵轴，单位 kPa。

### 直接使用 Python

在解压后的仓库根目录运行以下命令，创建绘图项目并试画示例图。

```sh
python scripts/init_plot_workspace.py --dest ../my-plots
python -m pip install -r ../my-plots/requirements.txt
python ../my-plots/templates/line_plot_template.py --demo
```

示例使用合成数据。正式绘图请按 [模板与 CSV 列名](assets/sci_plot_workspace/README.md) 准备数据，复制模板到项目的 `scripts/`，核对单位、范围与刻度，去掉 `--demo` 运行。初始化脚本会保留已有文件，若发现内容冲突会提示另选目录。

[技能入口](SKILL.md) · [完整规范](assets/sci_plot_workspace/AGENTS.md) · [绘图样式与校验](assets/sci_plot_workspace/style/plot_style.py)
