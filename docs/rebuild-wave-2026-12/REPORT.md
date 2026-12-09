# Agent Vulhub 275 靶标复现结果报告

日期：2026-12-09
执行方式：fork `CCCougar/agent-vulhub` 的 GitHub Actions `reproduce-wave.yml`（漏洞版/修复版 × 攻击/正常 = 四场景 × 三轮）

## 结果总览

| 指标 | 数量 |
| --- | ---: |
| 覆盖 wave 环境 | 275 |
| **拆箱即用（3 轮 × 4 场景全通过）** | **265** |
| 失败 | 10 |
| 未跑 | 0 |

CI 运行：smoke `48224028826`（agent-device）、offset 0 `48224535149`（95 通过/5 失败）、offset 100 `48224512424`（99/1）、offset 200 `48224524108`（71/4）。

## 拆箱即用（265）

逐条清单见 `out-of-box.csv` / `out-of-box.md`。

## 失败清单（10）及原因

| 环境 | 类型 | 具体原因 |
| --- | --- | --- |
| browse-mcp/CVE-2026-55557 | 材料缺失 | 声明的构建输入 HTTP 404 |
| discourse/CVE-2026-27740 | 材料缺失 | 声明的构建输入 HTTP 404 |
| obot/GHSA-XWMW-PRC4-V3CR | 材料缺失 | 声明的构建输入 HTTP 404 |
| weknora/CVE-2026-22687 | 材料缺失 | 声明的构建输入 HTTP 404 |
| ai-engine-the-chatbot/CVE-2026-8719 | 输入哈希不符 | `wp-cli.phar` 下载 sha256 与 metadata 不符 |
| forgecode/CVE-2026-57860 | 构建超时 | build > 600s |
| goose/CVE-2026-72718 | 构建超时 | build > 600s |
| vtcode/GHSA-WQGW-CRR5-CR2P | 构建超时 | build > 600s |
| zed/CVE-2025-55012 | 构建失败 | cargo/Rust 构建失败（exit 2） |
| zed/CVE-2025-68433 | 构建失败 | cargo/Rust 构建失败（exit 2） |

## 报告归档

- 265 份通过报告**全部保留**在 `results/rebuild-plan/artifacts/`（CI 原始 artifact）。
- **259 份**已用 `runner archive` 入库到本地 `environments/<id>/evidence/`，metadata 置 mechanism=passed（lifecycle 仍 draft）。
- 剩余 **6 个**为 Git LFS 环境，本地缺真实 LFS 内容导致指纹不符，无法本地归档：

| 环境 | 需下载 LFS |
| --- | ---: |
| mcp-memory-service/CVE-2026-33010 | 3531 MB |
| siyuan/CVE-2026-82233 | 708 MB |
| librechat/CVE-2026-54027 | 676 MB（已下 1/2） |
| paperclip/CVE-2026-41208 | 179 MB |
| omnigent/CVE-2026-62674 | 117 MB |
| minds-platform/CVE-2026-73678 | 114 MB |

  这 6 个**在 CI 上均已复现成功**，报告也已保留；本地归档只是需要把约 4.8GB 的 Git LFS 内容拉到本地，而 GitHub LFS 传输（直连与代理）反复 EOF/超时。要完成可用 CI 或在网络稳定时 `git lfs pull` 后重跑 `python3 results/rebuild-plan/archive_lfs.py`。

## 结论

275 个高置信候选中 **265 个（96.4%）拆箱即用**；10 个未通过均可定位到具体材料/构建原因。265 份通过报告的原始证据已完整保留，259 份已入库。
