# 视频选题库（自动生成 2027-01-02 09:01，共 36 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 118 条 → 主选题（常驻）17 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：can_try 5 / unverified 20 / avoid 93）


## 次级选题：工具位模型（视频/图像/语音，12 条）
> 不进 16GB 常驻主选题（它们不产对话），但作为创作素材保留：显存账要按扩散/语音管线单独算。
- [HuggingFace|评分60|tool:video] Lightricks/LTX-2.5
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
    判定：pipeline=image-to-video → 工具位（视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:image] facebook/sam3
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
    判定：pipeline=mask-generation → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:video] MiniMaxAI/MiniMax-H3
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/MiniMaxAI/MiniMax-H3
    判定：pipeline=image-text-to-video → 工具位（视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:image] black-forest-labs/flux-3-image-klein-comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:other] facebook/dinov3-vitl16-pretrain-lvd1689m
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
    判定：pipeline=image-feature-extraction → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:audio] TelegramMessenger/TinyASR
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/TelegramMessenger/TinyASR
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分57|tool:image] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    判定：pipeline=text-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分52|tool:image] ideogram-ai/Ideogram-4.6-dev-Comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分43|tool:other] apple/FLiTo
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
    判定：pipeline=image-to-3d → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分41|tool:audio] neuphonic/neutts-mini-1
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/neuphonic/neutts-mini-1
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分38|tool:audio] CohereLabs/cohere-transcribe-2.0-nano
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分31|tool:other] openbmb/MiniCPM-o-5_5
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/openbmb/MiniCPM-o-5_5
    判定：pipeline=any-to-any → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## AI语音/音乐（6 条）
- [GitHub|评分5] kantiai/kanti-tts
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/kantiai/kanti-tts
- [GitHub|评分5] kevinzhow/mili-tts
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/kevinzhow/mili-tts
- [GitHub|评分4] mahimairaja/tinyasr.blood
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/mahimairaja/tinyasr.blood
- [GitHub|评分4] di404/lvdou-tts
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/di404/lvdou-tts
- [GitHub|评分3] ecooxai/nixbox
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/ecooxai/nixbox
- [GitHub|评分3] KinGao294/voicedive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/KinGao294/voicedive

## 16GB常驻模型（5 条）
- [HuggingFace|评分62] mradermacher/MFANN-phigments-slerp-1a-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/MFANN-phigments-slerp-1a-GGUF
    硬件账：Q4_K_M 1.618GiB · 8K 上下文 · 常驻余量 2.58G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分57] mradermacher/hofdichter-i1-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/hofdichter-i1-GGUF
    硬件账：Q2_K_S 5.02GiB · 4K 上下文 · 常驻余量 0.43G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/ThoxEdge-0.5B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/ThoxEdge-0.5B-GGUF
    硬件账：Q4_K_M 0.37GiB · 64K 上下文 · 常驻余量 6.24G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/valkyria_assistent_model_v3-Falcon3-Based-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/valkyria_assistent_model_v3-Falcon3-Based-GGUF
    硬件账：Q4_K_M 0.984GiB · 64K 上下文 · 常驻余量 5.15G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/ViViDLayout3b_v1-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/ViViDLayout3b_v1-GGUF
    硬件账：Q4_K_M 1.797GiB · 64K 上下文 · 常驻余量 4.62G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI Agent（5 条）
- [GitHub|评分5] DeadInternetStudios/wet-pixels
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/DeadInternetStudios/wet-pixels
- [GitHub|评分5] Accio-org/SkyCUA
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/Accio-org/SkyCUA
- [GitHub|评分5] toyxyz/Anime-Character-AI-Guide
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/toyxyz/Anime-Character-AI-Guide
- [GitHub|评分3] matt-quant-heads-io/spool
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/matt-quant-heads-io/spool
- [GitHub|评分3] Keven-Crick/hardwire
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/Keven-Crick/hardwire

## AI图像/生成（4 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分57] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
- [HuggingFace|评分52] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy

## AI视频/数字人（4 条）
- [GitHub|评分5] andrew-babo/gflow4ai
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/andrew-babo/gflow4ai
- [GitHub|评分5] destacalestari56/wan-motion-review
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/destacalestari56/wan-motion-review
- [GitHub|评分5] indahcajames65/wan-video-cost-comparison
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/indahcajames65/wan-video-cost-comparison
- [GitHub|评分4] SandAI-org/MAGI-2
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/SandAI-org/MAGI-2

## AI工具位（3 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分43] apple/FLiTo（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
- [HuggingFace|评分31] openbmb/MiniCPM-o-5_5（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/openbmb/MiniCPM-o-5_5

## AI语音/音频（3 条）
- [HuggingFace|评分60] TelegramMessenger/TinyASR（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/TelegramMessenger/TinyASR
- [HuggingFace|评分41] neuphonic/neutts-mini-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/neuphonic/neutts-mini-1
- [HuggingFace|评分38] CohereLabs/cohere-transcribe-2.0-nano（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分60] MiniMaxAI/MiniMax-H3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/MiniMaxAI/MiniMax-H3

## AI图像/老照片修复（2 条）
- [GitHub|评分5] EddizEge/nobody
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/EddizEge/nobody
- [GitHub|评分3] sunmodza/picgrep
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/sunmodza/picgrep

## 其他AI工具（2 条）
- [GitHub|评分3] enzoreael/freeside
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/enzoreael/freeside
- [GitHub|评分3] Jackwebs77/flashloan-arbitrage-bot
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Jackwebs77/flashloan-arbitrage-bot