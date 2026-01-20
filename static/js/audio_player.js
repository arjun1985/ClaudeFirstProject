// Audio Player for Counting Game

class AudioPlayer {
    constructor() {
        this.audioContext = null;
        this.currentAudio = null;
        this.volume = 0.8;
        this.audioCache = new Map();
        this.queue = [];
        this.isPlaying = false;
    }

    // Initialize Web Audio API
    init() {
        if (!this.audioContext) {
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
        }
    }

    // Preload audio files
    async preload(urls) {
        const promises = urls.map(url => this.cacheAudio(url));
        await Promise.all(promises);
    }

    // Cache a single audio file
    async cacheAudio(url) {
        if (this.audioCache.has(url)) {
            return this.audioCache.get(url);
        }

        const audio = new Audio(url);
        audio.volume = this.volume;
        this.audioCache.set(url, audio);
        return audio;
    }

    // Play audio file
    async play(url) {
        try {
            this.init();

            // Stop currently playing audio
            this.stop();

            // Get audio from cache or create new
            let audio = this.audioCache.get(url);
            if (!audio) {
                audio = await this.cacheAudio(url);
            }

            // Reset and play
            audio.currentTime = 0;
            audio.volume = this.volume;

            await audio.play();
            this.currentAudio = audio;
            this.isPlaying = true;

            // Clear playing state when finished
            audio.onended = () => {
                this.isPlaying = false;
                this.playNext();
            };

            return true;
        } catch (error) {
            console.error('Audio playback failed:', error);
            this.isPlaying = false;
            return false;
        }
    }

    // Stop currently playing audio
    stop() {
        if (this.currentAudio) {
            this.currentAudio.pause();
            this.currentAudio.currentTime = 0;
            this.isPlaying = false;
        }
    }

    // Add audio to queue
    addToQueue(url) {
        this.queue.push(url);
        if (!this.isPlaying) {
            this.playNext();
        }
    }

    // Play next audio in queue
    async playNext() {
        if (this.queue.length === 0) {
            this.isPlaying = false;
            return;
        }

        const nextUrl = this.queue.shift();
        await this.play(nextUrl);
    }

    // Clear queue
    clearQueue() {
        this.queue = [];
        this.stop();
    }

    // Set volume (0.0 to 1.0)
    setVolume(level) {
        this.volume = Math.max(0, Math.min(1, level));
        if (this.currentAudio) {
            this.currentAudio.volume = this.volume;
        }
    }

    // Play number narration
    playNumber(number) {
        const url = `/static/audio/narration/numbers/${String(number).padStart(3, '0')}.mp3`;
        return this.play(url);
    }

    // Play instruction audio
    playInstruction(instructionName) {
        const url = `/static/audio/narration/instructions/${instructionName}.mp3`;
        return this.play(url);
    }

    // Play encouragement
    playEncouragement(type) {
        const url = `/static/audio/narration/encouragement/${type}.mp3`;
        return this.play(url);
    }

    // Play sound effect
    playEffect(effectName) {
        const url = `/static/audio/effects/${effectName}.mp3`;
        return this.play(url);
    }
}

// Create global audio player instance
const audioPlayer = new AudioPlayer();

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = AudioPlayer;
}
