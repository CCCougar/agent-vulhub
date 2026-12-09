# 单环境实测 + 深挖状态（更新）

日期：2026-12-09

## 本轮新增

新增了**单环境 dispatch 通道**：把 `.github/workflows/reproduce.yml` 从自建 runner 改为 `ubuntu-latest`、超时 1800s，推送到 fork（commit `f9f884c7`）。现在可对任意环境单独复验。

## 已实测

### claude-code/CVE-2025-64755 —— ✅ 通过并归档
- 改为 `provenance.kind = "binary"`（`publisher="Anthropic"`），两变体用 `artifact` 指 npm tarball；`runner check` 通过。
- 单环境 dispatch（run `48292070266`）：**3 轮 × 4 场景全过（12/12）**，报告已 `runner archive` 到本地。
- 结论：binary provenance 路径可行，该环境从"非 wave 待处理"变为**已验证**。

### vllm/CVE-2026-54234 —— ❌ CPU 解释器复现不了（确认需 GPU）
- 单环境 dispatch（run `48292116113`）：构建成功，3 轮都跑完，但**每轮 vulnerable-attack 都挂在 `vulnerable_effect_observed`**。
- 证据：`triton_interpret=true`、`cuda_available=false`，vulnerable 返回 `recovered_token_ids=[0,0,0,0,0,0]`，期望至少一个 `>= vocab_size(100)` 的越界 id。
- 结论：`TRITON_INTERPRET=1` 的 CPU 解释器与真实 GPU kernel 行为不一致（tie-break/掩码差异），**无法忠实触发漏洞**；原备注正确，需可透传 GPU 的主机。保持 draft。

## 之前已修（尚未 CI 复验）

- **browse-mcp/CVE-2026-55557**：改用 npm tarball（含完整 src，gitHead 与 pinned commit 一致）+ 放宽 Dockerfile 顶层校验。
- **ai-agent-automation/CVE-2026-54520**：patched 从带 bug 的合并提交 `3f589293` 重固定为真正的修复提交 `f49ec7e`。
- **discourse / weknora / ai-engine-the-chatbot**：Debian 安全池 .deb 重固定到当前 deb12 版本 + wp-cli.phar 固定 v2.11.0。
- **zed ×2**：`ulimit -n 524288` 无权限 → 软失败 65536。
- **forgecode / goose / vtcode**：工作流超时 600→1800。

## 仍阻塞

| 环境 | 结论 |
| --- | --- |
| obot | 传递依赖 `mcp-oauth-proxy` 伪版本不可得（proxy/GitHub 404） |
| warp | denylist 判定为自镜像正则，真正入口在 GUI app crate 内 |
| astron-rpa | 有意只做模块级机制（maintainer draft-only） |
| vllm | CPU 解释器不忠实，需 GPU |

## fork 上的提交
- `407bdf3e`：wave 清单 spring-ai 指纹重绑
- `f9f884c7`：单环境工作流 + claude-code binary provenance

## 工作区（未提交）
257 归档 + 8 个失败修复 + browse-mcp + ai-agent-automation + claude-code（已归档）。
