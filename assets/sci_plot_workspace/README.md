# 可移植 SCI 绘图工作区

此工作区由 sci-curve-plotting 的 `scripts/init_plot_workspace.py --dest <目标目录>` 初始化。
Python 3.10 及以上；在所选 Python 环境运行 `python -m pip install -r requirements.txt`。
需安装 Times New Roman；中文图还需 SimSun。字体文件不随包分发，缺少 Times New Roman 时按 AGENTS.md 提示处理。

先读 [绘图规范](AGENTS.md)。全部绘图导入 `style/plot_style.py`，统一设置画布尺寸、字体、坐标轴和刻度。多组数据调用 `place_legend()` 在绘图区内选择无遮挡的位置，保存前调用 `validate_figure()` 检查布局。脚本用自身路径定位工作区，可以从其他目录启动。

将相应模板复制到 `scripts/`，接入真实数据并按本次需求修改标签、单位、轴范围和刻度。清洗数据进入 `data/processed/`，原数据保持不变；通过校验后以 `save_figure()` 输出 PNG（600 dpi）、PDF、SVG。

| 模板 | 默认 CSV（data/ 下） | 列名 |
|---|---|---|
| line_plot_template.py | line_plot_data.csv | s,q_1,q_2 |
| scatter_plot_template.py | scatter_plot_data.csv | s,sigma_d,group |
| histogram_template.py | histogram_data.csv | r |
| boxplot_template.py | boxplot_data.csv | p_c,epsilon_p |
| barplot_template.py | barplot_data.csv | p_c,E_d,sd |
| multi_panel_template.py | multi_panel_data.csv | s,sigma_d,epsilon_p |

模板缺少真实数据默认报错。只为检查安装可显式运行 `python templates/line_plot_template.py --demo`；合成示例输出名带 `demo_`，处理数据放在 `data/processed_demo/`，不能作为研究结果。模板是起点，正式稿必须按实际图件检查布局与科学含义。
