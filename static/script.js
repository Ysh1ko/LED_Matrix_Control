function hexToRgb(hex) {
    hex = hex.replace('#', '');
    return {
        r: parseInt(hex.substr(0, 2), 16),
        g: parseInt(hex.substr(2, 2), 16),
        b: parseInt(hex.substr(4, 2), 16)
    };
}

function showStatus(message, type = 'info') {
    const status = document.getElementById('status');
    status.textContent = message;
    status.className = `status ${type}`;
    if (type === 'success' || type === 'error') {
        setTimeout(() => {
            status.textContent = 'Ready to control your LED matrix ✨';
            status.className = 'status';
        }, 2000);
    }
}

async function sendColor(x, y, hex) {
    try {
        const rgb = hexToRgb(hex);
        const response = await fetch(`/set?x=${x}&y=${y}&r=${rgb.r}&g=${rgb.g}&b=${rgb.b}`);
        if (response.ok) {
            showStatus(`LED (${x}, ${y}) updated to ${hex}`, 'success');
        } else {
            throw new Error('Failed to update LED');
        }
    } catch (error) {
        showStatus(`Error updating LED (${x}, ${y})`, 'error');
    }
}

function fillMatrix() {
    const color = document.getElementById('colorPicker').value;
    document.querySelectorAll('.led').forEach((led, i) => {
        setTimeout(() => {
            led.value = color;
            sendColor(parseInt(led.dataset.x), parseInt(led.dataset.y), color);
        }, i * 30);
    });
    showStatus(`Filling matrix with ${color}`, 'success');
}

function clearMatrix() {
    document.querySelectorAll('.led').forEach((led, i) => {
        setTimeout(() => {
            led.value = '#000000';
            sendColor(parseInt(led.dataset.x), parseInt(led.dataset.y), '#000000');
        }, i * 20);
    });
    showStatus('Clearing matrix...', 'success');
}

function randomMatrix() {
    document.querySelectorAll('.led').forEach((led, i) => {
        setTimeout(() => {
            const randomColor = '#' + Math.floor(Math.random()*16777215).toString(16).padStart(6, '0');
            led.value = randomColor;
            sendColor(parseInt(led.dataset.x), parseInt(led.dataset.y), randomColor);
        }, i * 100);
    });
    showStatus('Generating random pattern...', 'success');
}