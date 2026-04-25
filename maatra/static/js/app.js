/**
 * MAATRA — App JavaScript
 * Handles: TTS, Scan, AI Tutor (streaming), Offline Lessons, Language switching
 */

/* ── Translation cache ──────────────────────────────────────── */
const _tCache = {};

async function loadTranslations(lang) {
  if (_tCache[lang]) return _tCache[lang];
  const r = await fetch(`/translations/${lang}`);
  const t = await r.json();
  _tCache[lang] = t;
  return t;
}

async function applyTranslations(lang) {
  const t = await loadTranslations(lang);
  // Replace text nodes
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (t[key] !== undefined) el.textContent = t[key];
  });
  // Replace placeholders
  document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
    const key = el.getAttribute('data-i18n-placeholder');
    if (t[key] !== undefined) el.placeholder = t[key];
  });
  // Update document title
  if (t.app_name) document.title = `${t.app_name} — ${document.title.split('—')[1]?.trim() || ''}`;
}

/* ── Language switcher (home page) ─────────────────────────── */
async function switchLanguage(lang) {
  // Persist via server session
  const fd = new FormData();
  fd.append('language', lang);
  await fetch('/set-language', { method: 'POST', body: fd, redirect: 'manual' });

  // Update UI immediately
  await applyTranslations(lang);
  updateFallbackNote(lang);

  // Sync the select dropdown if it exists
  const sel = document.getElementById('lang-switcher');
  if (sel) sel.value = lang;

  // Show status
  const t = _tCache[lang] || {};
  const statusEl = document.getElementById('toggle-status');
  if (statusEl) {
    statusEl.textContent = t.language_changed || 'Language changed!';
    setTimeout(() => { statusEl.textContent = ''; }, 2000);
  }
}

/* Show/hide fallback TTS note for tribal languages */
function updateFallbackNote(lang) {
  const tribal = ['gondi', 'santali', 'bhili', 'mundari'];
  const note = document.getElementById('tts-fallback-note');
  if (!note) return;
  if (tribal.includes(lang)) {
    note.style.display = 'inline-block';
    loadTranslations(lang).then(t => { note.textContent = t.tts_fallback_note || ''; });
  } else {
    note.style.display = 'none';
  }
}

/* ── TTS ─────────────────────────────────────────────────────── */
async function speakText() {
  const text   = document.getElementById('tts-text')?.value?.trim();
  const status = document.getElementById('tts-status');
  const player = document.getElementById('tts-player');
  const audio  = document.getElementById('audio-player');

  if (!text) { if (status) status.textContent = 'Please type some text first.'; return; }
  if (status) { status.textContent = ''; status.classList.add('loading'); }

  try {
    const r = await fetch('/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });

    if (!r.ok) { throw new Error('TTS request failed'); }

    const blob = await r.blob();
    const url  = URL.createObjectURL(blob);
    audio.src  = url;
    player.style.display = 'block';
    audio.play();

    if (status) { status.classList.remove('loading'); status.textContent = ''; }
  } catch (e) {
    if (status) { status.classList.remove('loading'); status.textContent = `Error: ${e.message}`; }
  }
}

/* ── Scan & Explain ──────────────────────────────────────────── */
async function handleScanUpload(input) {
  const file   = input.files[0];
  if (!file) return;

  const status  = document.getElementById('scan-status');
  const results = document.getElementById('scan-results');

  status.classList.add('loading');
  status.textContent = '';
  results.style.display = 'none';

  const fd = new FormData();
  fd.append('image', file);

  try {
    const r    = await fetch('/scan', { method: 'POST', body: fd });
    const data = await r.json();

    document.getElementById('scan-extracted').textContent   = data.extracted  || '(none)';
    document.getElementById('scan-explanation').textContent = data.explanation || '(none)';
    results.style.display = 'flex';
    results.style.flexDirection = 'column';
    results.style.gap = '0.75rem';
  } catch (e) {
    status.textContent = `Error: ${e.message}`;
  } finally {
    status.classList.remove('loading');
  }
}

/* ── AI Tutor (streaming) ────────────────────────────────────── */
let _chatBusy = false;

async function askDoubt() {
  if (_chatBusy) return;
  const input    = document.getElementById('doubt-input');
  const chatBox  = document.getElementById('chat-messages');
  const question = input?.value?.trim();
  if (!question || !chatBox) return;

  // Show user bubble
  chatBox.innerHTML += `<div class="chat-bubble user-bubble">${escHtml(question)}</div>`;
  input.value = '';
  scrollChat();

  // Show bot thinking bubble
  const botId = `bot-${Date.now()}`;
  chatBox.innerHTML += `<div class="chat-bubble bot-bubble" id="${botId}">…</div>`;
  scrollChat();

  _chatBusy = true;
  try {
    const r = await fetch('/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question }),
    });

    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    const botBubble = document.getElementById(botId);
    let reply = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      reply += decoder.decode(value, { stream: true });
      botBubble.textContent = reply;
      scrollChat();
    }
  } catch (e) {
    const botBubble = document.getElementById(botId);
    if (botBubble) botBubble.textContent = `Error: ${e.message}`;
  } finally {
    _chatBusy = false;
  }
}

function scrollChat() {
  const chatBox = document.getElementById('chat-messages');
  if (chatBox) chatBox.scrollTop = chatBox.scrollHeight;
}

/* ── Offline Lessons ─────────────────────────────────────────── */
const _lessons = {};

async function loadLesson(id) {
  const list    = document.getElementById('lesson-list');
  const content = document.getElementById('lesson-content');

  let lesson = _lessons[id];
  if (!lesson) {
    try {
      const r = await fetch(`/static/offline/${id}.json`);
      lesson  = await r.json();
      _lessons[id] = lesson;
    } catch (e) {
      alert('Could not load lesson.');
      return;
    }
  }

  // Detect current lang to prefer hi content if available
  const sel  = document.getElementById('lang-switcher');
  const lang = sel ? sel.value : 'en';
  const useHi = ['hi','gondi','bhili','mundari','santali'].includes(lang);

  document.getElementById('lesson-title').textContent    = (useHi && lesson.title_hi)    ? lesson.title_hi    : lesson.title;
  document.getElementById('lesson-text').textContent     = (useHi && lesson.content_hi)  ? lesson.content_hi  : lesson.content;
  document.getElementById('lesson-activity').textContent = (useHi && lesson.activity_hi) ? lesson.activity_hi : lesson.activity;

  const ul = document.getElementById('lesson-keypoints');
  ul.innerHTML = '';
  const kp = (useHi && lesson.key_points_hi) ? lesson.key_points_hi : lesson.key_points;
  kp.forEach(pt => {
    const li = document.createElement('li');
    li.textContent = pt;
    ul.appendChild(li);
  });

  list.style.display    = 'none';
  content.style.display = 'block';
}

function closelesson() {
  document.getElementById('lesson-list').style.display    = 'flex';
  document.getElementById('lesson-content').style.display = 'none';
  document.getElementById('lesson-list').style.flexDirection = 'column';
}

/* ── Utility ─────────────────────────────────────────────────── */
function escHtml(str) {
  return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
