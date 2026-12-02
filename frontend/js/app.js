const urlInput = document.getElementById('urlInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const loader = document.getElementById('loader');
const errorBox = document.getElementById('errorBox');
const resultCard = document.getElementById('resultCard');
const videoThumb = document.getElementById('videoThumb');
const videoTitle = document.getElementById('videoTitle');
const videoMeta = document.getElementById('videoMeta');
const formatsList = document.getElementById('formatsList');

function isValidYouTubeUrl(url) {
    const regex = /^(https?:\/\/)?(www\.)?(youtube\.com\/watch\?v=|youtu\.be\/)[\w-]+/;
    return regex.test(url);
}

function showError(message) {
    errorBox.textContent = message;
    errorBox.classList.remove('hidden');
}

function hideError() {
    errorBox.classList.add('hidden');
}

function formatDuration(seconds) {
    if (!seconds) return '';
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${s.toString().padStart(2, '0')}`;
}

analyzeBtn.addEventListener('click', async () => {
    const url = urlInput.value.trim();
    hideError();
    resultCard.classList.add('hidden');

    if (!url) return showError('الرجاء إدخال رابط');
    if (!isValidYouTubeUrl(url)) return showError('الرابط ليس رابط يوتيوب صحيح');

    loader.classList.remove('hidden');
    analyzeBtn.disabled = true;

    try {
        const data = await fetchVideoInfo(url);
        videoThumb.src = data.thumbnail || '';
        videoTitle.textContent = data.title || 'بدون عنوان';
        videoMeta.textContent = `${data.uploader || ''} • ${formatDuration(data.duration)}`;

        formatsList.innerHTML = '';
        if (!data.formats || data.formats.length === 0) {
            formatsList.innerHTML = '<p style="color:#999">لا توجد جودات متاحة</p>';
        } else {
            data.formats.forEach(fmt => {
                const a = document.createElement('a');
                a.href = fmt.url;
                a.className = 'format-btn';
                a.textContent = `${fmt.quality} (${fmt.ext})`;
                a.target = '_blank';
                a.rel = 'noopener';
                formatsList.appendChild(a);
            });
        }
        resultCard.classList.remove('hidden');
    } catch (err) {
        showError(err.message);
    } finally {
        loader.classList.add('hidden');
        analyzeBtn.disabled = false;
    }
});

// التنفيذ عند الضغط على Enter
urlInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') analyzeBtn.click();
});
