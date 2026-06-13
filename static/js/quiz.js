document.addEventListener('DOMContentLoaded', () => {
    // 10 minutes = 600 seconds
    let timeLeft = 600;
    const timerDisplay = document.getElementById('timerDisplay');
    const form = document.getElementById('quizForm');

    if (timerDisplay) {
        // Update timer every second
        const timerInterval = setInterval(() => {
            timeLeft--;
            
            const minutes = Math.floor(timeLeft / 60);
            const seconds = timeLeft % 60;
            
            // Format to MM:SS
            timerDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            
            if (timeLeft <= 60) {
                timerDisplay.style.animation = "pulse 1s infinite alternate";
            }

            if (timeLeft <= 0) {
                clearInterval(timerInterval);
                timerDisplay.textContent = "00:00";
                alert("Time's up! Submitting your quiz automatically.");
                form.submit();
            }
        }, 1000);
    }

    // Styling logic for radio buttons
    const labels = document.querySelectorAll('.option-label');
    labels.forEach(label => {
        const input = label.querySelector('input[type="radio"]');
        input.addEventListener('change', (e) => {
            // Find all labels in the same question group and remove selected class
            const groupName = input.name;
            const groupLabels = document.querySelectorAll(`input[name="${groupName}"]`);
            groupLabels.forEach(radio => {
                radio.closest('.option-label').classList.remove('selected');
            });
            // Add selected class to the clicked one
            label.classList.add('selected');
        });
    });
});

// Add pulse animation for low time
const style = document.createElement('style');
style.textContent = `
    @keyframes pulse {
        0% { transform: scale(1); background: #fee2e2; }
        100% { transform: scale(1.05); background: #fca5a5; }
    }
`;
document.head.appendChild(style);
