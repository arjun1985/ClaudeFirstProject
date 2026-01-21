// Game-specific JavaScript

// Game state management
class GameState {
    constructor() {
        this.currentNumber = null;
        this.currentActivity = null;
        this.attempts = 0;
        this.correctAnswers = 0;
    }

    reset() {
        this.attempts = 0;
        this.correctAnswers = 0;
    }

    recordAttempt(correct) {
        this.attempts++;
        if (correct) {
            this.correctAnswers++;
        }
    }

    getAccuracy() {
        if (this.attempts === 0) return 0;
        return Math.round((this.correctAnswers / this.attempts) * 100);
    }
}

const gameState = new GameState();

// Activity handlers
const ActivityHandlers = {
    numberRecognition: function(activity) {
        // Play the number audio
        audioPlayer.playNumber(activity.number);

        // Add continue button listener
        const continueBtn = document.querySelector('[onclick="continueToNext()"]');
        if (continueBtn) {
            continueBtn.addEventListener('click', function() {
                audioPlayer.playEffect('click');
            });
        }
    },

    countObjects: function(activity) {
        // Play instruction audio
        audioPlayer.playInstruction('count_objects');

        // Add choice button listeners
        const choiceBtns = document.querySelectorAll('.choice-btn');
        choiceBtns.forEach(btn => {
            btn.addEventListener('click', function() {
                audioPlayer.playEffect('click');
            });
        });
    },

    numberSequence: function(activity) {
        // Play instruction audio
        audioPlayer.playInstruction('find_number');

        // Add choice button listeners
        const choiceBtns = document.querySelectorAll('.choice-btn');
        choiceBtns.forEach(btn => {
            btn.addEventListener('click', function() {
                audioPlayer.playEffect('click');
            });
        });
    },

    countingPractice: function(activity) {
        // Play instruction audio
        audioPlayer.playInstruction('count_together');

        let currentCount = 1;
        const maxCount = activity.count_to;

        const countBtn = document.getElementById('countBtn');
        if (countBtn) {
            countBtn.addEventListener('click', function() {
                if (currentCount <= maxCount) {
                    audioPlayer.playNumber(currentCount);
                }
            });
        }
    }
};

// Initialize activity on page load
document.addEventListener('DOMContentLoaded', function() {
    const activityType = document.querySelector('[data-activity-type]');
    if (activityType) {
        const type = activityType.dataset.activityType;
        const handler = ActivityHandlers[type];
        if (handler) {
            handler(window.currentActivity || {});
        }
    }
});

// Animate elements
function animateElement(element, animation) {
    element.style.animation = animation;
    element.addEventListener('animationend', function() {
        element.style.animation = '';
    }, { once: true });
}

// Show feedback with animation
function showFeedbackAnimated(correct, message) {
    const feedbackArea = document.getElementById('feedbackArea');
    const feedbackMessage = document.getElementById('feedbackMessage');

    if (!feedbackArea || !feedbackMessage) return;

    feedbackMessage.textContent = message;
    feedbackMessage.className = `feedback-message ${correct ? 'success' : 'error'}`;
    feedbackArea.style.display = 'block';

    animateElement(feedbackArea, 'fadeIn 0.3s ease-out');

    // Play appropriate sound
    if (correct) {
        audioPlayer.playEffect('success');
    } else {
        audioPlayer.playEffect('error');
    }

    // Hide after 2 seconds
    setTimeout(function() {
        animateElement(feedbackArea, 'fadeOut 0.3s ease-out');
        setTimeout(function() {
            feedbackArea.style.display = 'none';
        }, 300);
    }, 2000);
}

// CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes fadeOut {
        from {
            opacity: 1;
            transform: translateY(0);
        }
        to {
            opacity: 0;
            transform: translateY(-20px);
        }
    }

    @keyframes bounce {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.1);
        }
    }

    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-10px); }
        75% { transform: translateX(10px); }
    }

    .animate-bounce {
        animation: bounce 0.5s ease;
    }

    .animate-shake {
        animation: shake 0.5s ease;
    }
`;
document.head.appendChild(style);

// Prevent accidental page navigation
window.addEventListener('beforeunload', function(e) {
    const gameContainer = document.getElementById('gameContainer');
    if (gameContainer) {
        e.preventDefault();
        e.returnValue = '';
        return '';
    }
});
