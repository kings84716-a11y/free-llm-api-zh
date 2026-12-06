# 视频选题库（自动生成 2026-12-06 09:01，共 35 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 118 条 → 主选题（常驻）19 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：can_try 7 / unverified 16 / avoid 95）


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
- [HuggingFace|评分60|tool:audio] pyannote/speaker-diarization-community-1
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分60|tool:image] black-forest-labs/flux-3-image-klein-comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分43|tool:audio] higurashi-ai/Haru-4B
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/higurashi-ai/Haru-4B
    判定：pipeline=audio-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分40|tool:image] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    判定：pipeline=text-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分28|tool:image] kandinskylab/Kandinsky-ImageSR-2.0
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分27|tool:embed] mistralai/Mistral-Multimodal-Embed-1B
    钩子：本地嵌入/检索模型：常驻一个召回服务值不值 ｜ https://huggingface.co/mistralai/Mistral-Multimodal-Embed-1B
    判定：pipeline=feature-extraction → 工具位（嵌入/检索），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐；嵌入模型不产对话，要常驻也得单独算 id 常驻服务（claim_check=pending）
- [HuggingFace|评分25|tool:image] nvidia/Nemotron-Labs-Image-30B-A3B
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/nvidia/Nemotron-Labs-Image-30B-A3B
    判定：pipeline=text-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分24|tool:image] inclusionAI/Ming-Image-0.2-Design
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/inclusionAI/Ming-Image-0.2-Design
    判定：pipeline=text-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分24|tool:audio] RightNowAI/duplex-v0
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/RightNowAI/duplex-v0
    判定：pipeline=audio-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 16GB常驻模型（7 条）
- [HuggingFace|评分81] bartowski/kayrab_Turkish-Llama-8b-Doktor-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/kayrab_Turkish-Llama-8b-Doktor-GGUF
    硬件账：Q3_K_M 3.665GiB · 16K 上下文 · 常驻余量 2.04G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/shorts-bad-v0.0.1-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/shorts-bad-v0.0.1-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/Llama-KoEmpathy-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Llama-KoEmpathy-GGUF
    硬件账：Q4_K_M 4.583GiB · 8K 上下文 · 常驻余量 1.12G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/MiRAI-2.5-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/MiRAI-2.5-GGUF
    硬件账：Q4_K_M 4.073GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/srinath-exe_Actuate-LFM3-1.7B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/srinath-exe_Actuate-LFM3-1.7B-GGUF
    硬件账：Q4_K_S 0.981GiB · 64K 上下文 · 常驻余量 5.55G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/srinath-exe_Actuate-Spark-X2.6-4B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/srinath-exe_Actuate-Spark-X2.6-4B-GGUF
    硬件账：Q3_K_M 1.853GiB · 16K 上下文 · 常驻余量 3.72G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/TinyJ.O.S.I.E.-3x1.1B-32k-Base-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/TinyJ.O.S.I.E.-3x1.1B-32k-Base-GGUF
    硬件账：Q4_K_M 1.476GiB · 64K 上下文 · 常驻余量 5.05G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI图像/生成（6 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分40] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
- [HuggingFace|评分28] kandinskylab/Kandinsky-ImageSR-2.0（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0
- [HuggingFace|评分25] nvidia/Nemotron-Labs-Image-30B-A3B（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/nvidia/Nemotron-Labs-Image-30B-A3B
- [HuggingFace|评分24] inclusionAI/Ming-Image-0.2-Design（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/inclusionAI/Ming-Image-0.2-Design

## 其他AI工具（5 条）
- [GitHub|评分5] seeARMS/keystone
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/seeARMS/keystone
- [GitHub|评分3] Donglai-Wang/scholar-board
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Donglai-Wang/scholar-board
- [GitHub|评分2] TeacherPinpoint/LocalSend
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/TeacherPinpoint/LocalSend
- [GitHub|评分2] brickpigeonport/LocalSend-Connect
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/brickpigeonport/LocalSend-Connect
- [GitHub|评分2] nazribenla/jastxmarket
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/nazribenla/jastxmarket

## AI Agent（4 条）
- [GitHub|评分4] sarvarbekabdupattoyev/dictator-win
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/sarvarbekabdupattoyev/dictator-win
- [GitHub|评分3] xuliang2024/wechat-notify-agent
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/xuliang2024/wechat-notify-agent
- [GitHub|评分2] suki052/unspoken-heart
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/suki052/unspoken-heart
- [GitHub|评分2] gee-fox/geefox
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/gee-fox/geefox

## AI语音/音频（3 条）
- [HuggingFace|评分60] pyannote/speaker-diarization-community-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
- [HuggingFace|评分43] higurashi-ai/Haru-4B（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/higurashi-ai/Haru-4B
- [HuggingFace|评分24] RightNowAI/duplex-v0（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/RightNowAI/duplex-v0

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分60] MiniMaxAI/MiniMax-H3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/MiniMaxAI/MiniMax-H3

## AI视频/数字人（2 条）
- [GitHub|评分5] PrivateInverter/ComfyUI
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/PrivateInverter/ComfyUI
- [GitHub|评分3] Steller-Chen/VideoRSI-code
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/Steller-Chen/VideoRSI-code

## AI语音/音乐（2 条）
- [GitHub|评分5] rinbayconra1977/mit-institute-free-ai-api
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/rinbayconra1977/mit-institute-free-ai-api
- [GitHub|评分3] Boltdiaqueduct/VoiceStudio-Local
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/Boltdiaqueduct/VoiceStudio-Local

## AI检索/嵌入（1 条）
- [HuggingFace|评分27] mistralai/Mistral-Multimodal-Embed-1B（本地检索）
    钩子：本地嵌入/检索模型：常驻一个召回服务值不值 ｜ https://huggingface.co/mistralai/Mistral-Multimodal-Embed-1B

## 无审查模型（1 条）
- [GitHub|评分5] paipiange/uncensored-nsfw-ai-zh
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/paipiange/uncensored-nsfw-ai-zh

## 开源大模型（1 条）
- [GitHub|评分5] zellige-ai/basinkv
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/zellige-ai/basinkv

## AI图像/老照片修复（1 条）
- [GitHub|评分3] BarrierPupa58/Upscayl
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/BarrierPupa58/Upscayl