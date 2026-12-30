# 视频选题库（自动生成 2026-12-30 09:02，共 31 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 117 条 → 主选题（常驻）16 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：can_try 4 / unverified 19 / avoid 94）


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
- [HuggingFace|评分56|tool:image] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    判定：pipeline=text-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分50|tool:image] ideogram-ai/Ideogram-4.6-dev-Comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分42|tool:audio] TelegramMessenger/TinyASR
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/TelegramMessenger/TinyASR
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分42|tool:other] apple/FLiTo
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
    判定：pipeline=image-to-3d → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分38|tool:audio] neuphonic/neutts-mini-1
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/neuphonic/neutts-mini-1
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分25|tool:video] sand-ai/MAGI-2
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/sand-ai/MAGI-2
    判定：pipeline=text-to-video → 工具位（视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分24|tool:other] openbmb/MiniCPM-o-5_5
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/openbmb/MiniCPM-o-5_5
    判定：pipeline=any-to-any → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 16GB常驻模型（4 条）
- [HuggingFace|评分84] bartowski/OPENZEKA_OpenZeka-Bilge-9B-V1.0-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/OPENZEKA_OpenZeka-Bilge-9B-V1.0-GGUF
    硬件账：Q3_K_M 4.322GiB · 8K 上下文 · 常驻余量 1.25G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分54] mradermacher/Qwen3.5-4B-gpt4o-Uncensored-i1-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Qwen3.5-4B-gpt4o-Uncensored-i1-GGUF
    硬件账：Q2_K_S 1.786GiB · 64K 上下文 · 常驻余量 4.61G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/HyperCLOVAX-SEED-Text-Instruct-0.5B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/HyperCLOVAX-SEED-Text-Instruct-0.5B-GGUF
    硬件账：Q4_K_M 0.343GiB · 32K 上下文 · 常驻余量 5.61G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/YuisekinAI-mistral-0.7B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/YuisekinAI-mistral-0.7B-GGUF
    硬件账：Q4_K_M 0.43GiB · 64K 上下文 · 常驻余量 6.04G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI图像/生成（4 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分56] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
- [HuggingFace|评分50] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy

## AI语音/音频（3 条）
- [HuggingFace|评分60] pyannote/speaker-diarization-community-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
- [HuggingFace|评分42] TelegramMessenger/TinyASR（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/TelegramMessenger/TinyASR
- [HuggingFace|评分38] neuphonic/neutts-mini-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/neuphonic/neutts-mini-1

## AI工具位（3 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分42] apple/FLiTo（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
- [HuggingFace|评分24] openbmb/MiniCPM-o-5_5（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/openbmb/MiniCPM-o-5_5

## AI Agent（3 条）
- [GitHub|评分5] yetone/alma
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/yetone/alma
- [GitHub|评分5] AliSharjeell/BUADive
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/AliSharjeell/BUADive
- [GitHub|评分3] Motionsites-AI/cinematic-scroll
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/Motionsites-AI/cinematic-scroll

## 开源大模型（3 条）
- [GitHub|评分5] alesha-pro/Tundra
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/alesha-pro/Tundra
- [GitHub|评分3] SenmuuuuW/dsh-Grind
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/SenmuuuuW/dsh-Grind
- [GitHub|评分3] wellmade-play/deepseek-jailbreak-proxy
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/wellmade-play/deepseek-jailbreak-proxy

## AI视频/数字人（3 条）
- [GitHub|评分5] skydivelight/SkydiveLight
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/skydivelight/SkydiveLight
- [GitHub|评分5] andrew-babo/gflow4ai
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/andrew-babo/gflow4ai
- [GitHub|评分4] SandAI-org/MAGI-2
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/SandAI-org/MAGI-2

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分25] sand-ai/MAGI-2（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/sand-ai/MAGI-2

## 其他AI工具（2 条）
- [GitHub|评分5] anomalyco/bloodshot
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/anomalyco/bloodshot
- [GitHub|评分3] Enderfga/PixRenderer
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Enderfga/PixRenderer

## AI语音/音乐（2 条）
- [GitHub|评分5] SSS-Sunshine/QwenDive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/SSS-Sunshine/QwenDive
- [GitHub|评分4] kevinzhow/mili-tts
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/kevinzhow/mili-tts

## AI图像/老照片修复（2 条）
- [GitHub|评分5] EddizEge/nobody
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/EddizEge/nobody
- [GitHub|评分4] lukaizj/prompt-gallery
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/lukaizj/prompt-gallery