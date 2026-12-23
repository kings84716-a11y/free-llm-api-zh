# 视频选题库（自动生成 2026-12-23 09:01，共 45 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 116 条 → 主选题（常驻）22 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：recommend 1 / can_try 9 / unverified 17 / avoid 89）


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
- [HuggingFace|评分60|tool:other] facebook/dinov3-vitl16-pretrain-lvd1689m
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
    判定：pipeline=image-feature-extraction → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分46|tool:image] ideogram-ai/Ideogram-4.6-dev-Comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分43|tool:audio] ACE-Music/ACE-Music-V1-Flash
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
    判定：pipeline=text-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分38|tool:other] apple/FLiTo
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
    判定：pipeline=image-to-3d → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分27|tool:other] SteelmanLabs/Dexter-1-0.8B
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/SteelmanLabs/Dexter-1-0.8B
    判定：pipeline=robotics → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分25|tool:other] fishaudio/realtime1-mini-thinker
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/fishaudio/realtime1-mini-thinker
    判定：pipeline=audio-text-to-text → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分24|tool:audio] naklecha/caramel-2
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/naklecha/caramel-2
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 16GB常驻模型（10 条）
- [HuggingFace|评分54] mradermacher/Notesmith-4B-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/mradermacher/Notesmith-4B-GGUF
    硬件账：Q4_K_M 2.558GiB · 64K 上下文 · 常驻余量 3.83G · E2_config_file（claim_check=pending）
- [HuggingFace|评分81] mradermacher/flammen23-mistral-7B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/flammen23-mistral-7B-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/Navaneeth123456789_NavCoder-4B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/Navaneeth123456789_NavCoder-4B-GGUF
    硬件账：Q3_K_M 1.841GiB · 16K 上下文 · 常驻余量 3.73G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/DamiaPoquet_Nanbeige4.3-3B-SecOps-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/DamiaPoquet_Nanbeige4.3-3B-SecOps-GGUF
    硬件账：Q3_K_M 1.909GiB · 32K 上下文 · 常驻余量 4.1G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/WarCollarIndustries_Nanbeige4.3-3B-Chiseled-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/WarCollarIndustries_Nanbeige4.3-3B-Chiseled-GGUF
    硬件账：Q3_K_M 1.909GiB · 32K 上下文 · 常驻余量 4.1G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/aletheia-scribe-0.5b-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/aletheia-scribe-0.5b-GGUF
    硬件账：Q4_K_M 0.37GiB · 64K 上下文 · 常驻余量 6.24G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/lexi-2.3b-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/lexi-2.3b-GGUF
    硬件账：Q4_K_M 1.31GiB · 64K 上下文 · 常驻余量 5.05G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/Themis-3B-FP32-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Themis-3B-FP32-GGUF
    硬件账：Q4_K_M 1.955GiB · 32K 上下文 · 常驻余量 4.12G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI Agent（7 条）
- [GitHub|评分5] Bndrwe/bob
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/Bndrwe/bob
- [GitHub|评分5] Sudhendra/pretrain-index
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/Sudhendra/pretrain-index
- [GitHub|评分4] ndragun92/gamedev-craft
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/ndragun92/gamedev-craft
- [GitHub|评分3] PycKamil/skyfall
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/PycKamil/skyfall
- [GitHub|评分3] yaojingang/AIChat
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/yaojingang/AIChat
- [GitHub|评分2] chen9965/skillblock
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/chen9965/skillblock
- [GitHub|评分2] nekt0/free-trading-apis
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/nekt0/free-trading-apis

## 其他AI工具（6 条）
- [GitHub|评分5] arkanapatrick/AI-Waifu-Generator
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/arkanapatrick/AI-Waifu-Generator
- [GitHub|评分5] soci-art/3uFPSync-iOS
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/soci-art/3uFPSync-iOS
- [GitHub|评分4] anbianpatrick/AI-Manga-Girl-Generator
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/anbianpatrick/AI-Manga-Girl-Generator
- [GitHub|评分4] Taichu-AI/ZDTaichu5.1-4B
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Taichu-AI/ZDTaichu5.1-4B
- [GitHub|评分2] QazSmartVision-AI/ALPR-SDK-Android-iOS
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/QazSmartVision-AI/ALPR-SDK-Android-iOS
- [GitHub|评分2] Destroyerterbarn/PClabs
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Destroyerterbarn/PClabs

## AI工具位（4 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分38] apple/FLiTo（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
- [HuggingFace|评分27] SteelmanLabs/Dexter-1-0.8B（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/SteelmanLabs/Dexter-1-0.8B
- [HuggingFace|评分25] fishaudio/realtime1-mini-thinker（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/fishaudio/realtime1-mini-thinker

## AI图像/生成（3 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分46] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy

## AI语音/音频（3 条）
- [HuggingFace|评分60] pyannote/speaker-diarization-community-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
- [HuggingFace|评分43] ACE-Music/ACE-Music-V1-Flash（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
- [HuggingFace|评分24] naklecha/caramel-2（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/naklecha/caramel-2

## AI视频/数字人（3 条）
- [GitHub|评分5] julianpatrick73/Anime-AI-Image-Video-Generator
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/julianpatrick73/Anime-AI-Image-Video-Generator
- [GitHub|评分5] AlibabaResearch/SparkDiffusion
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/AlibabaResearch/SparkDiffusion
- [GitHub|评分5] zhu-j-faceonlive/diffusers.js
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/zhu-j-faceonlive/diffusers.js

## 开源大模型（3 条）
- [GitHub|评分5] V3sr/chonk.cpp
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/V3sr/chonk.cpp
- [GitHub|评分3] yyexee/dsh-go
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/yyexee/dsh-go
- [GitHub|评分2] vharness/veriDSH
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/vharness/veriDSH

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分60] MiniMaxAI/MiniMax-H3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/MiniMaxAI/MiniMax-H3

## AI语音/音乐（2 条）
- [GitHub|评分5] web-casa/divemakeup
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/web-casa/divemakeup
- [GitHub|评分5] zhu-j-faceonlive/Chotu-TTS
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/zhu-j-faceonlive/Chotu-TTS

## 无审查模型（1 条）
- [GitHub|评分5] erlansandi76/AI-Futa-Manhwa-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/erlansandi76/AI-Futa-Manhwa-Generator

## AI 3D/动画（1 条）
- [GitHub|评分4] ubaada/kimodo-qwen-adapter
    钩子：一句话生成3D/动画，开源新玩家 ｜ https://github.com/ubaada/kimodo-qwen-adapter