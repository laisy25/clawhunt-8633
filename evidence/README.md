# 验证证据索引

本次验证运行于 **2026-12-28**（UTC）。参考站被测版本：`solution` 内容 SHA-256
`764c2f1e37cbbc41e1b9f6d33859507f851ec7d52ea0dc98355e159d4d0f647b`（23 个文件）；
输入素材摘要：`e05f09fed6cdcc3dfa10e6e410945761f65d4e862cd2e7e0977608c22e128db0`（25 个文件）。
该摘要按“相对路径 + 文件字节 SHA-256”计算；只在 `solution/` 或 `materials/` 内容变化时才需要重跑。
本轮版本包含：skip link 不再改写 hash 路由、860px 断点严格化、tokens 补齐至 26 个颜色项；新增两条回归测试，测试总数为 38。

环境：Python 3.14.0、pytest 9.2.0、Playwright 1.62.0、Playwright 管理的 Chromium；Windows。自动验收以 Chromium 为准。

## 结果

| 检查 | 结果 | 原始记录 |
| --- | --- | --- |
| 参考验收测试 | **38 passed** | `tests.txt`、`junit.xml` |
| rubric 计分 | **100/100**、32/32 条、4/4 闸门、status **resolved** | `verifier.json`、`verifier.txt` |
| 干净环境复跑 | 复制 `solution/` 到临时目录后 **38 passed**，`CLEAN RUN PASS` | `clean-run.txt` |
| 独立 oracle | 固定样例单价、均价、筛选计数、房贷、涨跌、时段 | `oracle.json`、`oracle.txt` |
| 题面/数据指纹 | 6 个指纹 + 联合 key | `identify.txt` |
| 与公开题包去重 | 对 #9836、#10718 逐文件比对，相同内容文件 0（范围见记录） | `cross-check.txt`、`cross-check.json` |
| 参考截图 | 1440×900 三张 + 390×844 一张，与 `materials/reference/` 同源 | `screenshots/` |

复跑命令（仓库根目录）：

```sh
python -m pytest -q tests/test_site.py
python verifier/run_verifier.py
python scripts/clean_run.py
python verifier/oracle.py --out evidence/oracle.json
python identify.py --json
sha256sum -c materials/SHA256SUMS
```

`run_verifier.py` 会重新运行测试并刷新 `tests.txt`、`junit.xml`、`verifier.json`、`verifier.txt`；`clean_run.py` 刷新 `clean-run.txt`。证据文件本身的增改不改变上面的 solution digest。

## 去重范围

`cross-check` 排除 `.git`、缓存、`evidence/`、`_dedup/`、标准许可证文本与 `SHA256SUMS`，对其余文件按字节 SHA-256 全量比较。被比较的公开团队题包：

- <https://github.com/laisy25/clawhunt-9836-eaves-post>（EAVES POST，平台跳跃题包）
- <https://github.com/laisy25/clawhunt-10718-voice-dashboard>（舆情监测台，数据看板题包）

两者在比较范围内与本包相同内容文件均为 **0**。这不是平台全量查重；平台全量比对由平台执行，本包只对有权查看的公开样本负责。

## 截图

`screenshots/` 是参考站同版本实拍（脚本 `materials/render_reference.py`；与 `materials/reference/` 一致）。截图使用全新浏览器上下文，不含 localStorage 预约/收藏数据，不出现真实个人信息。

## 边界与未覆盖项

- 自动验收只覆盖 Chromium 桌面与 390/1024/1440 视口；未验证 Safari、真实手机、屏幕阅读器实机或性能基准。
- 预约、收藏、对比为浏览器本地状态，不验证跨设备或多用户并发。
- 未执行平台全量题包查重；本地只对上述两个公开题包和本包自身做了逐文件比对。
- 未做真实贷款、置业或投资建议的验证；所有数据与人物均为合成。
- 最终 git 提交号不写入本仓库（避免每次补日志都形成新版本）；提交号在仓库外的交付说明中给出。
