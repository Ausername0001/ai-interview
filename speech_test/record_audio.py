
import sounddevice as sd
import soundfile as sf

# 录音参数
sample_rate = 16000
channels = 1
duration = 20

print("准备开始录音...")
print("请在接下来的 20 秒内朗读测试文本。")

input("按 Enter 开始录音...")

audio = sd.rec(
    int(duration * sample_rate),
    samplerate=sample_rate,
    channels=channels,
    dtype="float32"
)

sd.wait()

output_path = "audio.wav"

sf.write(output_path, audio, sample_rate)

print(f"\n录音完成，文件已保存：{output_path}")
