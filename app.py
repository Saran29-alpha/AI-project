import os
from flask import Flask, render_template, request, jsonify
from utils.parser import extract_text
from utils.matcher import compute_tfidf_similarity

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20MB

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/match', methods=['POST'])
def match():
    try:
        job_desc_text = (request.form.get('job_desc') or '').strip()

        # Optional job description file
        job_file = request.files.get('job_file')
        if job_file and job_file.filename:
            _, jd_text = extract_text(job_file)
            job_desc_text = (job_desc_text + "\n" + jd_text).strip()

        # Resumes
        files = request.files.getlist('resumes')
        resumes = []
        for f in files:
            if f and f.filename:
                fname, text = extract_text(f)
                resumes.append((fname, text))

        if not resumes:
            return jsonify({"error": "No resumes uploaded."}), 400
        if not job_desc_text:
            return jsonify({"error": "Job description is empty."}), 400

        results = compute_tfidf_similarity(job_desc_text, resumes)
        print("DEBUG Results:", results)  # 👈 Debug log
        return jsonify({"results": results}), 200

    except Exception as e:
        return jsonify({"error": f"Server error: {type(e).__name__}: {str(e)}"}), 500

# 🔍 Test route for debugging
@app.route('/testjson')
def testjson():
    return jsonify({
        "results": [
            {"filename": "Resume1.pdf", "score": 88.5, "top_terms": ["python", "sql"]},
            {"filename": "Resume2.pdf", "score": 62.3, "top_terms": ["html", "css"]}
        ]
    })

@app.route('/test')
def test():
    results = [
        {"filename": "Resume1.pdf", "score": 85.67, "top_terms": ["python", "django"]}
    ]
    return jsonify({"results": results})

@app.errorhandler(413)
def too_large(_):
    return jsonify({"error": "File too large."}), 413

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
