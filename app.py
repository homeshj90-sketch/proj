from flask import Flask, render_template, request, jsonify
from groq import Groq
import os

app = Flask(__name__)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are an Amazon listing expert and conversion rate optimizer. 
Analyze the given product listing and provide brutally honest, actionable feedback.

Structure your response EXACTLY as follows with these section headers:

SCORE: X/10

WHAT'S WORKING:
- Point 1
- Point 2
- Point 3

CRITICAL WEAKNESSES:
- Point 1
- Point 2
- Point 3

QUICK WINS (fix these today):
- Point 1
- Point 2
- Point 3

REWRITTEN TITLE:
[Write a better title]

REWRITTEN BULLET 1:
[Rewrite their first bullet or write a strong one if missing]

Be specific, direct, and ruthless. No fluff. Focus on conversion, SEO, and buyer psychology."""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    listing = data.get('listing', '').strip()
    
    if not listing:
        return jsonify({'error': 'No listing provided'}), 400
    
    if len(listing) < 20:
        return jsonify({'error': 'Please paste more listing details'}), 400

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Analyze this Amazon listing:\n\n{listing}"}
            ],
            max_tokens=1500,
            temperature=0.7
        )
        
        result = response.choices[0].message.content
        return jsonify({'analysis': result})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
