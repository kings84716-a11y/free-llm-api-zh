# 视频选题库（自动生成 2026-12-20 09:01，共 45 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 116 条 → 主选题（常驻）21 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：recommend 1 / can_try 8 / unverified 25 / avoid 82）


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
- [HuggingFace|评分44|tool:image] ideogram-ai/Ideogram-4.6-dev
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分43|tool:image] ideogram-ai/Ideogram-4.6-dev-Comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分42|tool:audio] ACE-Music/ACE-Music-V1-Flash
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
    判定：pipeline=text-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分42|tool:audio] CohereLabs/cohere-transcribe-2.0
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分26|tool:other] SteelmanLabs/Dexter-1-0.8B
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/SteelmanLabs/Dexter-1-0.8B
    判定：pipeline=robotics → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分25|tool:other] apple/FLiTo
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
    判定：pipeline=image-to-3d → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分24|tool:other] fishaudio/realtime1-mini-thinker
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/fishaudio/realtime1-mini-thinker
    判定：pipeline=audio-text-to-text → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 16GB常驻模型（9 条）
- [HuggingFace|评分57] bartowski/flintglass_PrismTool-Clean-4B-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/bartowski/flintglass_PrismTool-Clean-4B-GGUF
    硬件账：Q4_K_S 2.374GiB · 64K 上下文 · 常驻余量 4.02G · E2_config_file（claim_check=pending）
- [HuggingFace|评分81] bartowski/AlperKTS_KTS-Bilge-9B-Reasoning-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/AlperKTS_KTS-Bilge-9B-Reasoning-GGUF
    硬件账：Q3_K_M 4.322GiB · 8K 上下文 · 常驻余量 1.25G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/MeliodasPercival_01_ShadowCalme-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/MeliodasPercival_01_ShadowCalme-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/gemma2-9b-cpt-sea-lionv3-base-i1-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/gemma2-9b-cpt-sea-lionv3-base-i1-GGUF
    硬件账：Q2_K_S 3.309GiB · 7K 上下文 · 常驻余量 0.77G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/Akahsizrr_voltron-1.3-mini-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/Akahsizrr_voltron-1.3-mini-GGUF
    硬件账：Q3_K_M 0.926GiB · 64K 上下文 · 常驻余量 5.6G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/Navaneeth123456789_NavCoder-4B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/Navaneeth123456789_NavCoder-4B-GGUF
    硬件账：Q3_K_M 1.841GiB · 16K 上下文 · 常驻余量 3.73G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/DamiaPoquet_Nanbeige4.3-3B-SecOps-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/DamiaPoquet_Nanbeige4.3-3B-SecOps-GGUF
    硬件账：Q3_K_M 1.909GiB · 32K 上下文 · 常驻余量 4.1G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/WarCollarIndustries_Nanbeige4.3-3B-Chiseled-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/WarCollarIndustries_Nanbeige4.3-3B-Chiseled-GGUF
    硬件账：Q3_K_M 1.909GiB · 32K 上下文 · 常驻余量 4.1G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI Agent（6 条）
- [GitHub|评分5] nexu-io/opentv
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/nexu-io/opentv
- [GitHub|评分5] rustyardorg/rustyard
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/rustyardorg/rustyard
- [GitHub|评分5] lymvista/DeskDive
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/lymvista/DeskDive
- [GitHub|评分5] Bndrwe/bob
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/Bndrwe/bob
- [GitHub|评分4] huizhi-ai/AI-IAM
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/huizhi-ai/AI-IAM
- [GitHub|评分4] xuliang2024/lowb
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/xuliang2024/lowb

## AI图像/生成（4 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分44] ideogram-ai/Ideogram-4.6-dev（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev
- [HuggingFace|评分43] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy

## AI工具位（4 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分26] SteelmanLabs/Dexter-1-0.8B（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/SteelmanLabs/Dexter-1-0.8B
- [HuggingFace|评分25] apple/FLiTo（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
- [HuggingFace|评分24] fishaudio/realtime1-mini-thinker（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/fishaudio/realtime1-mini-thinker

## AI语音/音乐（4 条）
- [GitHub|评分5] saadkamal/opensky
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/saadkamal/opensky
- [GitHub|评分5] icodehq/icode-dive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/icodehq/icode-dive
- [GitHub|评分5] web-casa/divemakeup
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/web-casa/divemakeup
- [GitHub|评分4] Valen-Team/open-skydive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/Valen-Team/open-skydive

## 其他AI工具（4 条）
- [GitHub|评分5] EschatiaLabs/localdive
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/EschatiaLabs/localdive
- [GitHub|评分4] arkanapatrick/AI-Waifu-Generator
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/arkanapatrick/AI-Waifu-Generator
- [GitHub|评分4] anbianpatrick/AI-Manga-Girl-Generator
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/anbianpatrick/AI-Manga-Girl-Generator
- [GitHub|评分3] Limaramon/reason-studios-reason
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Limaramon/reason-studios-reason

## 无审查模型（4 条）
- [GitHub|评分5] stefaniaeth2/uncensored-ai-photo-video-generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/stefaniaeth2/uncensored-ai-photo-video-generator
- [GitHub|评分4] kesnsandi/Uncensored-AI-Image-Video-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/kesnsandi/Uncensored-AI-Image-Video-Generator
- [GitHub|评分4] jasersandi/AI-Girlfriend-Photo-Video-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/jasersandi/AI-Girlfriend-Photo-Video-Generator
- [GitHub|评分4] erlansandi76/AI-Futa-Manhwa-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/erlansandi76/AI-Futa-Manhwa-Generator

## AI语音/音频（3 条）
- [HuggingFace|评分60] pyannote/speaker-diarization-community-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
- [HuggingFace|评分42] ACE-Music/ACE-Music-V1-Flash（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
- [HuggingFace|评分42] CohereLabs/cohere-transcribe-2.0（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0

## AI视频/数字人（3 条）
- [GitHub|评分5] IA-pour-adultes/ai-best-video-tool
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/IA-pour-adultes/ai-best-video-tool
- [GitHub|评分4] julianpatrick73/Anime-AI-Image-Video-Generator
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/julianpatrick73/Anime-AI-Image-Video-Generator
- [GitHub|评分3] alesha-pro/weird-silicon
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/alesha-pro/weird-silicon

## AI视频/生成（1 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5

## AI 3D/动画（1 条）
- [GitHub|评分5] zhbozkurt/toon-boom-harmony-24-advanced
    钩子：一句话生成3D/动画，开源新玩家 ｜ https://github.com/zhbozkurt/toon-boom-harmony-24-advanced

## 开源大模型（1 条）
- [GitHub|评分4] RitOnchain/awesome-free-fable
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/RitOnchain/awesome-free-fable

## AI图像/老照片修复（1 条）
- [GitHub|评分3] best-deep-sand-402/topaz-gigapixel-ai-7
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/best-deep-sand-402/topaz-gigapixel-ai-7