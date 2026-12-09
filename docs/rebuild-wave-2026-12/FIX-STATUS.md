# 修复状态：10 个失败 + 5 个非 wave

日期：2026-12-09

## 已修复（改动已落盘，待 CI 复验）

| 环境 | 问题 | 修复内容 |
| --- | --- | --- |
| discourse/CVE-2026-27740 | 3 个 Debian 安全池 .deb 404 | 重固定到当前 deb12 版本（ca-certificates deb12u2、openssl/libssl3 deb12u2）+ 重算 SHA256 |
| weknora/CVE-2026-22687 | 3 个 postgresql-15 .deb 404 | 重固定到 15.20-0+deb12u1 + 重算 SHA256 |
| ai-engine-the-chatbot/CVE-2026-8719 | 10 个 php8.2/libexpat1 .deb 404 + wp-cli.phar 哈希不符 | .deb 重固定到 php8.2 8.2.36-1~deb12u1 / libexpat1 2.5.0-1+deb12u5；wp-cli.phar 固定到 v2.11.0 |
| zed/CVE-2025-55012 | 构建内 `ulimit -n 524288` 无权限（Operation not permitted） | 改为 `(ulimit -n 65536 2>/dev/null || true)` |
| zed/CVE-2025-68433 | 同上 | 同上 |
| forgecode/CVE-2026-57860 | build 超 600s | 工作流调用改 `--timeout 1800` |
| goose/CVE-2026-72718 | build 超 600s | 同上 |
| vtcode/GHSA-WQGW-CRR5-CR2P | build 超 600s | 同上 |

改动文件：3 个 metadata.toml、2 个 zed Dockerfile、1 个工作流（.github/workflows/reproduce-wave.yml）。
`python3 -m runner check` 仍通过（362 环境）。

## 阻塞（本环境无法修复）

| 环境 | 原因 |
| --- | --- |
| browse-mcp/CVE-2026-55557 | 上游仓库 That1Drifter/browse-mcp 已删除（GitHub API 404），源码归档不可得 |
| obot/GHSA-XWMW-PRC4-V3CR | 依赖 github.com/obot-platform/mcp-oauth-proxy 的伪版本在 proxy.golang.org 404，且仓库/commit API 也 404 |
| vllm/CVE-2026-54234 | 需要可透传 NVIDIA GPU 的主机 |

## 5 个非 wave 的结论

| 环境 | 结论 |
| --- | --- |
| warp/CVE-2026-48721 | 探针自行重建 denylist、未调用产品真实裁决入口；需改 reproduce.py（可做，需理解上游入口） |
| ai-agent-automation/CVE-2026-54520 | 修复版上游提交自身有 resolvedPath/outPath 变量错误；上游仓库 API 404，需另找修复版 |
| astron-rpa/CVE-2026-108159 | Dockerfile 只安装部分产品（维护者此前有意保持 draft-only），补全成本高 |
| claude-code/CVE-2025-64755 | 实为 npm 二进制产物环境（source_url=registry.npmjs.org tarball），不在源码 wave；需按 binary provenance 单独处理 |
| vllm/CVE-2026-54234 | GPU 阻塞 |

## 工作区状态

- 257 个环境的归档改动（metadata + evidence）**仍未 commit/push**。
- 上述修复也未 commit/push。
- 若要复验：把归档+修复推到 fork main，重发 3 个 slice；`_current_passed` 会跳过未改动的已归档环境，预计只重跑约 16 个（10 失败 + 6 个 LFS 未归档）。其中 browse-mcp、obot 预计仍失败。

## 下一步（等你指令）

1. 是否推送归档+修复到 fork 并重跑复验？
2. 是否继续深挖 warp / ai-agent-automation / astron-rpa / claude-code 这 4 个非 wave？
