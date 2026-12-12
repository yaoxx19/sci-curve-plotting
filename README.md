# 绘图规范skill

用 Python 和 Matplotlib 画论文曲线图。默认画布宽 9.0 cm，单幅曲线图高 5.2 cm，全图 11 pt，导出 600 dpi PNG、PDF 和 SVG。

**图例完整放在绘图区内。** 程序先检查常见位置，再按图例实际大小搜索图内空白。没有合适位置时会提示调整标签、列数或面板布局。校验与保存时都会检查图例是否越界或遮挡数据。

## 使用

将仓库作为 Codex 技能安装到 `~/.codex/skills/sci-curve-plotting`，在新会话中使用 `$sci-curve-plotting`。也可以在仓库根目录运行以下命令，创建一个独立的绘图项目。需要 Python 3.10 或更高版本、Times New Roman，中文图还需要 SimSun。

```sh
python scripts/init_plot_workspace.py --dest ../my-plots
python -m pip install -r ../my-plots/requirements.txt
python ../my-plots/templates/line_plot_template.py --demo
```

示例使用合成数据。正式绘图请按 [模板与 CSV 列名](assets/sci_plot_workspace/README.md) 准备数据，复制模板到项目的 `scripts/`，核对单位、范围与刻度，去掉 `--demo` 运行。初始化脚本会保留已有文件，若发现内容冲突会提示另选目录。

[技能入口](SKILL.md) · [完整规范](assets/sci_plot_workspace/AGENTS.md) · [绘图样式与校验](assets/sci_plot_workspace/style/plot_style.py)
