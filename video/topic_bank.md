# 视频选题库（自动生成 2026-12-26 09:01，共 38 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 117 条 → 主选题（常驻）16 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：recommend 2 / can_try 2 / unverified 21 / avoid 92）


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
- [HuggingFace|评分24|tool:audio] KingNish/Chotu-TTS-v0.3
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/KingNish/Chotu-TTS-v0.3
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分23|tool:audio] facebook/DeFormer
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/facebook/DeFormer
    判定：pipeline=audio-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分22|tool:other] facebook/ActionMeshV2
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/ActionMeshV2
    判定：pipeline=image-to-3d → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分22|tool:audio] neuphonic/neutts-mini-1
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/neuphonic/neutts-mini-1
    判定：pipeline=text-to-speech → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 其他AI工具（8 条）
- [GitHub|评分5] anomalyco/bloodshot
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/anomalyco/bloodshot
- [GitHub|评分3] nyosegawa/muse-talk
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/nyosegawa/muse-talk
- [GitHub|评分3] ZackO2o/WenFeng
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/ZackO2o/WenFeng
- [GitHub|评分3] krishnaghosh502/refact-ai
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/krishnaghosh502/refact-ai
- [GitHub|评分3] redstardeploy137/turbopuffer
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/redstardeploy137/turbopuffer
- [GitHub|评分3] kekowalski/fireworks-ai-sdk
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/kekowalski/fireworks-ai-sdk
- [GitHub|评分3] Gunesmonica86/milvus
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Gunesmonica86/milvus
- [GitHub|评分3] Muratmartins56/plugin-alliance-brainworx-bx-console-ssl-4000-e
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Muratmartins56/plugin-alliance-brainworx-bx-console-ssl-4000-e

## 开源大模型（6 条）
- [GitHub|评分5] vunokfertoas/codex-jailbreak
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/vunokfertoas/codex-jailbreak
- [GitHub|评分5] erfanzar/inferrax
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/erfanzar/inferrax
- [GitHub|评分4] binkljinokef/dsh-purge
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/binkljinokef/dsh-purge
- [GitHub|评分4] zeeekh35k/deepseek-pojia
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/zeeekh35k/deepseek-pojia
- [GitHub|评分3] cscsearching/ai-api-price-calculator
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/cscsearching/ai-api-price-calculator
- [GitHub|评分3] bharinosha/deepseek-harness-pojia
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/bharinosha/deepseek-harness-pojia

## 16GB常驻模型（4 条）
- [HuggingFace|评分48] mradermacher/AgentDoG-Step-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/mradermacher/AgentDoG-Step-GGUF
    硬件账：Q4_K_M 2.326GiB · 16K 上下文 · 常驻余量 3.25G · E2_config_file（claim_check=pending）
- [HuggingFace|评分48] mradermacher/GnX-r2-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/mradermacher/GnX-r2-GGUF
    硬件账：Q4_K_M 2.587GiB · 16K 上下文 · 常驻余量 3.11G · E2_config_file（claim_check=pending）
- [HuggingFace|评分81] bartowski/OPENZEKA_OpenZeka-Bilge-9B-V1.0-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/OPENZEKA_OpenZeka-Bilge-9B-V1.0-GGUF
    硬件账：Q3_K_M 4.322GiB · 8K 上下文 · 常驻余量 1.25G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] mradermacher/luma-1.5b-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/luma-1.5b-GGUF
    硬件账：Q4_K_M 0.918GiB · 64K 上下文 · 常驻余量 5.56G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI语音/音频（4 条）
- [HuggingFace|评分44] ACE-Music/ACE-Music-V1-Flash（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
- [HuggingFace|评分24] KingNish/Chotu-TTS-v0.3（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/KingNish/Chotu-TTS-v0.3
- [HuggingFace|评分23] facebook/DeFormer（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/facebook/DeFormer
- [HuggingFace|评分22] neuphonic/neutts-mini-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/neuphonic/neutts-mini-1

## AI Agent（4 条）
- [GitHub|评分5] Cuongb79/plandex
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/Cuongb79/plandex
- [GitHub|评分5] yetone/alma
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/yetone/alma
- [GitHub|评分4] AlbertoJiang/semantic-kernel
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/AlbertoJiang/semantic-kernel
- [GitHub|评分3] malhotradarya/chatdev
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/malhotradarya/chatdev

## AI图像/生成（3 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分47] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy

## AI工具位（3 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分40] apple/FLiTo（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/apple/FLiTo
- [HuggingFace|评分22] facebook/ActionMeshV2（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/ActionMeshV2

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分34] DataifyResearch/Minimax-h3_Singularity_V3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3

## AI语音/音乐（2 条）
- [GitHub|评分5] gilangpereira07/cherry-audio-mg-1-plus
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/gilangpereira07/cherry-audio-mg-1-plus
- [GitHub|评分4] OnlyTerp/TerpPilot
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/OnlyTerp/TerpPilot

## 无审查模型（2 条）
- [GitHub|评分5] cvhris144/uncensored-ai-photo-video-generators
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/cvhris144/uncensored-ai-photo-video-generators
- [GitHub|评分4] Networkraclippers/AI-Image-Video-Generator
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/Networkraclippers/AI-Image-Video-Generator