from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)  # يسمح لموقعك على GitHub Pages بالاتصال بهذا الخادم

@app.route('/')
def home():
    return jsonify({"status": "API is running"})

@app.route('/api/info', methods=['POST'])
def get_info():
    """يستقبل رابط يوتيوب ويعيد معلومات الفيديو + روابط التنزيل"""
    data = request.get_json()
    url = data.get('url', '').strip()
    if not url:
        return jsonify({"error": "الرجاء إدخال رابط"}), 400

    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'format': 'best',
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
                'formats': unique_formats[:8]  # أول 8 جودات فقط
            })
    except Exception as e:
        return jsonify({"error": f"فشل التحليل: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
