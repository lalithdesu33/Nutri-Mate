# NutriMate — Presentation Outline (8 slides)

1. **Title:** AI-Based Food Nutrition and Meal Information Assistant — NutriMate.
2. **Problem:** Nutrition information and portion calculations can be confusing; users need approachable food awareness.
3. **Objectives and users:** food estimates, portion totals, Q&A, sample meal plans and image understanding for general users.
4. **Tools/API:** Groq Chat Completions API (only API key), Python, Flask, HTML/CSS/JavaScript, Chart.js.
5. **Architecture:** Browser → Flask → Groq Chat Completions API → Flask → browser; portion scaling/chart in browser.
6. **AI methods:** prompt engineering, structured JSON response, question answering, text generation and image understanding. Emphasize AI estimates are not verified nutrition facts.
7. **Live demo:** search banana; add 150 g; show totals/chart; ask a food-log question; generate meal plan; optionally upload a meal image.
8. **Conclusion and limitations:** useful educational prototype; requires Groq API key and internet; estimates can be inaccurate; not medical advice.

## Suggested demo narration
“NutriMate uses only the Groq API. I search a food, and the model returns approximate nutrition values per 100 grams. When I change the portion, the app calculates the corresponding totals and displays a chart. I can ask questions about my food log, generate a sample meal plan, and upload a food image for visual analysis. These values are AI estimates, not verified nutrition database values.”
