# 晴窗 · 本地预览

双击打开 [index.html](index.html)。页面通过本地脚本加载绘图数据，无需服务器、联网或安装依赖。

- 顶部切换角色。右侧选择十种表情，或启用带轻摆的呼吸与眨眼、口型循环。
- “查看部件”可隔离一个图层，恢复“完整合成”即可继续查看组合动画。
- “打开当前表情 SVG”指向该角色的独立透明立绘。
- 系统开启减少动态效果时，呼吸和眨眼默认关闭，仍可手动启用。

编辑 `tools/designs.py` 的设定或 `tools/build_art.py` 的路径后，从仓库根目录执行 `PYTHONDONTWRITEBYTECODE=1 python3 tools/build_art.py`，同步 SVG、分层清单及预览数据。

安装 CairoSVG 后可给同一命令加上 `--png`，一起更新 840 × 1300 的透明 PNG。
