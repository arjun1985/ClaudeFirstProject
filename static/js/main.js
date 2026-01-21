// Main JavaScript for Counting Game

// Auto-dismiss flash messages after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    const flashMessages = document.querySelectorAll('.flash');
    flashMessages.forEach(function(flash) {
        setTimeout(function() {
            flash.style.transition = 'opacity 0.5s ease';
            flash.style.opacity = '0';
            setTimeout(function() {
                flash.remove();
            }, 500);
        }, 5000);
    });
});

// Utility function for AJAX requests
async function makeRequest(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        }
    };

    if (data) {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(url, options);
        return await response.json();
    } catch (error) {
        console.error('Request failed:', error);
        return null;
    }
}

// Play audio with error handling
function playAudio(audioPath) {
    if (!audioPath) return;

    const audio = new Audio(audioPath);
    audio.play().catch(function(error) {
        console.log('Audio playback failed:', error);
    });
}

// Add smooth scroll behavior
document.documentElement.style.scrollBehavior = 'smooth';
