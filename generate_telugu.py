from transformers import VitsModel, AutoTokenizer
import torch
import scipy.io.wavfile
import sys

def main():
    print("Loading Native Telugu MMS Model...")
    model = VitsModel.from_pretrained("facebook/mms-tts-tel")
    tokenizer = AutoTokenizer.from_pretrained("facebook/mms-tts-tel")

    text = "ఆల్ ఇన్ వన్ స్టోరీస్ తెలుగు"
    print(f"Generating audio for text: {text}")
    inputs = tokenizer(text, return_tensors="pt")

    with torch.no_grad():
        output = model(**inputs).waveform

    # Save as WAV file
    out_file = "telugu_output.wav"
    scipy.io.wavfile.write(out_file, rate=model.config.sampling_rate, data=output[0].cpu().numpy())
    print(f"Successfully saved native Telugu audio to {out_file}")

if __name__ == "__main__":
    main()
