# agents.computer 补漏覆盖日志（2026-12-08）

范围：`agents.computer`（OSWorld / AndroidWorld / MobileWorld / WebArena）。产出：`yaml/supplement_agents_computer.yaml`，53 条新条目，`check_new.py ... agents.computer` 结果为 0 errors。

## 1. 检索记录

### Semantic Scholar 引用滚雪球（`/graph/v1/paper/arXiv:<id>/citations`）
种子共 19 个：2609.38008 HybridCUA、2610.22234 OS-Helix、2609.05374 CUA-Universe、2611.23860、2611.03634、2611.18715、2610.20939、2610.05861、2610.26828、2610.37786、2608.02352、2510.17790 UltraCUA、2509.02544 UI-TARS-2、2508.09123 OpenCUA、2605.25624、2509.15221 ScaleCUA、2606.17321、2604.06126、2512.19432 MobileWorld。
- 第一轮每个种子取第 1 页（limit=100），去重后 348 篇。
- 补翻页：2509.02544 offset 100/200、2508.09123 offset 100/200、2512.19432 offset 100/200，新增 160 篇，多为 2026-05 以前的工作。
- 遇到 429 时退避重试，最终所有请求都成功。

### arXiv API（https，按提交日期倒序）
- `abs:OSWorld`(150)、`abs:AndroidWorld`(120)、`abs:WebArena`(120)、`abs:"MobileWorld"`(60)、`abs:"computer-use" AND abs:synthes*`(80)
- `abs:"GUI agent*" AND abs:synthes*`(100)、`abs:"GUI agent*" AND abs:environments`(100)、`mobile AND agent* AND synthes* AND GUI`(80)、`"web agent*" AND environment* AND synthes*`(80)、`"computer-use" AND (CLI OR terminal OR code)`(80)、`(macOS OR Windows) AND "GUI agent*"`(60)、`GUI AND trajectories AND dataset`(80)
- `macOS AND agent*`(60)、`Windows AND (computer-use OR GUI agent)`(60)、`"web agent*" AND (synthes* OR environment*) AND WebArena`(80)、`mobile AND agent* AND environment* AND (AndroidWorld OR MobileWorld)`(80)
- `id_list` 批量取元数据 3 批（候选、经典条目、补充）。最后一批遇到 "Rate exceeded"，改为抓 arxiv.org/abs 页面的 meta 标签。
- 首轮用 http 时返回 301 空文件，之后改用 https 加 `-L`。

### 一手页面核验
- 抓取 arXiv HTML 62 篇：提取作者/机构块和 GitHub/HF 链接，并扫描可疑文本与隐藏文本。
- HybridCUA 没有 HTML 版，下载 PDF 后用 pdftotext 抽取机构与方法；MolmoWeb2 只有 allenai.org 上的 PDF。
- GitHub 用 `gh api` 只读查询仓库是否存在、创建时间和 README；HF 用 `/api/datasets|models` 查询创建时间、许可和 gated 状态，并读取少量 dataset card。

### WebSearch：共用 5 次（上限 20）
1. computer-use agent training dataset released Hugging Face November 2026
2. macOS computer-use agent training environment synthetic tasks verifiable 2026
3. WindowsAgentArena training data synthesis Windows computer-use agent open-source trajectories 2026
4. open-source mobile agent RL environment simulated apps verifiable tasks AndroidWorld MobileWorld 2026 release
5. GUI agent trajectory dataset environment synthesis arXiv December 2026 OSWorld

## 2. 已加入条目（53）
- 三个已知漏项均已核实并加入：HybridCUA 2609.38008（open: full，GitHub ZJU-REAL/HybridCUA 加 HF HybridCUA-8K，模型标注为 coming soon）、OS-Helix 2610.22234（open: data，代码仓库标 Coming Soon）、CUA-Universe 2609.05374（open: data，只有 HF 数据集，没有代码仓库）。
- 桌面/混合 GUI+CLI：recreationworld, mage-cua-forge, toolcua, os-wizard, softwaregym, opencomputer, echoverse, scalecua-verigen, evocua, faragen-1-5, cua-master, cua-lite, chainworld, learnweak, autoplay, pc-agent-e, anchor, autoguiworld, guirilla, videoagenttrek, watch-and-learn, tongui, windowsagentarena
- 移动端：openmobile-2, gui-genesis, mobilegen, gsar, bluelm-gui, ui-genie, androidworld-generalization, androidlab, aitw, guiodyssey, qwen-ui-agent（跨移动、桌面和 web）
- Web：infiniteweb, autowebworld, webchain, synweaver, browserforge, webstar, openwebrl, ui-simulator, webworld, webserv, mind2web, webrl, nnetnav, webgym, molmoweb, molmoweb2

## 3. 考察后未收录（理由）
- OpenGCUA 2610.22200：harness 性质，只发布评测轨迹。
- CUAnything 2612.02927：把 AutomationBench/OfficeQA 改造成评测，没有训练增益，也没有发布。
- PhoneHarness 2606.14832：基准。
- PhoneCLI 2609.35671、deeplinks 2609.30887、DroidTool 2609.06792：推理时方法，没有数据或环境产出。
- EE-MCP 2604.09815：没有代码。
- Latent Failure / OS-RecoveryTrain 2610.27645：仓库 xu-hu-2002/os-recovery 返回 404，且与 RoTS 重叠。
- ScaleWoB 2605.25160：偏基准，没有训练增益。
- Trustworthy synthetic web envs 2608.21898（UPenn）：没有代码，PPO 实验规模小。
- WebFactory 2603.05044：只有 10 个站点，只在自建基准上评测。
- SEE 2607.18046：仓库只有 README。
- PhoneBuddy 2606.23049：在已有 PhoneWorld 上的训练配方（AndroidWorld 83.2），没有新的数据或环境。
- MobileRL 2509.18119：RL 框架，不是数据管线。
- MAI-UI 2512.22047：已被 Qwen-UI-Agent / MAI-Gym 覆盖。
- UI-Venus-2 2609.00028：只发布权重，未找到数值。
- Xiaomi-GUI-0 2606.31410、HyMobileAgent 2607.14548、Step-GUI 2512.15431、Sage S2.1：闭源报告，数据管线信息少。
- Mobile-Agent-v3.5 2602.16855：属于已有 gui-owl 条目的更新。
- DreamGym 2511.03773：通用方法，归 infra.env。
- Aguvis 2412.04454：数据聚合，与 multimodal.gui 重叠。
- Synatra 2409.15637、Learn-by-Interact 2501.10893：较早，未核验发布情况。
- TreeCUA 2602.09662：增量小。
- CUA-Sandbox 2609.32750：基础设施效率工作。
- SEA / Evolving in Tasks 2508.04037（Lenovo）：只写了 "plan to release"，属于较早的 OSWorld 方法。
- OmegaUse 2601.20380（Baidu）：模型报告；合成管线没有发布，只发布离线基准 OS-Nav，没有看到 AndroidWorld 数值。
- UI-Oceanus 2604.02345（PKU/腾讯微信）：用探索数据做 forward-dynamics CPT；只在微信小程序内部基准上评测，没有发布。
- OSExpert 2603.07978：只在自建 OSExpert-Eval 上有增益，发布的是评测集和探索代码，偏基准。
- Covering Human Action Space / CUActSpot 2605.12501（Microsoft）：渲染式复杂交互数据加基准，偏 grounding，应归 multimodal.gui，未深查。
- DynamicGUIBench 2604.25380：基准。
- 移动端世界模型 2605.10347：world model 研究，没有数据管线产出。
- Apollo / Interaction as Intelligence II 2510.27630：异步人机 rollout，领域偏长程专业任务，未深查。
- 只看了摘要、未深查：HyWe 2610.16319（搜索+操作，可能属 agents.search）、Video-as-Experience 2611.18747、TutorialGUI 2611.41263、MAGE manuals 2610.23012、Demo2Tutorial、GUI-ReWalk 2509.15738、HATS 2603.12138、MobileGUI-RL、Code2World、AppDeltaWorld、STAMP、MobileForge、JarvisGUI。
- 只是基准、不是管线：OSWorld 2.0、MacArena、MacAgentBench、macOSWorld、OS-Omni、OSWorld-Science、OSWorld-Pro、PhoneBench、WebArena-Pro、Workflow-GYM、MobileWorld-Safety、AndroidDaily、WindowsWorld、SaaS-Bench、ShopGym。

## 4. 超出本子域的发现（仅记录）
- work.general：Cowork-Gym 2610.17670、CoworkEnv 2610.24960
- agents.tool：Terrarium 2610.14860
- agents.general / infra.env：CompoWorld 2609.33665、Recursive Environment Scaling 2610.16397
- coding.terminal：AutoEnvScaling 2610.14163、TerminalWorld Multimodal 2612.00173
- agents.search：DR Tulu 2 2612.02821、WebRelay 2612.02298
- multimodal.gui：DeskForge-1M 2610.02320、Screen2AX 2507.16704、CUActSpot 2605.12501
- engineering.cad：ComAct 2606.13239
- work.health：MedUIGym 2611.30983
- infra.autobench：Screen2Bench 2611.39246、FinCUABuild 2609.07603
- 其他：Gym-Anything-RT 2610.37567；Datoric computer-use-agent-traces-250k（商业 gated HF 数据）
- 与已有条目相关的线索：HF 组织 cua-lite 下有 `cua-lite/CUAGym`，与已有 cua-gym 条目的开放状态冲突有关；LearnWeak 使用 EvoCUA-8B；Mage RL 使用 ScaleCUA 的 1,988 个任务；OpenWebRL 和 MolmoWeb2 的 RL 任务都来自 WebGym。

## 5. 疑似注入指令检查
本轮没有发现面向 AI 的注入指令。以下命中经人工判读，均为正常内容：
- https://arxiv.org/html/2607.28074（Echoverse）：脚本标为 "SUSPICIOUS"，实际是论文给 judge 的提示词，要求忽略 agent 的自我报告。
- HIDDEN 命中都是折叠的附录提示模板标题：OS-Helix、ToolCUA、SoftwareGym、ScaleCUA、UI-Oceanus 2604.02345、OSExpert 2603.07978、WebGym 2601.02439。
- HybridCUA PDF 中有一段正常的 AI 辅助写作声明。
- 读取的 HF dataset card（allenai MolmoWeb*/molmoweb2-rl-tasks、microsoft/webgym_tasks）没有异常指令。

## 6. 未能核实
- OS-Helix 数据集的行数；CUA-Universe 的 HF 上传者 tingtingg 与作者的关系。
- SoftwareGym 的 HF 数据集（GothamLegend）具体内容；OpenComputer 任务数据是否完整；InfiniteWeb 生成的网站数据是否发布；WebRL 课程生成的任务集是否发布；AITW 当前的托管位置。
- 以下条目的机构取自 GitHub/HF 组织或博客，没有在论文中看到：Mage、FaraGen1.5、AndroidLab、WebRL、NNetNav、Mind2Web、GUIOdyssey、CUA-Lite（RDI 博客）。TongUI 缺机构信息。
- MolmoWeb 的机构取自致谢中的 Ai2 和 HF 组织 allenai，作者块没有解析出来。MolmoWeb2 只有 allenai.org 的 PDF，没有 arXiv 版本，日期按 HF 数据集创建时间 2026-12 计。
- 多个条目的许可证；GSAR 的 AndroidWorld 具体数值；CUA-Lite 的 RL/SFT 数值；SCALECUA checker 的具体形式；OS-Wizard 的校验方式。
- MolmoWeb、MolmoWeb2、WebGym 都没有报告 WebArena，因此没有加 mirrors。
