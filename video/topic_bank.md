# 视频选题库（自动生成 2026-12-17 09:01，共 47 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 118 条 → 主选题（常驻）25 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：recommend 2 / can_try 11 / unverified 12 / avoid 93）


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
- [HuggingFace|评分48|tool:image] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    判定：pipeline=text-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分41|tool:image] ideogram-ai/Ideogram-4.6-dev-Comfy
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分41|tool:audio] CohereLabs/cohere-transcribe-2.0
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分38|tool:image] llamaindex/OCRia-nano
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/llamaindex/OCRia-nano
    判定：pipeline=image-to-text → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分33|tool:image] ideogram-ai/Ideogram-4.6-dev
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分30|tool:audio] ACE-Music/ACE-Music-V1-Flash
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash
    判定：pipeline=text-to-audio → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 16GB常驻模型（13 条）
- [HuggingFace|评分54] bartowski/flintglass_PrismTool-Clean-4B-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/bartowski/flintglass_PrismTool-Clean-4B-GGUF
    硬件账：Q4_K_S 2.374GiB · 64K 上下文 · 常驻余量 4.02G · E2_config_file（claim_check=pending）
- [HuggingFace|评分47] Nanbeige/Nanbeige4.3-3B-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/Nanbeige/Nanbeige4.3-3B-GGUF
    硬件账：Q4_K_M 2.602GiB · 32K 上下文 · 常驻余量 3.41G · E2_config_file（claim_check=pending）
- [HuggingFace|评分81] bartowski/AlperKTS_KTS-Bilge-9B-Reasoning-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/AlperKTS_KTS-Bilge-9B-Reasoning-GGUF
    硬件账：Q3_K_M 4.322GiB · 8K 上下文 · 常驻余量 1.25G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/GEITje-7B-ultra-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/GEITje-7B-ultra-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/YamshadowInex12_Experiment28Meliodas-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/YamshadowInex12_Experiment28Meliodas-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/Experiment26Yam_Inex12Experiment28-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Experiment26Yam_Inex12Experiment28-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/Ice0.61-18.01-RP-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Ice0.61-18.01-RP-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/Swallow-MS-7b-v0.1-MathSkill-OpenMath-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/Swallow-MS-7b-v0.1-MathSkill-OpenMath-GGUF
    硬件账：Q4_K_M 4.126GiB · 8K 上下文 · 常驻余量 1.57G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI图像/生成（6 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分48] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
- [HuggingFace|评分41] ideogram-ai/Ideogram-4.6-dev-Comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy
- [HuggingFace|评分38] llamaindex/OCRia-nano（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/llamaindex/OCRia-nano
- [HuggingFace|评分33] ideogram-ai/Ideogram-4.6-dev（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev

## AI Agent（6 条）
- [GitHub|评分5] 51bodila/awesome-chatgpt-trading
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/51bodila/awesome-chatgpt-trading
- [GitHub|评分5] lymvista/DeskDive
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/lymvista/DeskDive
- [GitHub|评分4] nexu-io/opentv
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/nexu-io/opentv
- [GitHub|评分3] crispens/fanqiecli
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/crispens/fanqiecli
- [GitHub|评分3] sahenjp/RustXNG
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/sahenjp/RustXNG
- [GitHub|评分2] huizhi-ai/AI-IAM
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/huizhi-ai/AI-IAM

## 其他AI工具（6 条）
- [GitHub|评分3] priyankavergadia/fde-cookbook
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/priyankavergadia/fde-cookbook
- [GitHub|评分3] Lunarion31/Sweep
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Lunarion31/Sweep
- [GitHub|评分2] nicolekorber70-collab/xyplorer-desktop-utility
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/nicolekorber70-collab/xyplorer-desktop-utility
- [GitHub|评分2] HABIB-123300/wondershare-edrawmax
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/HABIB-123300/wondershare-edrawmax
- [GitHub|评分2] maxdeg0/awesome-astra-trading
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/maxdeg0/awesome-astra-trading
- [GitHub|评分2] Linus-Ma/CryptoPerpML
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/Linus-Ma/CryptoPerpML

## AI语音/音乐（5 条）
- [GitHub|评分5] saadkamal/opensky
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/saadkamal/opensky
- [GitHub|评分5] icodehq/icode-dive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/icodehq/icode-dive
- [GitHub|评分5] EschatiaLabs/localdive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/EschatiaLabs/localdive
- [GitHub|评分4] nyosegawa/irodori-cpu
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/nyosegawa/irodori-cpu
- [GitHub|评分3] Valen-Team/open-skydive
    钩子：语音克隆/配音新方案，不用付费API ｜ https://github.com/Valen-Team/open-skydive

## AI语音/音频（3 条）
- [HuggingFace|评分60] pyannote/speaker-diarization-community-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
- [HuggingFace|评分41] CohereLabs/cohere-transcribe-2.0（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0
- [HuggingFace|评分30] ACE-Music/ACE-Music-V1-Flash（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/ACE-Music/ACE-Music-V1-Flash

## AI视频/数字人（3 条）
- [GitHub|评分3] museaigen/awesome-muse-prompts
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/museaigen/awesome-muse-prompts
- [GitHub|评分2] BraDeep-AI/AI-HotStuff
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/BraDeep-AI/AI-HotStuff
- [GitHub|评分2] IA-pour-adultes/ai-best-video-tool
    钩子：本地跑AI视频/数字人，新出的这个项目什么水平 ｜ https://github.com/IA-pour-adultes/ai-best-video-tool

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分60] MiniMaxAI/MiniMax-H3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/MiniMaxAI/MiniMax-H3

## 开源大模型（2 条）
- [GitHub|评分4] MANMAY01-bug/local-llm-chat-ui
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/MANMAY01-bug/local-llm-chat-ui
- [GitHub|评分4] RitOnchain/awesome-free-fable
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/RitOnchain/awesome-free-fable

## AI工具位（1 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m