import gradio as gr
import asyncio
import edge_tts
import tempfile
import os
import re
import numpy as np
import scipy.io.wavfile
from pydub import AudioSegment

# Explicitly add the FFmpeg bin directory to the system PATH inside Python
ffmpeg_path = r"C:\Users\P KRISHNA\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin"
os.environ["PATH"] += os.pathsep + ffmpeg_path

# Explicitly tell pydub where to find it
AudioSegment.converter = os.path.join(ffmpeg_path, "ffmpeg.exe")
AudioSegment.ffprobe = os.path.join(ffmpeg_path, "ffprobe.exe")

# Define our base voices and our pseudo-voices (by modifying pitch)
VOICES = {
    "Female 1": ("te-IN-ShrutiNeural", "+0Hz"),      # Standard Shruti
    "Female 2": ("te-IN-ShrutiNeural", "+15Hz"),     # Younger/Higher pitch
    "Female 3": ("te-IN-ShrutiNeural", "-15Hz"),     # Deeper/Older female voice
    
    "Male 1": ("te-IN-MohanNeural", "+0Hz"),         # Standard Mohan
    "Male 2": ("te-IN-MohanNeural", "-20Hz"),        # Very deep/gruff male voice
    "Male 3": ("te-IN-MohanNeural", "+15Hz"),        # Higher pitch male voice
}

# --- PROCEDURAL SFX GENERATORS ---
def generate_beep(filepath):
    sample_rate = 44100
    t = np.linspace(0, 0.3, int(sample_rate * 0.3), False)
    wave = 0.5 * np.sin(2 * np.pi * 1000 * t) # High pitch beep
    wave = (wave * 32767).astype(np.int16)
    scipy.io.wavfile.write(filepath, sample_rate, wave)

def generate_phone(filepath):
    sample_rate = 44100
    t_ring = np.linspace(0, 1.2, int(sample_rate * 1.2), False)
    # Classic dual-tone telephone ring: 440 Hz + 480 Hz
    wave_ring = 0.4 * (np.sin(2 * np.pi * 440 * t_ring) + np.sin(2 * np.pi * 480 * t_ring))
    t_pause = np.zeros(int(sample_rate * 0.8))
    full_wave = np.concatenate([wave_ring, t_pause, wave_ring])
    full_wave = (full_wave * 32767).astype(np.int16)
    scipy.io.wavfile.write(filepath, sample_rate, full_wave)

def generate_knock(filepath):
    sample_rate = 44100
    t_knock = np.linspace(0, 0.1, int(sample_rate * 0.1), False)
    # Knock is a short low-frequency thump mixed with a little noise, decaying fast
    knock = (np.sin(2 * np.pi * 60 * t_knock) * np.exp(-t_knock * 40)) + (0.1 * np.random.normal(size=len(t_knock)) * np.exp(-t_knock * 60))
    t_pause = np.zeros(int(sample_rate * 0.2))
    # Three knocks
    full_wave = np.concatenate([knock, t_pause, knock, t_pause, knock])
    full_wave = (full_wave * 32767).astype(np.int16)
    scipy.io.wavfile.write(filepath, sample_rate, full_wave)


# --- Single Voice Mode ---
async def generate_single(text, voice_name):
    try:
        voice_id, pitch = VOICES.get(voice_name, VOICES["Female 1"])
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        temp_audio.close()
        
        communicate = edge_tts.Communicate(text, voice_id, pitch=pitch)
        await communicate.save(temp_audio.name)
        
        return temp_audio.name, "Success!"
    except Exception as e:
        return None, f"Error generating audio: {str(e)}"

def generate_single_sync(text, voice_name):
    return asyncio.run(generate_single(text, voice_name))

# --- Conversation Mode ---
async def process_conversation(text):
    try:
        lines = text.strip().split('\n')
        audio_segments = []
        temp_files = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check for SFX Tag first!
            sfx_match = re.match(r'^\[SFX:\s*(.*?)\]', line, re.IGNORECASE)
            if sfx_match:
                sfx_type = sfx_match.group(1).lower().strip()
                temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
                temp_wav.close()
                temp_files.append(temp_wav.name)
                
                # Dynamically generate the SFX mathematically
                if sfx_type == "phone":
                    generate_phone(temp_wav.name)
                elif sfx_type == "knock":
                    generate_knock(temp_wav.name)
                else:
                    generate_beep(temp_wav.name) # Default to beep for unknown sounds
                
                segment = AudioSegment.from_wav(temp_wav.name)
                audio_segments.append(segment)
                continue
                
            # Check for Dialogue Tags
            match = re.match(r'^(Female \d|Male \d):\s*(.*)', line, re.IGNORECASE)
            if match:
                speaker_tag = match.group(1).title()
                spoken_text = match.group(2)
            else:
                speaker_tag = "Female 1"
                spoken_text = line
                
            if not spoken_text:
                continue
                
            voice_id, pitch = VOICES.get(speaker_tag, VOICES["Female 1"])
            
            temp_mp3 = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
            temp_mp3.close()
            temp_files.append(temp_mp3.name)
            
            communicate = edge_tts.Communicate(spoken_text, voice_id, pitch=pitch)
            await communicate.save(temp_mp3.name)
            
            segment = AudioSegment.from_mp3(temp_mp3.name)
            audio_segments.append(segment)
            
        if not audio_segments:
            return None, "No text was provided."
            
        final_audio = audio_segments[0]
        for segment in audio_segments[1:]:
            final_audio = final_audio + segment
            
        final_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        final_file.close()
        final_audio.export(final_file.name, format="wav")
        
        for tmp in temp_files:
            try:
                os.remove(tmp)
            except:
                pass
                
        return final_file.name, "Successfully stitched conversation with SFX!"
    except Exception as e:
        return None, f"Error generating audio: {str(e)}"

def generate_conversation_sync(text):
    return asyncio.run(process_conversation(text))

# --- Gradio UI ---
with gr.Blocks(title="Ultimate Telugu TTS Engine") as demo:
    gr.Markdown("# 🌍 Ultimate Telugu Text-to-Speech Engine")
    
    with gr.Tabs():
        # TAB 1: Single Voice
        with gr.TabItem("🎙️ Single Voice Mode"):
            gr.Markdown("Select a single voice from the dropdown and generate standard audio.")
            with gr.Row():
                with gr.Column():
                    single_voice_dropdown = gr.Dropdown(choices=list(VOICES.keys()), value="Female 1", label="Select Voice")
                    single_text_input = gr.Textbox(lines=5, placeholder="Type your text here...", label="Text to Synthesize", value="ఆల్ ఇన్ వన్ స్టోరీస్ తెలుగు")
                    single_generate_btn = gr.Button("Generate Single Voice", variant="primary")
                    single_status = gr.Textbox(label="Status", interactive=False)
                with gr.Column():
                    single_audio_output = gr.Audio(label="Generated Audio", type="filepath")
            
            single_generate_btn.click(
                fn=generate_single_sync,
                inputs=[single_text_input, single_voice_dropdown],
                outputs=[single_audio_output, single_status]
            )
            
        # TAB 2: Conversation Mode
        with gr.TabItem("🎭 Conversation Mode"):
            gr.Markdown("Write a script with character tags! You can also trigger mathematically generated sound effects using `[SFX: phone]` or `[SFX: knock]` or `[SFX: beep]`!")
            default_script = "[SFX: phone]\nMale 1: హలో, ఎవరూ మాట్లాడుతున్నారు?\n[SFX: knock]\nFemale 1: నేను వచ్చేశాను, తలుపు తియ్యి!\nMale 1: వస్తున్నా!"
            with gr.Row():
                with gr.Column():
                    conv_text_input = gr.Textbox(lines=8, label="Conversation Script", value=default_script)
                    conv_generate_btn = gr.Button("Generate Multi-Voice Audio", variant="primary")
                    conv_status = gr.Textbox(label="Status", interactive=False)
                with gr.Column():
                    conv_audio_output = gr.Audio(label="Final Glued Audio", type="filepath")
            
            conv_generate_btn.click(
                fn=generate_conversation_sync,
                inputs=[conv_text_input],
                outputs=[conv_audio_output, conv_status]
            )

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)
