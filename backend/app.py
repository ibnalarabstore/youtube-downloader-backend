from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp
import os

app = Flask(__name__)
CORS(app)  # يسمح لموقعك على GitHub Pages بالاتصال بهذا الخادم

@app.route('/')
def home():
    return jsonify({"status": "API is running", "version": "1.1"})

@app.route('/api/info', methods=['POST'])
def get_info():
    """يستقبل رابط يوتيوب ويعيد معلومات الفيديو + روابط التنزيل"""
    data = request.get_json()
    url = data.get('url', '').strip()
    if not url:
        return jsonify({"error": "الرجاء إدخال رابط"}), 400

    # إعدادات متقدمة لـ yt-dlp لتجاوز حماية يوتيوب
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'format': 'best',
        'nocheckcertificate': True,
        'js_runtimes': {'deno': {}},
        'extractor_args': {
            'youtube': {
                'player_client': ['tv', 'mweb', 'web_safari'], # محاولة عدة عملاء
                'skip': ['hls', 'dash'] # تخطي بعض الصيغ المعقدة لتسريع الاستخراج
            }
        },
        'force_ipv4': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            formats = []
            
            for f in info.get('formats', []):
                if f.get('url') and f.get('ext') == 'mp4' and f.get('vcodec') != 'none':
                    formats.append({
                        'quality': f.get('format_note') or f.get('resolution') or 'unknown',
                        'ext': f.get('ext'),
                        'url': f.get('url'),
                        'filesize': f.get('filesize'),
                    })
            
            # إزالة التكرار حسب الجودة
            seen = set()
            unique_formats = []
            for fmt in formats:
                if fmt['quality'] not in seen:
                    seen.add(fmt['quality'])
                    unique_formats.append(fmt)

            return jsonify({
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
                'duration': info.get('duration'),
                'uploader': info.get('uploader'),
                'formats': unique_formats[:10]  # أول 10 جودات فقط
            })
    except Exception as e:
        return jsonify({"error": f"فشل التحليل: {str(e)}"}), 500

if __name__ == '__main__':
    # Render يحدد المنفذ تلقائياً عبر متغير البيئة PORT
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
