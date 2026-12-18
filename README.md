# NutriMate — AI-Based Food Nutrition and Meal Information Assistant

A Flask mini-project aligned with the uploaded AI application guidelines. **The only API key required is a Groq API key.**

## Features
- Groq-powered food search with approximate nutrient estimates per 100 g
- Portion calculator for calories, protein, carbohydrates, fat and fiber
- Daily food log, macro chart and CSV export
- Groq natural-language nutrition Q&A grounded in the current food log
- AI-generated sample meal plan based on a general goal, calorie target and preferences
- Groq image understanding for food identification and approximate portions

## API and technology details
- **Groq Chat Completions API:** all AI features: food search/estimation, Q&A, meal-plan generation and image understanding.
- **Flask:** local web server and backend routes.
- **Chart.js:** visualizes the logged macronutrients.
- **No USDA API, no other nutrition API, and no second API key.**

Nutrition values from food search are AI-generated estimates, not verified laboratory or database facts. They may be inaccurate, especially for regional recipes, brands, cooking methods and mixed dishes. Treat them as educational approximations.

## Setup (Windows / VS Code)
1. Install Python 3.10 or newer.
2. Extract the ZIP and open the `food_nutrition_ai` folder in VS Code.
3. In the terminal run `python -m venv .venv`.
4. Activate it: Windows PowerShell ` .\.venv\Scripts\Activate.ps1 `; macOS/Linux `source .venv/bin/activate`.
5. Install packages: `pip install -r requirements.txt`.
6. Copy `.env.example` to `.env` and replace `your_groq_api_key_here` with your Groq API key from https://console.groq.com/keys. Keep the key private.
7. Run `python app.py`.
8. Open http://127.0.0.1:5000.

Groq offers a free tier with rate limits; check https://console.groq.com for current limits and pricing. Never put the API key in JavaScript or commit `.env`.

## Demo walkthrough
1. Search `banana` or `boiled egg`; review the estimated per-100-g nutrition.
2. Add foods and change grams; demonstrate automatic calorie and macro totals and chart.
3. Ask a question such as `Summarize my logged foods and suggest a balanced addition`.
4. Generate a sample meal plan for balanced eating, weight maintenance or another general goal.
5. Upload a clear meal photo to demonstrate image understanding.

## Architecture
Browser (HTML/CSS/JavaScript) → Flask routes → Groq Chat Completions API → Flask JSON response → UI/chart. Portion totals are calculated deterministically in JavaScript from the AI-estimated per-100-g values.

## Testing
Run `pytest -q`. Live feature tests require a valid Groq API key, internet access and available Groq rate limits.

## Safety and limitations
This is an educational wellness prototype, not medical advice. AI nutrition numbers are estimates and can be wrong. Image portion sizes are uncertain. Do not use it to manage a medical condition, allergies or a therapeutic diet; consult a qualified clinician or registered dietitian.
