# 视频选题库（自动生成 2026-12-18 09:01，共 51 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 118 条 → 主选题（常驻）27 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：recommend 1 / can_try 14 / unverified 13 / avoid 90）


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
- [HuggingFace|评分42|tool:image] ideogram-ai/Ideogram-4.6-dev-Comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分42|tool:audio] CohereLabs/cohere-transcribe-2.0
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分36|tool:audio] google/magenta-realtime-3
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/google/magenta-realtime-3
    判定：pipeline=audio-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分33|tool:image] ideogram-ai/Ideogram-4.6-dev
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分31|tool:audio] ACE-Music/ACE-Music-V1-Flash
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
    判定：pipeline=text-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分26|tool:other] SteelmanLabs/Dexter-1-0.8B
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/SteelmanLabs/Dexter-1-0.8B
    判定：pipeline=robotics → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 16GB常驻模型（15 条）
- [HuggingFace|评分57] bartowski/flintglass_PrismTool-Clean-4B-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/bartowski/flintglass_PrismTool-Clean-4B-GGUF
    硬件账：Q4_K_S 2.374GiB · 64K 上下文 · 常驻余量 4.02G · E2_config_file（claim_check=pending）
- [HuggingFace|评分81] bartowski/AlperKTS_KTS-Bilge-9B-Reasoning-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/AlperKTS_KTS-Bilge-9B-Reasoning-GGUF
    硬件账：Q3_K_M 4.322GiB · 8K 上下文 · 常驻余量 1.25G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/M7-7b-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/M7-7b-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/Qwen2-7B-Instruct-Response-Exp-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Qwen2-7B-Instruct-Response-Exp-GGUF
    硬件账：Q4_K_M 4.361GiB · 16K 上下文 · 常驻余量 1.9G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/YamshadowInex12_Multi_verse_modelExperiment28-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/YamshadowInex12_Multi_verse_modelExperiment28-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/Experiment28M7_AlloyingotneoyExperiment24-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Experiment28M7_AlloyingotneoyExperiment24-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/L3.1-Suze-Vume-2-calc-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/L3.1-Suze-Vume-2-calc-GGUF
    硬件账：Q4_K_M 4.583GiB · 8K 上下文 · 常驻余量 1.12G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/MoE-Girl-1BA-7BT-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/MoE-Girl-1BA-7BT-GGUF
    硬件账：Q4_K_M 3.924GiB · 8K 上下文 · 常驻余量 1.78G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI语音/音乐（6 条）
- [GitHub|评分5] saadkamal/opensky
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/saadkamal/opensky
- [GitHub|评分5] icodehq/icode-dive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/icodehq/icode-dive
- [GitHub|评分5] EschatiaLabs/localdive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/EschatiaLabs/localdive
- [GitHub|评分5] web-casa/divemakeup
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/web-casa/divemakeup
- [GitHub|评分4] nyosegawa/irodori-cpu
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/nyosegawa/irodori-cpu
- [GitHub|评分4] Valen-Team/open-skydive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/Valen-Team/open-skydive

## AI Agent（5 条）
- [GitHub|评分5] nexu-io/opentv
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/nexu-io/opentv
- [GitHub|评分5] lymvista/DeskDive
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/lymvista/DeskDive
- [GitHub|评分3] crispens/fanqiecli
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/crispens/fanqiecli
- [GitHub|评分3] huizhi-ai/AI-IAM
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/huizhi-ai/AI-IAM
- [GitHub|评分3] xuliang2024/lowb
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/xuliang2024/lowb

## 其他AI工具（5 条）
- [GitHub|评分4] arkanapatrick/AI-Waifu-Generator
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/arkanapatrick/AI-Waifu-Generator
- [GitHub|评分4] anbianpatrick/AI-Manga-Girl-Generator
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/anbianpatrick/AI-Manga-Girl-Generator
- [GitHub|评分3] Lunarion31/Sweep
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Lunarion31/Sweep
- [GitHub|评分2] maxdeg0/awesome-astra-trading
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/maxdeg0/awesome-astra-trading
- [GitHub|评分2] Linus-Ma/CryptoPerpML
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Linus-Ma/CryptoPerpML

## AI图像/生成（4 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分42] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
- [HuggingFace|评分33] ideogram-ai/Ideogram-4.6-dev（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev

## AI语音/音频（4 条）
- [HuggingFace|评分60] pyannote/speaker-diarization-community-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
- [HuggingFace|评分42] CohereLabs/cohere-transcribe-2.0（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0
- [HuggingFace|评分36] google/magenta-realtime-3（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/google/magenta-realtime-3
- [HuggingFace|评分31] ACE-Music/ACE-Music-V1-Flash（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash

## 无审查模型（4 条）
- [GitHub|评分5] erlansandi76/AI-Futa-Manhwa-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/erlansandi76/AI-Futa-Manhwa-Generator
- [GitHub|评分3] kesnsandi/Uncensored-AI-Image-Video-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/kesnsandi/Uncensored-AI-Image-Video-Generator
- [GitHub|评分3] jasersandi/AI-Girlfriend-Photo-Video-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/jasersandi/AI-Girlfriend-Photo-Video-Generator
- [GitHub|评分2] bangkisandi4/NSFW-AI-Video-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/bangkisandi4/NSFW-AI-Video-Generator

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分60] MiniMaxAI/MiniMax-H3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/MiniMaxAI/MiniMax-H3

## AI工具位（2 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分26] SteelmanLabs/Dexter-1-0.8B（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/SteelmanLabs/Dexter-1-0.8B

## AI视频/数字人（2 条）
- [GitHub|评分3] IA-pour-adultes/ai-best-video-tool
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/IA-pour-adultes/ai-best-video-tool
- [GitHub|评分3] BraDeep-AI/AI-HotStuff
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/BraDeep-AI/AI-HotStuff

## 开源大模型（1 条）
- [GitHub|评分4] RitOnchain/awesome-free-fable
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/RitOnchain/awesome-free-fable

## AI图像/老照片修复（1 条）
- [GitHub|评分2] flux1811/universal-x86-tuning-utility
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/flux1811/universal-x86-tuning-utility