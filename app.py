
from flask import Flask, render_template_string, request, jsonify, Response
import requests
import os

app = Flask(__name__)

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.environ.get("ELEVENLABS_VOICE_ID")

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>TagalogBridge</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: linear-gradient(135deg, #0038a8 0%, #ce1126 100%); min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px; }
.container { background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); max-width: 500px; width: 100%; padding: 40px; }
h1 { text-align: center; color: #333; margin-bottom: 6px; font-size: 30px; }
.subtitle { text-align: center; color: #666; margin-bottom: 20px; font-size: 13px; }
.flag { text-align: center; font-size: 28px; margin-bottom: 15px; }
.lang-label { text-align: center; font-size: 12px; color: #999; margin-bottom: 8px; }
.lang-section { display: flex; gap: 10px; margin-bottom: 25px; }
.lang-btn { flex: 1; padding: 12px; border: 2px solid #ddd; background: white; border-radius: 10px; cursor: pointer; font-weight: 600; font-size: 15px; transition: all 0.3s; }
.lang-btn.active { background: #0038a8; color: white; border-color: #0038a8; }
input { width: 100%; padding: 12px; margin-bottom: 15px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; }
.record-section { text-align: center; margin: 20px 0; }
.record-btn { width: 110px; height: 110px; border-radius: 50%; border: none; background: #0038a8; color: white; font-size: 44px; cursor: pointer; margin: 0 auto; transition: all 0.3s; display: flex; align-items: center; justify-content: center; }
.record-btn:hover { background: #002a7d; }
.record-btn.recording { background: #ff4757; animation: pulse 1s infinite; }
@keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.1); } }
.status { text-align: center; color: #666; font-size: 13px; margin-top: 10px; min-height: 20px; }
.main-btn { width: 100%; padding: 13px; border: none; border-radius: 8px; background: #0038a8; color: white; cursor: pointer; font-weight: 700; margin-bottom: 10px; transition: all 0.3s; font-size: 15px; }
.main-btn:hover { background: #002a7d; }
.main-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.download-btn { width: 100%; padding: 10px; border: 2px solid #2ed573; border-radius: 8px; background: white; color: #2ed573; cursor: pointer; font-weight: 600; margin-bottom: 10px; transition: all 0.3s; font-size: 14px; }
.download-btn:hover { background: #2ed573; color: white; }
.clear-btn { width: 100%; padding: 10px; border: 2px solid #ddd; border-radius: 8px; background: white; color: #999; cursor: pointer; font-weight: 600; margin-bottom: 10px; transition: all 0.3s; font-size: 14px; }
.clear-btn:hover { border-color: #ff4757; color: #ff4757; }
.result { background: #f5f5f5; padding: 15px; border-radius: 8px; margin-top: 10px; display: none; }
.result.show { display: block; }
.result-title { font-weight: 700; margin-bottom: 8px; color: #333; font-size: 13px; text-transform: uppercase; letter-spacing: 0.5px; }
.result-text { font-size: 14px; line-height: 1.8; color: #444; white-space: pre-wrap; }
.result-text.tagalog { font-size: 15px; line-height: 1.9; }
.divider { border: none; border-top: 1px solid #ddd; margin: 12px 0; }
.section-box { background: #fff; border: 1px solid #e0e0e0; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
.section-box.tagalog-box { border-left: 4px solid #ce1126; }
.section-box.english-box { border-left: 4px solid #2b7fcc; }
.voice-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 15px; font-size: 14px; color: #555; }
.voice-row label { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.voice-row input { width: auto; margin: 0; transform: scale(1.3); }
.replay-btn { padding: 8px 14px; border: 2px solid #0038a8; border-radius: 8px; background: white; color: #0038a8; cursor: pointer; font-weight: 600; font-size: 14px; }
.replay-btn:disabled { opacity: 0.4; cursor: not-allowed; }
</style>
</head>
<body>
<div class="container">
<div class="flag">🇵🇭 🌉 🇬🇧</div>
<h1>TagalogBridge</h1>
<p class="subtitle">Tagalog ↔ English • Voice Translation</p>

<div class="lang-label">I am speaking / Nagsasalita ako ng:</div>
<div class="lang-section">
  <button class="lang-btn active" id="lang_tl" onclick="setLang('tl')">🇵🇭 Tagalog</button>
  <button class="lang-btn" id="lang_en" onclick="setLang('en')">🇬🇧 English</button>
</div>

<input type="text" id="session_title" placeholder="Session title / Pamagat...">

<div class="voice-row">
  <label><input type="checkbox" id="speak_toggle" checked> 🔊 Speak translation / Basahin nang malakas</label>
  <div style="display:flex; gap:6px;">
    <button class="replay-btn" id="replay_btn" onclick="replayAudio()" disabled>🔁 Replay</button>
    <button class="replay-btn" id="save_audio_btn" onclick="saveAudio()" disabled>💾 Audio</button>
  </div>
</div>

<div class="record-section">
  <button class="record-btn" id="record_btn" onclick="toggleRecord()">🎙️</button>
  <div class="status" id="status">Pindutin para mag-record / Click to record</div>
</div>

<button class="main-btn" id="submit_btn" onclick="process()" disabled>🔄 Translate / Isalin</button>
<button class="download-btn" id="download_btn" onclick="downloadAndClear()" style="display:none">💾 Download & Save / I-save</button>
<button class="clear-btn" onclick="clearAll()">🗑️ Clear / Burahin</button>

<div id="result" class="result">
  <div class="section-box tagalog-box">
    <div class="result-title">🎙️ Orihinal na Teksto (Tagalog) / Original Tagalog</div>
    <div class="result-text tagalog" id="text_tl"></div>
  </div>
  <div class="section-box english-box">
    <div class="result-title">🎙️ Original English Text</div>
    <div class="result-text" id="text_en"></div>
  </div>
  <div class="divider"></div>
  <div class="section-box english-box">
    <div class="result-title">🔄 English Translation</div>
    <div class="result-text" id="translation_en"></div>
  </div>
  <div class="section-box tagalog-box">
    <div class="result-title">🔄 Salin sa Tagalog / Tagalog Translation</div>
    <div class="result-text tagalog" id="translation_tl"></div>
  </div>
</div>
</div>

<script>
let mediaRecorder;
let audioChunks = [];
let isRecording = false;
let recordedAudio = null;
let selectedLang = 'tl';
const player = new Audio();
let lastAudioUrl = null;
let lastAudioBlob = null;

// Hiljainen WAV, jolla iPhone-Safari avataan toistolle napin painalluksen aikana
function silentWavUrl() {
  const n = 800, buf = new ArrayBuffer(44 + n), v = new DataView(buf);
  const w = (o, t) => { for (let i = 0; i < t.length; i++) v.setUint8(o + i, t.charCodeAt(i)); };
  w(0, 'RIFF'); v.setUint32(4, 36 + n, true); w(8, 'WAVE'); w(12, 'fmt ');
  v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true);
  w(36, 'data'); v.setUint32(40, n, true);
  for (let i = 0; i < n; i++) v.setUint8(44 + i, 128);
  return URL.createObjectURL(new Blob([buf], { type: 'audio/wav' }));
}
const SILENT = silentWavUrl();

function unlockAudio() {
  try { player.src = SILENT; const p = player.play(); if (p) p.catch(() => {}); } catch (e) {}
}

async function speak(text, lang) {
  const res = await fetch('/speak', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: text, lang: lang })
  });
  if (!res.ok) {
    let msg = 'Speech failed';
    try { msg = (await res.json()).error; } catch (e) {}
    throw new Error(msg);
  }
  const blob = await res.blob();
  if (lastAudioUrl) URL.revokeObjectURL(lastAudioUrl);
  lastAudioBlob = new Blob([blob], { type: 'audio/mpeg' });
  lastAudioUrl = URL.createObjectURL(lastAudioBlob);
  document.getElementById('replay_btn').disabled = false;
  document.getElementById('save_audio_btn').disabled = false;
  player.src = lastAudioUrl;
  await player.play();
}

async function saveAudio() {
  if (!lastAudioBlob) return;
  const title = (document.getElementById('session_title').value || 'translation').replace(/[^a-zA-Z0-9_-]+/g, '_');
  const stamp = new Date().toISOString().slice(0,16).replace(/[:T]/g, '-');
  const name = 'tagalogbridge_' + title + '_' + stamp + '.mp3';
  const file = new File([lastAudioBlob], name, { type: 'audio/mpeg' });
  // iPhone: jakovalikko (Tallenna tiedostoihin, WhatsApp, AirDrop...)
  if (navigator.canShare && navigator.canShare({ files: [file] })) {
    try { await navigator.share({ files: [file], title: name }); return; }
    catch (e) { if (e.name === 'AbortError') return; }
  }
  // Tietokone: tavallinen lataus
  const url = URL.createObjectURL(file);
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function replayAudio() {
  if (!lastAudioUrl) return;
  player.src = lastAudioUrl;
  player.currentTime = 0;
  player.play().catch(e => alert('Audio error: ' + e.message));
}

function setLang(lang) {
  selectedLang = lang;
  document.querySelectorAll('.lang-btn').forEach(el => el.classList.remove('active'));
  document.getElementById('lang_' + lang).classList.add('active');
  document.getElementById('status').textContent = lang === 'tl'
    ? 'Pindutin para mag-record / Click to record'
    : 'Click to record / Pindutin para mag-record';
}

function appendText(id, newText) {
  if (!newText) return;
  const el = document.getElementById(id);
  const sep = '\\n\\n— ' + new Date().toLocaleTimeString() + ' —\\n';
  el.textContent = el.textContent ? el.textContent + sep + newText : newText;
}

async function toggleRecord() {
  if (!isRecording) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const types = ['audio/mp4','audio/webm;codecs=opus','audio/webm','audio/ogg'];
      const mimeType = types.find(t => MediaRecorder.isTypeSupported(t)) || '';
      const options = mimeType ? { mimeType, audioBitsPerSecond: 32000 } : {};
      mediaRecorder = new MediaRecorder(stream, options);
      audioChunks = [];
      mediaRecorder.ondataavailable = e => { if (e.data && e.data.size > 0) audioChunks.push(e.data); };
      mediaRecorder.onstop = () => {
        const finalType = mediaRecorder.mimeType || mimeType || 'audio/mp4';
        recordedAudio = new Blob(audioChunks, { type: finalType });
        console.log('Recorded:', recordedAudio.size, 'bytes, type:', finalType);
        document.getElementById('submit_btn').disabled = false;
      };
      mediaRecorder.start(500);
      isRecording = true;
      document.getElementById('record_btn').textContent = '⏹️';
      document.getElementById('record_btn').classList.add('recording');
      document.getElementById('status').textContent = selectedLang === 'tl' ? '🔴 Nagre-record...' : '🔴 Recording...';
      document.getElementById('submit_btn').disabled = true;
    } catch (e) {
      alert('Microphone error: ' + e.message);
    }
  } else {
    mediaRecorder.stop();
    mediaRecorder.stream.getTracks().forEach(t => t.stop());
    isRecording = false;
    document.getElementById('record_btn').textContent = '🎙️';
    document.getElementById('record_btn').classList.remove('recording');
    document.getElementById('status').textContent = selectedLang === 'tl'
      ? '✅ Handa na! Pindutin ang Isalin'
      : '✅ Done! Press Translate';
  }
}

async function process() {
  if (!recordedAudio) return;
  const btn = document.getElementById('submit_btn');
  btn.disabled = true;
  btn.textContent = selectedLang === 'tl' ? '⏳ Isinasalin...' : '⏳ Translating...';
  const wantSpeech = document.getElementById('speak_toggle').checked;
  if (wantSpeech) unlockAudio();
  try {
    const ext = recordedAudio.type.includes('mp4') ? 'mp4'
      : recordedAudio.type.includes('ogg') ? 'ogg'
      : recordedAudio.type.includes('wav') ? 'wav' : 'webm';
    const filename = 'audio.' + ext;
    const formData = new FormData();
    formData.append('audio', recordedAudio, filename);
    formData.append('lang', selectedLang);
    const res = await fetch('/process', { method: 'POST', body: formData });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error);
    const transcribeData = { text: data.text };
    const translateData = { translation: data.translation };

    if (selectedLang === 'tl') {
      appendText('text_tl', transcribeData.text);
      appendText('translation_en', translateData.translation);
    } else {
      appendText('text_en', transcribeData.text);
      appendText('translation_tl', translateData.translation);
    }

    document.getElementById('result').classList.add('show');
    document.getElementById('download_btn').style.display = 'block';

    if (wantSpeech) {
      btn.textContent = '🔊 ...';
      const targetLang = selectedLang === 'tl' ? 'en' : 'tl';
      try { await speak(translateData.translation, targetLang); }
      catch (e) { alert('Voice error: ' + e.message); }
    }
  } catch (e) {
    alert('Error: ' + e.message);
  } finally {
    btn.disabled = false;
    btn.textContent = '🔄 Translate / Isalin';
  }
}

function downloadAndClear() {
  const title = document.getElementById('session_title').value || 'session';
  let content = 'TAGALOGBRIDGE - ' + title + '\\n';
  content += 'Date: ' + new Date().toLocaleString() + '\\n';
  content += '='.repeat(50) + '\\n\\n';
  const tl = document.getElementById('text_tl').textContent;
  const en = document.getElementById('text_en').textContent;
  const trEn = document.getElementById('translation_en').textContent;
  const trTl = document.getElementById('translation_tl').textContent;
  if (tl) content += 'TAGALOG ORIGINAL:\\n' + tl + '\\n\\n';
  if (en) content += 'ENGLISH ORIGINAL:\\n' + en + '\\n\\n';
  if (trEn) content += 'ENGLISH TRANSLATION:\\n' + trEn + '\\n\\n';
  if (trTl) content += 'TAGALOG TRANSLATION:\\n' + trTl + '\\n';
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'tagalogbridge_' + title.replace(/\\s+/g,'_') + '_' + new Date().toISOString().slice(0,10) + '.txt';
  a.click();
  URL.revokeObjectURL(url);
  setTimeout(() => clearAll(), 500);
}

function clearAll() {
  ['text_tl','text_en','translation_tl','translation_en'].forEach(id => {
    document.getElementById(id).textContent = '';
  });
  document.getElementById('result').classList.remove('show');
  document.getElementById('submit_btn').disabled = true;
  document.getElementById('download_btn').style.display = 'none';
  document.getElementById('status').textContent = selectedLang === 'tl'
    ? 'Pindutin para mag-record / Click to record'
    : 'Click to record / Pindutin para mag-record';
  document.getElementById('record_btn').textContent = '🎙️';
  recordedAudio = null;
  if (lastAudioUrl) { URL.revokeObjectURL(lastAudioUrl); lastAudioUrl = null; }
  lastAudioBlob = null;
  document.getElementById('replay_btn').disabled = true;
  document.getElementById('save_audio_btn').disabled = true;
}
</script>
</body>
</html>"""

@app.route('/')
def home():
    return render_template_string(HTML)

class ApiError(Exception):
    pass


def do_transcribe(audio_file, lang):
    whisper_lang = 'tl' if lang == 'tl' else 'en'
    r = requests.post(
        'https://api.openai.com/v1/audio/transcriptions',
        headers={'Authorization': f'Bearer {OPENAI_API_KEY}'},
        files={'file': (audio_file.filename or 'audio.webm', audio_file.read(), audio_file.content_type or 'audio/webm')},
        data={'model': 'gpt-4o-mini-transcribe', 'language': whisper_lang},
        timeout=60
    )
    if r.status_code != 200:
        raise ApiError('Transcription failed (' + str(r.status_code) + '): ' + r.text[:300])
    return r.json().get('text', '').strip()


def do_translate(text, lang):
    if lang == 'tl':
        prompt = f"You are a professional medical interpreter. Translate the following Tagalog (Filipino) text to English accurately and completely. The speaker may mix Tagalog and English (Taglish); translate everything into natural English. Return ONLY the English translation, nothing else.\n\nTagalog text: {text}"
    else:
        prompt = f"You are a professional medical interpreter. Translate the following English text to Tagalog (Filipino) accurately and completely. Use clear, natural everyday Tagalog that a patient would understand; keep common medical terms in English where Filipinos normally use them. Return ONLY the Tagalog translation, nothing else.\n\nEnglish text: {text}"
    r = requests.post(
        'https://api.anthropic.com/v1/messages',
        headers={
            'x-api-key': ANTHROPIC_API_KEY,
            'anthropic-version': '2023-06-01'
        },
        json={
            'model': 'claude-haiku-5-5',
            'max_tokens': 2000,
            'messages': [{'role': 'user', 'content': prompt}]
        },
        timeout=60
    )
    if r.status_code != 200:
        raise ApiError('Translation failed (Claude ' + str(r.status_code) + '): ' + r.text[:300])
    result = r.json()
    # Kootaan vain tekstilohkot (uudet mallit voivat palauttaa muitakin lohkoja)
    translation = '\n'.join(
        b.get('text', '') for b in result.get('content', []) if b.get('type') == 'text'
    ).strip()
    if not translation:
        raise ApiError('Translation failed: no text in Claude response (stop_reason: '
                       + str(result.get('stop_reason')) + ')')
    return translation


@app.route('/process', methods=['POST'])
def process_audio():
    # Litterointi + kaannos yhdella pyynnolla = yksi vahemman matkaa puhelimesta palvelimelle
    try:
        lang = request.form.get('lang', 'tl')
        text = do_transcribe(request.files['audio'], lang)
        if not text:
            return jsonify({'error': 'No speech detected / Walang narinig'}), 400
        translation = do_translate(text, lang)
        return jsonify({'text': text, 'translation': translation})
    except ApiError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/transcribe', methods=['POST'])
def transcribe():
    try:
        return jsonify({'text': do_transcribe(request.files['audio'], request.form.get('lang', 'tl'))})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/translate', methods=['POST'])
def translate():
    try:
        data = request.json
        return jsonify({'translation': do_translate(data['text'], data.get('lang', 'tl'))})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/speak', methods=['POST'])
def speak():
    try:
        data = request.json
        text = (data.get('text') or '').strip()
        if not text:
            return jsonify({'error': 'No text'}), 400
        text = text[:4000]
        # 1) Oma kloonattu ääni ElevenLabsista, jos avaimet on asetettu
        if ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID:
            r = requests.post(
                f'https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}?output_format=mp3_44100_128',
                headers={'xi-api-key': ELEVENLABS_API_KEY, 'Content-Type': 'application/json'},
                json={
                    'text': text,
                    'model_id': 'eleven_flash_v2_5',
                    'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8}
                },
                timeout=60
            )
            if r.status_code == 200:
                return Response(r.content, mimetype='audio/mpeg')
            return jsonify({'error': 'ElevenLabs (' + str(r.status_code) + '): ' + r.text[:300]}), 500
        # 2) Varalla OpenAI:n valmisääni
        r = requests.post(
            'https://api.openai.com/v1/audio/speech',
            headers={'Authorization': f'Bearer {OPENAI_API_KEY}', 'Content-Type': 'application/json'},
            json={'model': 'gpt-4o-mini-tts', 'voice': 'alloy', 'input': text, 'response_format': 'mp3'},
            timeout=60
        )
        if r.status_code != 200:
            return jsonify({'error': 'OpenAI TTS (' + str(r.status_code) + '): ' + r.text[:300]}), 500
        return Response(r.content, mimetype='audio/mpeg')
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port) 
