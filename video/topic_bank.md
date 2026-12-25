# 视频选题库（自动生成 2026-12-25 09:01，共 38 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 117 条 → 主选题（常驻）18 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：can_try 6 / unverified 19 / avoid 92）


## 次级选题：工具位模型（视频/图像/语音，12 条）
> 不进 16GB 常驻主选题（它们不产对话），但作为创作素材保留：显存账要按扩散/语音管线单独算。
- [HuggingFace|评分60|tool:video] Lightricks/LTX-2.5
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
    判定：pipeline=image-to-video → 工具位（视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:image] facebook/sam3
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
    判定：pipeline=mask-generation → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:audio] pyannote/speaker-diarization-community-1
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:image] black-forest-labs/flux-3-image-klein-comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:other] facebook/dinov3-vitl16-pretrain-lvd1689m
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
    判定：pipeline=image-feature-extraction → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分47|tool:image] ideogram-ai/Ideogram-4.6-dev-Comfy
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
- [HuggingFace|评分25|tool:audio] naklecha/caramel-2
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/naklecha/caramel-2
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分24|tool:embed] google/embeddinggemma-biomed
    钩子：本地嵌入/检索模型：常驻一个召回服务值不值 ｜ https://huggingface.co/google/embeddinggemma-biomed
    判定：pipeline=feature-extraction → 工具位（嵌入/检索），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐；嵌入模型不产对话，要常驻也得单独算 id 常驻服务（claim_check=pending）
- [HuggingFace|评分24|tool:audio] KingNish/Chotu-TTS-v0.3
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/KingNish/Chotu-TTS-v0.3
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 16GB常驻模型（6 条）
- [HuggingFace|评分81] bartowski/OPENZEKA_OpenZeka-Bilge-9B-V1.0-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/OPENZEKA_OpenZeka-Bilge-9B-V1.0-GGUF
    硬件账：Q3_K_M 4.322GiB · 8K 上下文 · 常驻余量 1.25G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/Qwen3-8B-Uncensored-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Qwen3-8B-Uncensored-GGUF
    硬件账：Q4_K_M 4.682GiB · 7K 上下文 · 常驻余量 0.89G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分56] mradermacher/Qwen3-8B-Uncensored-i1-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Qwen3-8B-Uncensored-i1-GGUF
    硬件账：Q2_K_S 2.872GiB · 16K 上下文 · 常驻余量 2.7G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/WarCollarIndustries_Nanbeige4.3-3B-Chiseled-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/WarCollarIndustries_Nanbeige4.3-3B-Chiseled-GGUF
    硬件账：Q3_K_M 1.909GiB · 32K 上下文 · 常驻余量 4.1G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/qwen-1.5b-abliterated-i1-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/qwen-1.5b-abliterated-i1-GGUF
    硬件账：Q2_K_S 0.596GiB · 64K 上下文 · 常驻余量 5.88G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/qwen-1.5b-abliterated-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/qwen-1.5b-abliterated-GGUF
    硬件账：Q4_K_M 0.918GiB · 64K 上下文 · 常驻余量 5.56G · E2_config_file（claim_check=pending）｜贴边，待真机

## 其他AI工具（6 条）
- [GitHub|评分5] soci-art/3uFPSync-iOS
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/soci-art/3uFPSync-iOS
- [GitHub|评分3] nyosegawa/muse-talk
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/nyosegawa/muse-talk
- [GitHub|评分3] Gloriagroup/prometheus-prompts
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Gloriagroup/prometheus-prompts
- [GitHub|评分2] kekowalski/fireworks-ai-sdk
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/kekowalski/fireworks-ai-sdk
- [GitHub|评分2] Muratmartins56/plugin-alliance-brainworx-bx-console-ssl-4000-e
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Muratmartins56/plugin-alliance-brainworx-bx-console-ssl-4000-e
- [GitHub|评分2] eko-reddy/vectara
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/eko-reddy/vectara

## AI Agent（5 条）
- [GitHub|评分5] PycKamil/skyfall
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/PycKamil/skyfall
- [GitHub|评分5] Sudhendra/pretrain-index
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/Sudhendra/pretrain-index
- [GitHub|评分5] xingrui7878-crypto/LokoSpace-AI-Desktop
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/xingrui7878-crypto/LokoSpace-AI-Desktop
- [GitHub|评分5] yetone/alma
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/yetone/alma
- [GitHub|评分2] malhotradarya/chatdev
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/malhotradarya/chatdev

## AI语音/音频（4 条）
- [HuggingFace|评分60] pyannote/speaker-diarization-community-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
- [HuggingFace|评分44] ACE-Music/ACE-Music-V1-Flash（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
- [HuggingFace|评分25] naklecha/caramel-2（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/naklecha/caramel-2
- [HuggingFace|评分24] KingNish/Chotu-TTS-v0.3（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/KingNish/Chotu-TTS-v0.3

## 开源大模型（4 条）
- [GitHub|评分5] vunokfertoas/codex-jailbreak
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/vunokfertoas/codex-jailbreak
- [GitHub|评分5] erfanzar/inferrax
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/erfanzar/inferrax
- [GitHub|评分4] binkljinokef/dsh-purge
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/binkljinokef/dsh-purge
- [GitHub|评分3] zeeekh35k/deepseek-pojia
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/zeeekh35k/deepseek-pojia

## AI图像/生成（3 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分47] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy

## AI语音/音乐（3 条）
- [GitHub|评分5] Hajimi0721owo/HachiMic
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/Hajimi0721owo/HachiMic
- [GitHub|评分4] OnlyTerp/TerpPilot
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/OnlyTerp/TerpPilot
- [GitHub|评分2] mergedataold/synapse-audio-dune-4
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/mergedataold/synapse-audio-dune-4

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分34] DataifyResearch/Minimax-h3_Singularity_V3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3

## AI工具位（2 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分40] apple/FLiTo（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo

## 无审查模型（2 条）
- [GitHub|评分5] cvhris144/uncensored-ai-photo-video-generators
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/cvhris144/uncensored-ai-photo-video-generators
- [GitHub|评分4] Networkraclippers/AI-Image-Video-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/Networkraclippers/AI-Image-Video-Generator

## AI检索/嵌入（1 条）
- [HuggingFace|评分24] google/embeddinggemma-biomed（本地检索）
    钩子：本地嵌入/检索模型：常驻一个召回服务值不值 ｜ https://huggingface.co/google/embeddinggemma-biomed