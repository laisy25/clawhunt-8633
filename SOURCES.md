# 《栖湾找房》来源、制作方式与权利范围

## 1. 制作方式与来源披露

- 本题包是为 **Visual Coding 评测**制作的原创合成题。题面、数据、插画、参考站、测试与验收表均为本次制作。
- 制作过程使用 **AI 辅助**（DeepSeek Harness agent 工具链）生成、修改、实跑和核对；不宣称有真人设计师、前端工程师或外部执业者署名、委托或背书。
- 这是一道**合成委托**，**不是真实委托脱敏**，也不是真人从业者按真实项目制作。无真实客户、真实机构、真实房源、真实交易或验收记录。我们不声称满足客户来源条款中的“真实委托脱敏 / 从业者项目”路径，也不申请豁免；该来源路径是否被接受由平台与买方判断。
- 数据、人物、地址、价格、日期与邮箱全部为虚构：房源地址以“（虚构）”结尾，顾问邮箱使用保留域 `@qiwan.example`；没有真实手机号、证件号、账号或有效凭证。自动化测试中的手机号（如 `13800000000`）只是输入校验用的合成样例，不写入题包数据。
- 未复制任何第三方图片、字体、地图、图标、文案或业务数据集。页面使用系统字体；插画为脚本生成的几何 SVG；参考站为原生 HTML/CSS/JS 自写。

## 2. 逐项来源

| 内容 | 来源 / 生成方式 | 权利说明 |
| --- | --- | --- |
| `task/brief.md`、`task/feedback/round-1/2.md`、`task/DOM_CONTRACT.md` | 本次原创撰写；两轮反馈为模拟项目演进 | CC BY 4.0 |
| `materials/data/listings.json`、`agents.json` | `materials/generate_data.py`，固定种子 20261228，基准日 2026-12-28 | CC BY 4.0；数据完全合成 |
| `materials/assets/*.svg` | `materials/generate_assets.py` 用几何图形原创绘制，12 张，无照片 | CC BY 4.0 |
| `materials/design/tokens.json`、`VISUAL_SPEC.md`、`materials/README.md` | 本次原创 | CC BY 4.0 |
| `materials/reference/*.png` | `materials/render_reference.py` 以同版本参考站截图生成；无个人数据 | CC BY 4.0 |
| `solution/` | 本次原创静态站；数组由 `scripts/sync_solution.py` 从上述 JSON 同步 | 代码 MIT；其中数据/插画按 CC BY 4.0 |
| `tests/`、`verifier/`、`scripts/`、`identify.py` | 本次原创；oracle 不 import 参考站代码 | MIT |
| `rubric.md`、`README.md`、`evidence/` | 本次原创；证据是实际运行的输出/截图 | 文档 CC BY 4.0；代码类证据 MIT |
| `LICENSE-DOCS.md` 中的 CC BY 4.0 法律文本 | Creative Commons 官方文本，取自 <https://creativecommons.org/licenses/by/4.0/legalcode.txt> | 仅作许可证文本，不属于题目素材；官方页面为准 |

验证工具 `pytest`、`playwright`、`Chromium` 为可选外部工具，不随包再分发；其许可证归各自项目。

## 3. 可追溯与可复现

- 数据：`python materials/generate_data.py` 可重建 `listings.json` 与 `agents.json`；固定种子，输出逐字节确定。
- 插画：`python materials/generate_assets.py` 可重建 12 张 SVG。
- 参考截图：`python materials/render_reference.py` 从同版本参考站重拍四张截图（需 Playwright + Chromium）。
- 参考站数据：`python scripts/sync_solution.py` 从 materials 同步 `solution/data` 与 `solution/assets`。
- 校验：`materials/SHA256SUMS` 记录素材/脚本/参考截图哈希；`tests/test_site.py` 会重新生成并比对；`identify.py` 记录题面与数据指纹。
- 数值：`verifier/oracle.py` 只依赖 Python 标准库，独立实现单价、均价、涨跌幅、房贷与预约计数；测试在浏览器中与它比对。
- 去重：`scripts/cross_check.py` 可对其它题包做逐文件内容哈希比对；`evidence/cross-check.txt` 记录本次与团队公开题包 #9836/#10718 的比对结果。平台全量查重由平台执行，本包只对有权查看的公开样本负责。
- 测试记录写明了被测版本的 `solution` 内容摘要（见 `evidence/verifier.json`）；最终提交号在仓库外的交付说明中给出。

## 4. 授权范围

- **代码**（`solution/`、`verifier/`、`tests/`、`scripts/`、`identify.py`、生成脚本和参考站 JS/CSS）：**MIT**，见 `LICENSE`。
- **文本、数据、插画与参考截图**（`task/`、`materials/` 中的内容、`rubric.md`、`README.md`、`SOURCES.md`、证据中的截图）：**CC BY 4.0**，见 `LICENSE-DOCS.md`。
- 上述授权允许复制、再分发、改写、制作衍生作品，并明确覆盖 **AI 模型训练、评测与改写加工**；商用亦可，但须遵守相应许可条件（MIT 保留版权与许可声明；CC BY 4.0 署名、注明修改、保留权利声明）。本包不包含需要单独授权的第三方素材。
- 许可不包含：商标式使用“栖湾找房”作为真实机构、或把合成数据当作真实房源/贷款信息使用；也不对本包中的演示计算作任何投资或信贷承诺。

## 5. 隐私与合规

- 无真实生产数据、无真实客户清单、无个人手机号/证件/住址、无付款或登录凭证。
- 预约、收藏、对比只存在用户当前浏览器的 `localStorage`；页面不向任何服务器发送数据，参考站无网络请求。
- 如果未来接入真实业务数据，必须重新评估来源、授权与隐私；当前版本明确不适用。

## 6. 披露边界

来源路径的适用性不由本包自行认定。我们如实记录制作方式、授权范围与未确认条件；不编造真实委托、真人署名、从业身份或授权，不宣称已获得买方对来源条款的豁免。若买方要求“真人从业者设计”或“真实委托脱敏”证据，本包无法提供，应按买方补充要求处理。
