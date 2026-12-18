import os, json, re, logging
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024
GROQ_KEY = os.getenv('GROQ_API_KEY')
# Text model for search, Q&A and meal plans. Vision model for food-image analysis.
# Check https://console.groq.com/docs/models for currently available models.
GROQ_MODEL = os.getenv('GROQ_MODEL', 'openai/gpt-oss-120b')
GROQ_VISION_MODEL = os.getenv('GROQ_VISION_MODEL', 'qwen/qwen3.8-27b')

NUTRIENT_KEYS = ['calories', 'protein', 'carbs', 'fat', 'fiber', 'sugar', 'sodium']

def groq_client():
    if not GROQ_KEY:
        raise RuntimeError('Groq API key is missing. Add GROQ_API_KEY to your .env file.')
    from groq import Groq  # imported lazily so the module can be loaded without the SDK/key
    return Groq(api_key=GROQ_KEY)

def clean_output(text):
    # Some reasoning models (e.g. Qwen) may include <think>...</think> blocks; remove them.
    return re.sub(r'<think>.*?</think>', '', text or '', flags=re.DOTALL).strip()

def ask_model(instructions, prompt, json_mode=False):
    messages = [
        {'role': 'system', 'content': instructions},
        {'role': 'user', 'content': prompt},
    ]
    client = groq_client()
    try:
        kwargs = {'response_format': {'type': 'json_object'}} if json_mode else {}
        response = client.chat.completions.create(model=GROQ_MODEL, messages=messages, **kwargs)
    except Exception:
        if not json_mode:
            raise
        # Some models reject JSON mode; retry as plain text (parse_json_output handles the rest).
        app.logger.warning('JSON mode failed, retrying without it', exc_info=True)
        response = client.chat.completions.create(model=GROQ_MODEL, messages=messages)
    return clean_output(response.choices[0].message.content)

def explain_error(prefix, exc):
    app.logger.error('%s', prefix, exc_info=exc)
    detail = str(getattr(exc, 'message', '') or exc)[:300]
    return f'{prefix} Details: {detail}'

def parse_json_output(text):
    text = text.strip()
    if text.startswith('```'):
        text = text.split('\n', 1)[-1].rsplit('```', 1)[0].strip()
    return json.loads(text)

@app.route('/')
def index():
    return render_template('index.html', groq_ready=bool(GROQ_KEY), usda_ready=False)

@app.get('/api/search')
def search():
    query = (request.args.get('q') or '').strip()
    if len(query) < 2:
        return jsonify({'error': 'Enter at least 2 characters to search for a food.'}), 400
    prompt = (f'Find up to 6 common foods matching: {query!r}. Return ONLY valid JSON as '
              '{"foods":[{"name":"food name","brand":"","dataType":"AI estimate","per100g":'
              '{"calories":0,"protein":0,"carbs":0,"fat":0,"fiber":0,"sugar":0,"sodium":0},'
              '"source":"Groq AI estimate"}]}. Nutrition values are approximate estimates per 100 g '
              'for a typical edible prepared food. Use numeric values only; do not make up brand-specific '
              'values. Include sensible matches and mark source as Groq AI estimate.')
    try:
        raw = ask_model('You are a careful general food nutrition assistant. Provide plausible approximate nutrition estimates, never claim these are verified database facts. Return JSON only.', prompt, json_mode=True)
        data = parse_json_output(raw)
        foods = data.get('foods', [])[:6]
        for food in foods:
            food.setdefault('brand', '')
            food.setdefault('dataType', 'AI estimate')
            food.setdefault('source', 'Groq AI estimate')
            per = food.setdefault('per100g', {})
            for key in NUTRIENT_KEYS:
                try: per[key] = max(0, float(per.get(key, 0) or 0))
                except (TypeError, ValueError): per[key] = 0
            food['name'] = str(food.get('name', 'Food'))
        return jsonify({'foods': foods, 'notice': 'AI-estimated nutrition values per 100 g; not verified database values.'})
    except RuntimeError as e: return jsonify({'error': str(e)}), 503
    except Exception as e: return jsonify({'error': explain_error('Groq food search failed.', e)}), 502

@app.post('/api/ask')
def ask():
    data = request.get_json(silent=True) or {}
    question = (data.get('question') or '').strip()
    foods = data.get('foods') or []
    if not question: return jsonify({'error': 'Please enter a question.'}), 400
    context = json.dumps(foods[:20], ensure_ascii=False)
    instructions = ('You are NutriMate, a food nutrition and meal information assistant. Nutrition values in the user context are AI estimates, not verified facts. '
                   'Do not overstate precision. State assumptions, use practical portions, and provide general educational information only. '
                   'Do not diagnose, prescribe, or promise weight loss. For medical conditions, pregnancy, eating disorders, or highly restrictive diets, '
                   'advise consulting a registered dietitian or clinician. Keep answers clear and structured.')
    try: return jsonify({'answer': ask_model(instructions, f'Logged food context (estimated):\n{context}\n\nUser question: {question}')})
    except RuntimeError as e: return jsonify({'error': str(e)}), 503
    except Exception as e: return jsonify({'error': explain_error('Groq request failed.', e)}), 502

@app.post('/api/meal-plan')
def meal_plan():
    data = request.get_json(silent=True) or {}
    goal = data.get('goal', 'balanced eating')
    calories = data.get('calories', 2000)
    preferences = data.get('preferences', 'No preferences provided')
    prompt = (f'Create a one-day sample meal plan for the general goal: {goal}. Approximate daily energy target: {calories} kcal. '
              f'Food preferences: {preferences}. Provide breakfast, lunch, dinner and one snack, practical portions, and an explanation. '
              'Nutrition estimates are approximate and generated by AI; do not imply verified totals. Calorie needs vary. This is not medical advice.')
    try: return jsonify({'plan': ask_model('You are NutriMate, a careful general wellness meal-planning assistant. Avoid unsafe restrictive advice and disclose estimates.', prompt)})
    except RuntimeError as e: return jsonify({'error': str(e)}), 503
    except Exception as e: return jsonify({'error': explain_error('Groq request failed.', e)}), 502

@app.post('/api/vision')
def vision():
    if not GROQ_KEY: return jsonify({'error': 'Groq API key is missing.'}), 503
    if 'image' not in request.files: return jsonify({'error': 'Upload a food image first.'}), 400
    image = request.files['image']
    if not image.filename: return jsonify({'error': 'Choose an image file.'}), 400
    if image.mimetype not in ('image/jpeg', 'image/png', 'image/webp'): return jsonify({'error': 'Use JPG, PNG or WEBP.'}), 400
    import base64
    encoded = base64.b64encode(image.read()).decode('utf-8')
    try:
        result = groq_client().chat.completions.create(model=GROQ_VISION_MODEL, messages=[{'role':'user','content':[
            {'type':'text','text':'Identify visible food items and estimate likely portion sizes. If asked for nutrition, provide broad approximate estimates and explicitly state uncertainty. Do not claim exact values or identify ingredients that are not clearly visible.'},
            {'type':'image_url','image_url':{'url':f'data:{image.mimetype};base64,{encoded}'}}]}])
        return jsonify({'analysis': clean_output(result.choices[0].message.content)})
    except Exception as e: return jsonify({'error': explain_error('Image analysis failed.', e)}), 502

@app.errorhandler(413)
def too_large(_): return jsonify({'error': 'Image is too large (maximum 8 MB).'}), 413

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG', 'false').lower() == 'true')
