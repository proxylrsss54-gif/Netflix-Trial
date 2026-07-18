// ── Send Offer ──
const sendBtn = document.getElementById('sendBtn');
const emailInput = document.getElementById('email');
const terminal = document.getElementById('terminal');
const terminalBody = document.getElementById('terminalBody');
const resultDiv = document.getElementById('result');

const STEPS = [
    '[✔] Initializing exploit...',
    '[✔] Fetching session cookies...',
    '[✔] Bypassing reCAPTCHA...',
    '[✔] Injecting trial payload...',
    '[✔] Sending offer to email...',
];

// Blinking cursor element
let cursorEl = null;

function showCursor() {
    if (cursorEl) cursorEl.remove();
    cursorEl = document.createElement('span');
    cursorEl.className = 'terminal-cursor';
    terminalBody.appendChild(cursorEl);
}

function hideCursor() {
    if (cursorEl) { cursorEl.remove(); cursorEl = null; }
}

function addLine(text, stepIndex, delay) {
    return new Promise(resolve => {
        setTimeout(() => {
            hideCursor();
            const line = document.createElement('div');
            line.className = `terminal-line step-${stepIndex}`;
            line.style.animationDelay = '0s';
            line.textContent = text;
            terminalBody.appendChild(line);
            showCursor();
            resolve();
        }, delay);
    });
}

sendBtn.addEventListener('click', async function () {
    const email = emailInput.value.trim();
    if (!email.includes('@')) {
        emailInput.focus();
        emailInput.style.borderColor = 'rgba(255,68,102,0.6)';
        setTimeout(() => { emailInput.style.borderColor = ''; }, 1500);
        return;
    }

    sendBtn.disabled = true;
    resultDiv.style.display = 'none';
    terminalBody.innerHTML = '';
    terminal.style.display = 'block';
    showCursor();

    // Show terminal steps with stagger
    for (let i = 0; i < STEPS.length; i++) {
        await addLine(STEPS[i], i, i * 650);
    }

    // Fire the request (in parallel with the animation)
    let responseData = null;
    try {
        const response = await fetch('/send-offer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email })
        });
        responseData = await response.json();
    } catch (err) {
        responseData = { success: false, message: 'Network error: ' + err.message };
    }

    // Wait for last step to finish rendering
    await new Promise(r => setTimeout(r, STEPS.length * 650 + 400));

    hideCursor();
    terminal.style.display = 'none';

    // Remove old animation so it replays
    resultDiv.style.display = 'none';
    resultDiv.className = '';
    void resultDiv.offsetWidth; // force reflow

    if (responseData.success) {
        resultDiv.className = 'success-state';
        resultDiv.innerHTML = `
            <span class="result-icon">✅</span>
            <span class="result-label">MISSION COMPLETE</span>
            <span class="result-msg">Offer fired → ${responseData.email}</span>
            <span class="result-msg" style="font-size:11px;opacity:0.6;margin-top:4px;display:block;">Expires in ${responseData.expires} &nbsp;·&nbsp; Check spam if not found</span>`;
    } else {
        resultDiv.className = 'error-state';
        resultDiv.innerHTML = `
            <span class="result-icon">⛔</span>
            <span class="result-label">TRANSMISSION FAILED</span>
            <span class="result-msg">${responseData.message}</span>`;
    }

    resultDiv.style.display = 'block';
    sendBtn.disabled = false;
});

// Allow Enter key
emailInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') sendBtn.click();
});

// ── Help Toggle ──
document.getElementById('helpToggle').addEventListener('click', function () {
    const content = document.getElementById('helpContent');
    const open = content.style.display !== 'none';
    content.style.display = open ? 'none' : 'block';
    this.querySelector('.help-icon').textContent = open ? '?' : '×';
});

// ── Music Player ──
const audio = document.getElementById('bgMusic');
const playBtn = document.getElementById('playBtn');
const progressBar = document.getElementById('progressBar');
const volumeBar = document.getElementById('volumeBar');
const currentTimeDisplay = document.getElementById('currentTime');
const durationDisplay = document.getElementById('durationTime');

audio.volume = parseFloat(volumeBar.value) || 0.7;

const waveform = document.getElementById('waveform');

function setPlaying(playing) {
    playBtn.textContent = playing ? '⏸' : '▶';
    waveform.classList.toggle('playing', playing);
}

playBtn.addEventListener('click', function () {
    if (audio.paused) {
        audio.play().then(() => setPlaying(true)).catch(() => {});
    } else {
        audio.pause();
        setPlaying(false);
    }
});

audio.addEventListener('timeupdate', () => {
    if (audio.duration) {
        progressBar.value = (audio.currentTime / audio.duration) * 100;
        currentTimeDisplay.textContent = fmt(audio.currentTime);
        durationDisplay.textContent = fmt(audio.duration);
    }
});

progressBar.addEventListener('input', () => {
    if (audio.duration) audio.currentTime = (progressBar.value / 100) * audio.duration;
});

volumeBar.addEventListener('input', () => { audio.volume = parseFloat(volumeBar.value); });

audio.addEventListener('loadedmetadata', () => { durationDisplay.textContent = fmt(audio.duration); });
audio.addEventListener('ended', () => { playBtn.textContent = '▶'; progressBar.value = 0; currentTimeDisplay.textContent = '0:00'; });

function fmt(s) {
    if (!isFinite(s)) return '0:00';
    const m = Math.floor(s / 60);
    const sec = Math.floor(s % 60).toString().padStart(2, '0');
    return `${m}:${sec}`;
}
