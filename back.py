import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)

# تفعيل CORS للسماح للـ Frontend في Canvas بالاتصال بالسيرفر
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route('/')
def status():
    return jsonify({
        "status": "online",
        "system": "Osama Pro Downloader Engine",
        "version": "3.5.0"
    })

@app.route('/get_video_info', methods=['GET'])
def get_video_info():
    video_url = request.args.get('url')
    
    if not video_url:
        return jsonify({"error": "يرجى تقديم رابط الفيديو"}), 400

    # إعدادات yt-dlp المتطورة لتجاوز الحماية وجلب روابط مباشرة
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'format': 'best',
        'nocheckcertificate': True,
        # إضافة User-Agent حديث لضمان عدم الحظر
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # استخراج المعلومات بدون تحميل الملف فعلياً على السيرفر
            info = ydl.extract_info(video_url, download=False)
            
            if not info:
                return jsonify({"error": "تعذر جلب بيانات الفيديو"}), 500

            formats_list = []
            
            # تصفية الصيغ المتاحة (فيديو وصوت معاً)
            if 'formats' in info:
                for f in info['formats']:
                    # نختار فقط الصيغ التي تحتوي على فيديو وصوت لسهولة التحميل المباشر
                    if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                        formats_list.append({
                            "quality": f.get('format_note', 'Standard'),
                            "ext": f.get('ext', 'mp4'),
                            "url": f.get('url'), # الرابط المباشر للتحميل
                            "size": f.get('filesize', 0)
                        })

            # إرسال النتيجة للواجهة الأمامية
            return jsonify({
                "title": info.get('title', 'Video'),
                "thumbnail": info.get('thumbnail', ''),
                "duration": info.get('duration', 0),
                "formats": formats_list
            })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # الحصول على البورت تلقائياً من Render أو الاستضافة
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)