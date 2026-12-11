# 视频选题库（自动生成 2026-12-11 09:01，共 33 条）

> 16GB 常驻口径：16 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = 6.70 GiB（权重+KV+状态上限）

> HF 扫描 119 条 → 主选题（常驻）21 条 + 次级选题（工具位）0 条（工位候选 0；全量分桶：recommend 3 / can_try 6 / unverified 16 / avoid 94）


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
- [HuggingFace|评分45|tool:image] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
    判定：pipeline=text-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分44|tool:image] kandinskylab/Kandinsky-ImageSR-2.0
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分37|tool:audio] CohereLabs/cohere-transcribe-2.0
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0
    判定：pipeline=automatic-speech-recognition → 工具位（语音），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分36|tool:other] facebook/dinov3-vith16plus-pretrain-lvd1689m
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vith16plus-pretrain-lvd1689m
    判定：pipeline=image-feature-extraction → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分27|tool:other] google/medgemma-2-E4B-it
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/google/medgemma-2-E4B-it
    判定：pipeline=any-to-any → 工具位（其它工具），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）
- [HuggingFace|评分27|tool:image] ideogram-ai/Ideogram-4.6-dev
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev
    判定：pipeline=image-to-image → 工具位（图像/视频），不是文本助手；它的显存账只算权重，不能当常驻 chat 推荐（claim_check=pending）

## 16GB常驻模型（9 条）
- [HuggingFace|评分48] mradermacher/toolguard-4b-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/mradermacher/toolguard-4b-GGUF
    硬件账：Q4_K_M 2.326GiB · 16K 上下文 · 常驻余量 3.25G · E2_config_file（claim_check=pending）
- [HuggingFace|评分48] mradermacher/zet-1-granite-v4-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/mradermacher/zet-1-granite-v4-GGUF
    硬件账：Q4_K_M 2.09GiB · 32K 上下文 · 常驻余量 3.99G · E2_config_file（claim_check=pending）
- [HuggingFace|评分47] Nanbeige/Nanbeige4.3-3B-GGUF（实测选手）
    钩子：16GB Mac 到底能挂哪个大模型？这个 24 小时常驻不换页 ｜ https://huggingface.co/Nanbeige/Nanbeige4.3-3B-GGUF
    硬件账：Q4_K_M 2.602GiB · 32K 上下文 · 常驻余量 3.41G · E2_config_file（claim_check=pending）
- [HuggingFace|评分87] bartowski/abhisheke203_cadence-9b-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/abhisheke203_cadence-9b-GGUF
    硬件账：Q3_K_M 4.153GiB · 32K 上下文 · 常驻余量 2.24G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] bartowski/MubitLabs_Mubit-Llama-3.1-8B-SecOps-CTI-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/MubitLabs_Mubit-Llama-3.1-8B-SecOps-CTI-GGUF
    硬件账：Q3_K_M 3.665GiB · 16K 上下文 · 常驻余量 2.04G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分81] mradermacher/MoEv4Config-TestWeightedTIES-7b-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/mradermacher/MoEv4Config-TestWeightedTIES-7b-GGUF
    硬件账：Q4_K_M 4.068GiB · 8K 上下文 · 常驻余量 1.63G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分51] bartowski/specter3-large-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/specter3-large-GGUF
    硬件账：Q3_K_M 1.84GiB · 16K 上下文 · 常驻余量 3.74G · E2_config_file（claim_check=pending）｜贴边，待真机
- [HuggingFace|评分48] bartowski/Sentovara_Sentinel-3B-GGUF（翻车候选）
    钩子：看着能跑其实挂不住：16GB 上这个模型的真实内存账 ｜ https://huggingface.co/bartowski/Sentovara_Sentinel-3B-GGUF
    硬件账：Q3_K_M 1.408GiB · 32K 上下文 · 常驻余量 4.73G · E2_config_file（claim_check=pending）｜贴边，待真机

## AI图像/生成（5 条）
- [HuggingFace|评分60] facebook/sam3（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/facebook/sam3
- [HuggingFace|评分60] black-forest-labs/flux-3-image-klein-comfy（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy
- [HuggingFace|评分45] chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized
- [HuggingFace|评分44] kandinskylab/Kandinsky-ImageSR-2.0（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0
- [HuggingFace|评分27] ideogram-ai/Ideogram-4.6-dev（本地出图）
    钩子：本地出图新模型：显存账 + 出图质量一次看清 ｜ https://huggingface.co/ideogram-ai/Ideogram-4.6-dev

## 其他AI工具（4 条）
- [GitHub|评分3] AlchemistModify/Sparrow-Wallet-Enhanced
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/AlchemistModify/Sparrow-Wallet-Enhanced
- [GitHub|评分2] chengqing198-lang/paper-ai-detector
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/chengqing198-lang/paper-ai-detector
- [GitHub|评分2] preswithddragom1987/league-of-legends-queuehawk-tracker
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/preswithddragom1987/league-of-legends-queuehawk-tracker
- [GitHub|评分2] FaceOnLive/Face-Recognition-SDK-ReactNative
    钩子：新出的AI开源项目，值不值得跟 ｜ https://github.com/FaceOnLive/Face-Recognition-SDK-ReactNative

## AI工具位（3 条）
- [HuggingFace|评分60] facebook/dinov3-vitl16-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
- [HuggingFace|评分36] facebook/dinov3-vith16plus-pretrain-lvd1689m（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/facebook/dinov3-vith16plus-pretrain-lvd1689m
- [HuggingFace|评分27] google/medgemma-2-E4B-it（工具位模型）
    钩子：工具位模型（不是对话助手）：它的真实用途和部署账 ｜ https://huggingface.co/google/medgemma-2-E4B-it

## 开源大模型（3 条）
- [GitHub|评分5] Covex-Code/covex-neuron
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/Covex-Code/covex-neuron
- [GitHub|评分5] wiseaser/qwen4-35b-on-8gb-vram-80toks
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/wiseaser/qwen4-35b-on-8gb-vram-80toks
- [GitHub|评分5] QwenLM/Qwen-SVG
    钩子：又一个能白嫖的开源大模型，本地部署实测 ｜ https://github.com/QwenLM/Qwen-SVG

## AI视频/生成（2 条）
- [HuggingFace|评分60] Lightricks/LTX-2.5（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/Lightricks/LTX-2.5
- [HuggingFace|评分60] MiniMaxAI/MiniMax-H3（本地生成视频）
    钩子：本地跑 AI 视频（含音画同步）：这个新模型的真实门槛在哪 ｜ https://huggingface.co/MiniMaxAI/MiniMax-H3

## AI语音/音频（2 条）
- [HuggingFace|评分60] pyannote/speaker-diarization-community-1（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/pyannote/speaker-diarization-community-1
- [HuggingFace|评分37] CohereLabs/cohere-transcribe-2.0（本地语音）
    钩子：本地语音/音频新模型：不用付费 API 能做到什么程度 ｜ https://huggingface.co/CohereLabs/cohere-transcribe-2.0

## AI图像/老照片修复（2 条）
- [GitHub|评分5] skuza-oss/vodka
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/skuza-oss/vodka
- [GitHub|评分4] maobao-ai/banana3-25d-parallax
    钩子：老照片修复/AI出图新神器，开源免费本地跑 ｜ https://github.com/maobao-ai/banana3-25d-parallax

## AI Agent（2 条）
- [GitHub|评分5] QwinkleTee/fastsh
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/QwinkleTee/fastsh
- [GitHub|评分5] sai2fast/zword
    钩子：Agent又出新玩法，这个开源项目值得抄 ｜ https://github.com/sai2fast/zword

## 无审查模型（1 条）
- [GitHub|评分5] 51bodila/all-uncensored-ai
    钩子：这个模型什么都敢答？实测去审查模型的真实边界 ｜ https://github.com/51bodila/all-uncensored-ai