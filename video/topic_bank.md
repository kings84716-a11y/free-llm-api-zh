# 视频选题库（自动生成 2026-12-27 09:01，共 39 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 117 条 → 主选题（常驻）18 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：can_try 6 / unverified 26 / avoid 85）


## 次级选题：工具位模型（视频/图像/语音，12 条）
> 不进 16GB 常驻主选题（它们不产对话），但作为创作素材保留：显存账要按扩散/语音管线单独算。
- [HuggingFace|评分60|tool:video] Lightricks/LTX-2.5
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
    判定：pipeline=image-to-video → 工具位（视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:image] facebook/sam3
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
    判定：pipeline=mask-generation → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:image] black-forest-labs/flux-3-image-klein-comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:other] facebook/dinov3-vitl16-pretrain-lvd1689m
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
    判定：pipeline=image-feature-extraction → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分48|tool:image] ideogram-ai/Ideogram-4.6-dev-Comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分44|tool:audio] ACE-Music/ACE-Music-V1-Flash
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
    判定：pipeline=text-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分40|tool:other] apple/FLiTo
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
    判定：pipeline=image-to-3d → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分34|tool:video] DataifyResearch/Minimax-h3_Singularity_V3
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3
    判定：pipeline=image-to-video → 工具位（视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分24|tool:audio] KingNish/Chotu-TTS-v0.3
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/KingNish/Chotu-TTS-v0.3
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分24|tool:audio] facebook/DeFormer
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/facebook/DeFormer
    判定：pipeline=audio-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分23|tool:audio] neuphonic/neutts-mini-1
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/neuphonic/neutts-mini-1
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分23|tool:other] facebook/ActionMeshV2
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/ActionMeshV2
    判定：pipeline=image-to-3d → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 开源大模型（8 条）
- [GitHub|评分5] vunokfertoas/codex-jailbreak
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/vunokfertoas/codex-jailbreak
- [GitHub|评分5] erfanzar/inferrax
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/erfanzar/inferrax
- [GitHub|评分5] chaochavez6098/llama-factory
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/chaochavez6098/llama-factory
- [GitHub|评分5] bumorales/text-generation-webui
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/bumorales/text-generation-webui
- [GitHub|评分4] binkljinokef/dsh-purge
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/binkljinokef/dsh-purge
- [GitHub|评分4] zeeekh35k/deepseek-pojia
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/zeeekh35k/deepseek-pojia
- [GitHub|评分3] cscsearching/ai-api-price-calculator
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/cscsearching/ai-api-price-calculator
- [GitHub|评分3] ZackO2o/WenFeng
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/ZackO2o/WenFeng

## 16GB常驻模型（6 条）
- [HuggingFace|评分81] bartowski/OPENZEKA_OpenZeka-Bilge-9B-V1.0-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/OPENZEKA_OpenZeka-Bilge-9B-V1.0-GGUF
    硬件账：Q3_K_M 4.322GiB · 8K 上下文 · 常驻余量 1.25G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/AI_Material_mechanics_assistant-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/AI_Material_mechanics_assistant-GGUF
    硬件账：Q4_K_M 4.361GiB · 16K 上下文 · 常驻余量 1.9G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/qwen2.5-7b-abliterated-by-zach0028-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/qwen2.5-7b-abliterated-by-zach0028-GGUF
    硬件账：Q4_K_M 4.361GiB · 16K 上下文 · 常驻余量 1.9G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/KCOMP-MASH-QA-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/KCOMP-MASH-QA-GGUF
    硬件账：Q4_K_M 1.518GiB · 64K 上下文 · 常驻余量 5.04G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/PII_DETECTION_MODEL-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/PII_DETECTION_MODEL-GGUF
    硬件账：Q4_K_M 0.37GiB · 64K 上下文 · 常驻余量 6.24G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/sft_3b_policy_reasoning-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/sft_3b_policy_reasoning-GGUF
    硬件账：Q4_K_M 1.797GiB · 64K 上下文 · 常驻余量 4.62G · E2_config_file（claim_check=pending）｜贴边，待真机

## 其他AI工具（5 条）
- [GitHub|评分5] anomalyco/bloodshot
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/anomalyco/bloodshot
- [GitHub|评分3] Querycomm1tdeploy/weave-wandb
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Querycomm1tdeploy/weave-wandb
- [GitHub|评分3] Jtarasov78/baml-boundary
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Jtarasov78/baml-boundary
- [GitHub|评分3] jyotisidorov/haystack-ai
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/jyotisidorov/haystack-ai
- [GitHub|评分3] krishnaghosh502/refact-ai
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/krishnaghosh502/refact-ai

## AI语音/音频（4 条）
- [HuggingFace|评分44] ACE-Music/ACE-Music-V1-Flash（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
- [HuggingFace|评分24] KingNish/Chotu-TTS-v0.3（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/KingNish/Chotu-TTS-v0.3
- [HuggingFace|评分24] facebook/DeFormer（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/facebook/DeFormer
- [HuggingFace|评分23] neuphonic/neutts-mini-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/neuphonic/neutts-mini-1

## AI图像/生成（3 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分48] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy

## AI工具位（3 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分40] apple/FLiTo（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
- [HuggingFace|评分23] facebook/ActionMeshV2（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/ActionMeshV2

## AI Agent（3 条）
- [GitHub|评分5] masonzhou848/agno-agents
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/masonzhou848/agno-agents
- [GitHub|评分5] yetone/alma
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/yetone/alma
- [GitHub|评分3] putramartins6/opencode-ai
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/putramartins6/opencode-ai

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分34] DataifyResearch/Minimax-h3_Singularity_V3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3

## AI语音/音乐（2 条）
- [GitHub|评分5] OnlyTerp/TerpPilot
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/OnlyTerp/TerpPilot
- [GitHub|评分3] putraev6283/plugin-alliance-brainworx-bx-console-neve-vxs
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/putraev6283/plugin-alliance-brainworx-bx-console-neve-vxs

## AI视频/数字人（2 条）
- [GitHub|评分5] arezoumarita2-spec/ai-image-video-generators-no-filter
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/arezoumarita2-spec/ai-image-video-generators-no-filter
- [GitHub|评分3] jia-jeffrey-1997/relab-vsr-s24
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/jia-jeffrey-1997/relab-vsr-s24

## 无审查模型（1 条）
- [GitHub|评分5] User-fpj/-NSFW-AI-Image-Video-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/User-fpj/-NSFW-AI-Image-Video-Generator