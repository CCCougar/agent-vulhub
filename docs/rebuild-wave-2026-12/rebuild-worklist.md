# Rebuild candidate list / 重验候选清单

更新于 2026-12-09。结论：0 个“当前已验证通过”；275 个高置信可重验候选。

## 指纹漂移结论（更正）

- 本地测到 10 个 wave 条目指纹不符，其中 9 个是**本机未安装 git-lfs、inputs/ 只有 134B 指针**造成的假象。
  fingerprint 会对 environments/<id>/inputs/ 的真实字节做哈希，指针态与内容态不同。
  证据：LFS 指针里的 sha256 与 metadata.build.inputs.sha256、以及 media.githubusercontent.com 服务端 ETag 三者一致；
  而指针文件自审计以来没有任何 git 改动，故拉取真实内容后指纹必然复原。CI 的 select job 在校验前先执行 git lfs pull。
- 只有 1 个是真实变更：in-spring-ai-s-tool-calling-support/CVE-2026-59318（重写 metadata + 回填镜像 digest + 新增 fixture classpath 文件）。
  已于 2026-12-09 将其 wave 条目指纹从 6783... 重新绑定为 61442c...；rebuild_wave --offset 70 --limit 1 通过。

## 本地/CI 注意事项

- 本地要跑 wave，需先安装 git-lfs 并执行：git lfs install && git lfs pull --include='environments/<id>/**'
- CI(.github/workflows/reproduce-wave.yml) 已在 select 前 git lfs pull，无需手工处理这 9 个。
- 不要把 9 个 LFS 条目的指纹改成指针态，否则 CI 拉取真实内容后会反过来不匹配。

## 分层

| 层 | 数量 | 含义 |
| --- | ---: | --- |
| 1 可重验 | 275 | 配方完整、历史通过 |
| 2/3 待修 | 5 | 3 个卡点 + astron-rpa + claude-code/64755 |
| 4 空壳 | 82 | 54 闭源 / 17 无修复 / 11 平台或其他 |

## Tier 1 全清单（按产品分组，括号为 wave index，L = 本地 LFS 假象）

- agent-device x1: GHSA-M7Q5-6423-2MWQ(0)L
- agenticmail x1: CVE-2026-57495(1)
- agenticseek x1: CVE-2026-72776(2)
- ai-agent-automation x1: CVE-2026-54519(3)
- ai-engine-the-chatbot x1: CVE-2026-8719(4)
- banks x1: CVE-2026-61536(15)
- bifrost x1: CVE-2026-90898(16)
- browse-mcp x1: CVE-2026-55557(17)
- chainlit x1: CVE-2026-45018(18)
- claude-code x1: CVE-2025-66032(20)
- claude-code-action x1: CVE-2026-47751(19)
- contentful-mcp-server x1: CVE-2026-53957(28)
- crewai x1: CVE-2026-2287(30)
- crewai-codeinterpreter-tool-falls-back-to-sandbo x1: CVE-2026-2275(29)
- cve-2026-18236-google-adk-up-to-2-4-x-tool-confi x1: CVE-2026-18236(31)
- cve-2026-2256-poc x1: CVE-2026-2256(32)
- d265f46fc3161b31ac2e81db44d662e1 x1: CVE-2023-32786(33)
- deepchat x1: CVE-2025-66222(34)
- deepseek-mcp-server x1: CVE-2026-55604(35)
- deeptutor x1: CVE-2026-58168(36)
- discourse x1: CVE-2026-27740(37)
- dive x1: CVE-2026-23523(38)
- dynatrace-mcp x1: GHSA-PC2W-4MQ8-32QW(39)
- enclave x1: CVE-2026-22686(40)
- factoryfloor x1: CVE-2026-88063(41)
- fastgpt x1: CVE-2026-44287(42)
- flaw x1: CVE-2026-44192(43)
- forgecode x1: CVE-2026-57860(54)
- go-sdk x1: CVE-2026-34742(58)
- goose x1: CVE-2026-72718(59)
- grackle x1: GHSA-F9FF-5X35-7GFW(60)
- graphiti x1: CVE-2026-32247(61)
- hackmd-mcp x1: CVE-2025-59155(62)
- improper-neutralization-of-input-used-for-llm-pr x1: CVE-2026-78379(66)
- in-spring-ai-s-tool-calling-support x1: CVE-2026-59318(70)
- inspector x1: CVE-2025-58444(71)
- ios-simulator-mcp x1: CVE-2025-52573(72)
- java-sdk x1: CVE-2026-35568(73)
- junoclaw x1: CVE-2026-43992(74)
- kimi-code x1: CVE-2026-95660(75)
- langgenius-dify-versions-1-1-0-to-1-1-2 x1: CVE-2025-3466(83)
- langgraphjs x1: CVE-2026-48121(84)
- langsmith-sdk x1: CVE-2026-45134(87)
- litellm x1: CVE-2026-30623(94)
- mattermost-versions-10-4-x-10-4-2 x1: CVE-2025-31363(99)
- mcp-gateway x1: GHSA-g53w-w6mj-hrpp(115)
- mcp-gitlab-server x1: CVE-2026-44895(116)
- mcp-kubernetes-server x1: CVE-2025-59376(117)
- mcp-memory-keeper x1: CVE-2026-54561(118)
- mcp-memory-service x1: CVE-2026-33010(119)L
- mcp-remote x1: CVE-2025-6514(120)
- mcp-server-git x1: CVE-2025-68143(121)
- mcphub x1: CVE-2026-79745(130)
- minds-platform x1: CVE-2026-73678(133)L
- mlflow x1: CVE-2026-2611(134)
- nanobot x1: CVE-2026-19244(141)
- node-code-sandbox-mcp x1: CVE-2025-53372(146)
- notebooklm-mcp x1: CVE-2026-61647(147)
- openclaude x1: CVE-2026-42074(163)
- openclaw-mcp x1: GHSA-C4QG-MG2R-2C56(164)
- openhuman x1: CVE-2026-55743(197)
- overly-permissive-sandbox-configuration x1: CVE-2025-12695(198)
- pandasai-uses-an-interactive-prompt-function-tha x1: CVE-2024-12366(199)
- paperclip x1: CVE-2026-41208(200)L
- pgadmin4 x1: CVE-2026-17351(201)
- python-sandbox-escape-leading-to-remote-code-exe x1: CVE-2025-5120(236)
- ragflow x1: CVE-2026-75898(239)
- rails-mcp-server x1: CVE-2026-81097(240)
- rtk x1: CVE-2026-54555(250)
- safeinstall x1: GHSA-XRMC-C5CG-RV7X(251)
- serena x1: CVE-2026-49471(252)
- siyuan x1: CVE-2026-82233(253)L
- skill-ninja-mcp-server x1: CVE-2026-19328(254)
- skyvern x1: CVE-2026-82447(255)
- smolagents x1: CVE-2025-9959(256)
- spring-ai-s-support-for-anthropic-s-skills-api-u x1: CVE-2026-41863(257)
- spring-ai-s-vectorstorechatmemoryadvisor-convers x1: CVE-2026-40966(258)
- sqlbot x1: CVE-2026-32622(259)
- text-generation-webui x1: CVE-2026-35486(260)
- theia x1: CVE-2026-82217(261)
- toolhive-studio x1: CVE-2026-58197(262)
- tools x1: CVE-2026-15746(263)
- tooluniverse x1: CVE-2026-81096(264)
- vtcode x1: GHSA-WQGW-CRR5-CR2P(265)L
- warp x1: CVE-2026-48703(268)
- windows-mcp x1: CVE-2026-48989(271)
- wireshark-mcp x1: CVE-2026-43901(272)
- anthropic-sdk-typescript x2: CVE-2026-34451(5), CVE-2026-41686(6)
- anything-llm x2: CVE-2026-45403(7), CVE-2026-48116(8)
- apify-mcp-server x2: CVE-2026-46341(9), CVE-2026-50143(10)
- auto-gpt x2: CVE-2023-37273(11), CVE-2023-37274(12)
- autogpt x2: CVE-2024-1881(13), CVE-2026-26020(14)
- codex x2: CVE-2025-59532(26), CVE-2026-19591(27)
- langflow x2: CVE-2026-27966(81), CVE-2026-33873(82)
- langroid x2: CVE-2026-50180(85), CVE-2026-54769(86)
- lightrag x2: CVE-2026-85740(92), CVE-2026-86062(93)
- llama-index x2: CVE-2024-12911(95), CVE-2024-3098(96)
- markdownify-mcp x2: CVE-2025-5273(97), CVE-2025-5276(98)
- maxkb x2: CVE-2026-39417(100), CVE-2026-77516(101)
- mcp x2: CVE-2026-16584(128), CVE-2026-4270(129)
- mcp-filesystem x2: CVE-2025-53109(113), CVE-2025-53110(114)
- mcpvault x2: CVE-2026-57441(131), CVE-2026-57442(132)
- n8n-mcp x2: CVE-2026-45707(135), GHSA-8G7G-HMWM-6RV2(136)
- obot x2: GHSA-VW82-7FV8-R6GP(148), GHSA-XWMW-PRC4-V3CR(149)
- openharness x2: CVE-2026-56695(195), CVE-2026-56696(196)
- pydantic-ai x2: CVE-2026-54249(234), CVE-2026-65975(235)
- python-utcp x2: GHSA-8CP3-QXJ6-PX34(237), GHSA-9QHG-99WW-9MQC(238)
- vulnerability x2: CVE-2024-10252(266), CVE-2025-61260(267)
- weknora x2: CVE-2026-22687(269), CVE-2026-30856(270)
- zed x2: CVE-2025-55012(273), CVE-2025-68433(274)
- gitlab-mcp x3: CVE-2026-61462(55), CVE-2026-61559(56), GHSA-5648-RGJ9-V224(57)
- ibm-langflow-oss-1-0-0 x3: CVE-2026-10564(63), CVE-2026-13448(64), CVE-2026-9135(65)
- in-eclipse-theia-versions x3: CVE-2026-22551(67), CVE-2026-44688(68), CVE-2026-46580(69)
- mcp-server-kubernetes x3: CVE-2025-66404(122), CVE-2026-47250(123), CVE-2026-61459(124)
- mcp-toolbox x3: CVE-2026-11720(125), CVE-2026-14537(126), CVE-2026-14538(127)
- librechat x4: CVE-2026-22252(88), CVE-2026-31951(89)L, CVE-2026-44654(90), CVE-2026-54027(91)L
- n8n x4: CVE-2026-59207(137), CVE-2026-86996(138), GHSA-5VFW-JC4P-FJ39(139), GHSA-W46P-W7W2-FR9G(140)
- network-ai x4: CVE-2026-42856(142), CVE-2026-54051(143), CVE-2026-58481(144), CVE-2026-58482(145)
- omnigent x4: CVE-2026-62674(150)L, CVE-2026-62675(151), CVE-2026-62676(152), CVE-2026-62677(153)
- codewhale x5: CVE-2026-75859(21), CVE-2026-75911(22), CVE-2026-75913(23), CVE-2026-75914(24), CVE-2026-75915(25)
- langchain x5: CVE-2023-36095(76), CVE-2024-21513(77), CVE-2024-27444(78), CVE-2024-38459(79), CVE-2024-8309(80)
- open-webui x9: CVE-2026-28788(154), CVE-2026-44560(155), CVE-2026-44570(156), CVE-2026-45350(157), CVE-2026-45395(158), CVE-2026-59216(159), CVE-2026-59217(160), CVE-2026-70487(161), CVE-2026-87017(162)
- roo-code x9: CVE-2025-53097(241), CVE-2025-53098(242), CVE-2025-53536(243), CVE-2025-54377(244), CVE-2025-57771(245), CVE-2025-58370(246), CVE-2025-58372(247), CVE-2025-58374(248), CVE-2025-65946(249)
- flowise x10: CVE-2025-34267(44), CVE-2026-40933(45), CVE-2026-41138(46), CVE-2026-41265(47), CVE-2026-46442(48), CVE-2026-70477(49), CVE-2026-73485(50), CVE-2026-73487(51), CVE-2026-91935(52), GHSA-M99R-2HXC-CP3Q(53)
- mcp-atlassian x11: CVE-2026-73498(102), CVE-2026-77243(103), CVE-2026-77251(104), CVE-2026-77255(105), CVE-2026-77258(106), CVE-2026-77259(107), CVE-2026-77260(108), CVE-2026-77262(109), CVE-2026-77266(110), CVE-2026-77270(111), GHSA-wm45-qh3g-v83f(112)
- openclaw x30: CVE-2026-24764(165), CVE-2026-25475(166), CVE-2026-26320(167), CVE-2026-26321(168), CVE-2026-27001(169), CVE-2026-35651(170), CVE-2026-41349(171), CVE-2026-41389(172), CVE-2026-42432(173), CVE-2026-42433(174), CVE-2026-42434(175), CVE-2026-43530(176), CVE-2026-43532(177), CVE-2026-43534(178), CVE-2026-43566(179), CVE-2026-43574(180), CVE-2026-43583(181), CVE-2026-44110(182), CVE-2026-44112(183), CVE-2026-44113(184), CVE-2026-44118(185), CVE-2026-44995(186), CVE-2026-44997(187), CVE-2026-44998(188), CVE-2026-45001(189), CVE-2026-53820(190), CVE-2026-62195(191), GHSA-82RM-QCFX-2V78(192), GHSA-CWJ3-VQPP-PMXR(193), GHSA-GFG9-5357-HV4C(194)
- praisonai x32: CVE-2026-34955(202), CVE-2026-39305(203), CVE-2026-39888(204), CVE-2026-40111(205), CVE-2026-40117(206), CVE-2026-40149(207), CVE-2026-40153(208), CVE-2026-40156(209), CVE-2026-40158(210), CVE-2026-44334(211), CVE-2026-44336(212), CVE-2026-44339(213), CVE-2026-47391(214), CVE-2026-47395(215), CVE-2026-55527(216), CVE-2026-55530(217), CVE-2026-55532(218), CVE-2026-55540(219), CVE-2026-56833(220), CVE-2026-56834(221), CVE-2026-56839(222), CVE-2026-57117(223), CVE-2026-57120(224), CVE-2026-57125(225), CVE-2026-57129(226), CVE-2026-57137(227), CVE-2026-57141(228), CVE-2026-57143(229), CVE-2026-61428(230), CVE-2026-61439(231), CVE-2026-61445(232), CVE-2026-61447(233)

## Tier 2/3 与 Tier 4

见 candidates.csv。空壳建议单列为 blocked。
