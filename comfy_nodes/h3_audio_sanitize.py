"""H3 音频净化节点：把波形里的 NaN/Inf 清零并限幅到 [-1, 1]。

背景：20 步原生（无 LoRA）时音频潜变量偶尔飘出正常范围，解码出的
波形带 NaN/Inf，SaveVideo 的 AAC 编码会整条失败（avcodec_send_frame
returned 22）。在 VAEDecodeAudio 和 CreateVideo 之间过一遍本节点，
无效数值清零、超幅削平，保存就不会再因音频数值报废。
由海影工作台在启动时拷进 ComfyUI/custom_nodes，ComfyUI 重启后生效。
"""
import torch


class H3AudioSanitize:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"audio": ("AUDIO",)}}

    RETURN_TYPES = ("AUDIO",)
    FUNCTION = "sanitize"
    CATEGORY = "H3/音频"

    def sanitize(self, audio):
        waveform = audio["waveform"]
        waveform = torch.nan_to_num(waveform, nan=0.0, posinf=0.0, neginf=0.0)
        waveform = torch.clamp(waveform, -1.0, 1.0)
        return ({"waveform": waveform, "sample_rate": audio["sample_rate"]},)


NODE_CLASS_MAPPINGS = {"H3AudioSanitize": H3AudioSanitize}
NODE_DISPLAY_NAME_MAPPINGS = {"H3AudioSanitize": "H3 音频净化 (NaN 清零)"}
