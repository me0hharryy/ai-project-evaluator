import os
from flask import Flask, render_template, request, jsonify
from evaluator import evaluate_repository

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/evaluate', methods=['POST'])
def evaluate():
    data = request.json
    repo_url = data.get('url')
    
    if not repo_url:
        return jsonify({"error": "Repository URL is required"}), 400
        
    try:
        # Extract owner and repo name from URL
        # Basic validation
        parts = repo_url.rstrip('/').split('/')
        if len(parts) < 2:
            return jsonify({"error": "Invalid GitHub URL"}), 400
            
        owner = parts[-2]
        repo = parts[-1]
        
        result = evaluate_repository(owner, repo)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
