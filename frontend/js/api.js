// ⚠️ استبدل هذا الرابط برابط خادمك على Render
const API_BASE_URL = 'https://yt-downloader-api-mg3r.onrender.com/';

async function fetchVideoInfo(youtubeUrl) {
    const response = await fetch(`${API_BASE_URL}/api/info`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: youtubeUrl })
    });
    if (!response.ok) {
        const err = await response.json();
        throw new Error(err.error || 'حدث خطأ في الخادم');
    }
    return await response.json();
}
