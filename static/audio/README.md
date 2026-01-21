# Audio Assets Guide

This directory contains all audio files for the counting game application.

## Directory Structure

```
audio/
├── narration/
│   ├── numbers/          # Number pronunciations (1-100)
│   ├── instructions/     # Game instructions
│   └── encouragement/    # Positive feedback
├── effects/              # Sound effects
└── music/                # Background music (optional)
```

## Required Audio Files

### Numbers (narration/numbers/)
- `001.mp3` through `100.mp3` - Female voice saying each number
- Format: MP3, 128kbps
- Duration: 1-2 seconds each

### Instructions (narration/instructions/)
- `count_objects.mp3` - "How many objects do you see?"
- `find_number.mp3` - "What number is missing?"
- `count_together.mp3` - "Let's count together!"
- `great_job.mp3` - "Great job!"
- `try_again.mp3` - "Try again!"

### Encouragement (narration/encouragement/)
- `excellent.mp3` - "Excellent!"
- `great_job.mp3` - "Great job!"
- `good_try.mp3` - "Good try!"
- `you_did_it.mp3` - "You did it!"

### Effects (effects/)
- `click.mp3` - Button click sound
- `success.mp3` - Success chime
- `error.mp3` - Gentle error sound
- `celebration.mp3` - Celebration fanfare

## Audio Generation Options

### Option 1: Professional Recording (Recommended)
- Hire a voice actress on Fiverr/Upwork ($50-200)
- Natural, warm, soothing female voice
- Best quality for children

### Option 2: Text-to-Speech Services
**Google Cloud Text-to-Speech:**
```python
from google.cloud import texttospeech

client = texttospeech.TextToSpeechClient()
voice = texttospeech.VoiceSelectionParams(
    language_code="en-US",
    name="en-US-Wavenet-C",  # Female voice
    ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
)
audio_config = texttospeech.AudioConfig(
    audio_encoding=texttospeech.AudioEncoding.MP3
)
```

**Amazon Polly:**
```python
import boto3

polly = boto3.client('polly')
response = polly.synthesize_speech(
    Text='One',
    OutputFormat='mp3',
    VoiceId='Joanna'  # Female voice
)
```

### Option 3: Free TTS (Development Only)
**gTTS (Google Text-to-Speech):**
```python
from gtts import gTTS

for i in range(1, 101):
    tts = gTTS(text=str(i), lang='en', slow=False)
    tts.save(f'static/audio/narration/numbers/{i:03d}.mp3')
```

**Note**: Free TTS has robotic quality - not ideal for production.

## Audio Specifications

- **Format**: MP3
- **Bitrate**: 128kbps
- **Sample Rate**: 44.1kHz
- **Channels**: Mono (narration) or Stereo (effects)
- **Normalization**: -3dB peak level

## File Naming Convention

- Use lowercase letters
- Use underscores for spaces
- Use leading zeros for numbers (001.mp3, not 1.mp3)
- Keep filenames short and descriptive

## Copyright & Licensing

Ensure all audio files are:
- Originally created for this project, OR
- Licensed for commercial use, OR
- Royalty-free

Popular sources for sound effects:
- Freesound.org
- Zapsplat.com
- Mixkit.co

## Testing Audio

Test all audio files for:
- Consistent volume levels
- Clear pronunciation
- No background noise
- Appropriate pacing for children

## Placeholder Setup

Until you create/obtain professional audio:
1. Use the gTTS script above to generate placeholder files
2. Test the application functionality
3. Replace with professional audio before production deployment
