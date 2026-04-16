from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
import re

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = str(Path(__file__).parent / 'uploads')
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)

GENETIC_RULES = {
    'lactose_intolerance': {
        'title': 'Lactose Sensitivity',
        'summary': 'Reduce lactose-heavy dairy and prioritize lactose-free alternatives, yogurt substitutes, tofu, and calcium-rich foods.',
        'tags_block': ['contains_dairy'],
        'tags_prefer': ['lactose_free', 'calcium_rich']
    },
    'caffeine_sensitivity': {
        'title': 'Caffeine Sensitivity',
        'summary': 'Prefer lower-caffeine beverages and keep total caffeine exposure moderate.',
        'tags_block': ['high_caffeine'],
        'tags_prefer': ['low_caffeine']
    },
    'gluten_sensitivity': {
        'title': 'Gluten Sensitivity',
        'summary': 'Avoid wheat, barley, and rye where possible. Choose rice, quinoa, millet, and gluten-aware alternatives.',
        'tags_block': ['contains_gluten'],
        'tags_prefer': ['gluten_aware']
    },
    'low_iron_absorption': {
        'title': 'Low Iron Absorption Risk',
        'summary': 'Increase iron-rich foods and pair them with vitamin C sources to support absorption.',
        'tags_block': [],
        'tags_prefer': ['iron_rich', 'vitamin_c_pair']
    },
    'vitamin_d_need': {
        'title': 'Vitamin D Support',
        'summary': 'Emphasize vitamin D-supportive foods and balanced lifestyle guidance.',
        'tags_block': [],
        'tags_prefer': ['vitamin_d_support']
    },
    'omega3_need': {
        'title': 'Omega-3 Support',
        'summary': 'Prioritize fatty fish or plant-based omega-3 sources such as chia and flax.',
        'tags_block': [],
        'tags_prefer': ['omega3_rich']
    },
    'sodium_sensitivity': {
        'title': 'Sodium Sensitivity',
        'summary': 'Prefer lower-sodium meal patterns and avoid highly processed salty items.',
        'tags_block': ['high_sodium'],
        'tags_prefer': ['low_sodium']
    },
    'insulin_resistance_risk': {
        'title': 'Glycemic Balance Needed',
        'summary': 'Favor fiber-rich carbohydrates, lean proteins, and lower refined-sugar options.',
        'tags_block': ['refined_sugar_heavy'],
        'tags_prefer': ['low_gi', 'high_protein']
    }
}

MEALS = [
    {'slot': 'Breakfast', 'name': 'Besan Chilla with Mint Yogurt', 'cuisine': 'Pakistani', 'kcal': 360, 'protein': 16, 'tags': ['breakfast','high_protein','gluten_aware','contains_dairy']},
    {'slot': 'Lunch', 'name': 'Chicken Karahi with Chapati', 'cuisine': 'Pakistani', 'kcal': 610, 'protein': 36, 'tags': ['lunch','high_protein']},
    {'slot': 'Lunch', 'name': 'Chicken Pulao (Light)', 'cuisine': 'Pakistani', 'kcal': 540, 'protein': 28, 'tags': ['lunch','high_protein']},
    {'slot': 'Dinner', 'name': 'Tandoori Chicken with Salad', 'cuisine': 'Pakistani', 'kcal': 490, 'protein': 40, 'tags': ['dinner','high_protein','low_gi']},
    {'slot': 'Snack', 'name': 'Roasted Chana Mix', 'cuisine': 'Pakistani', 'kcal': 200, 'protein': 10, 'tags': ['snack','high_protein','lactose_free','gluten_aware']},
    {'slot': 'Lunch', 'name': 'Rajma with Steamed Rice', 'cuisine': 'South Asian', 'kcal': 530, 'protein': 19, 'tags': ['lunch','vegetarian','iron_rich','low_gi']},
    {'slot': 'Dinner', 'name': 'Paneer Tikka with Mixed Greens', 'cuisine': 'South Asian', 'kcal': 480, 'protein': 24, 'tags': ['dinner','contains_dairy','high_protein','vegetarian']},
    {'slot': 'Breakfast', 'name': 'Idli with Sambar', 'cuisine': 'South Asian', 'kcal': 340, 'protein': 11, 'tags': ['breakfast','low_gi']},
    {'slot': 'Lunch', 'name': 'Salmon with Lemon Herbs', 'cuisine': 'Mediterranean', 'kcal': 560, 'protein': 34, 'tags': ['lunch','omega3_rich','vitamin_d_support','high_protein','low_sodium']},
    {'slot': 'Snack', 'name': 'Hummus with Cucumber Sticks', 'cuisine': 'Mediterranean', 'kcal': 190, 'protein': 7, 'tags': ['snack','low_gi','lactose_free','gluten_aware']},
    {'slot': 'Dinner', 'name': 'Mediterranean Lentil Bowl', 'cuisine': 'Mediterranean', 'kcal': 430, 'protein': 17, 'tags': ['dinner','vegetarian','iron_rich','low_sodium']},
    {'slot': 'Breakfast', 'name': 'Greek Yogurt Parfait', 'cuisine': 'Global', 'kcal': 320, 'protein': 18, 'tags': ['breakfast','high_protein','contains_dairy','low_caffeine']},
    {'slot': 'Breakfast', 'name': 'Oatmeal with Chia & Berries', 'cuisine': 'Global', 'kcal': 340, 'protein': 12, 'tags': ['breakfast','omega3_rich','low_gi','gluten_aware','low_caffeine']},
    {'slot': 'Breakfast', 'name': 'Egg White Omelette with Sautéed Vegetables', 'cuisine': 'Global', 'kcal': 310, 'protein': 24, 'tags': ['breakfast','high_protein','low_sodium','low_caffeine']},
    {'slot': 'Breakfast', 'name': 'Smoothie Bowl with Almond Milk', 'cuisine': 'Global', 'kcal': 330, 'protein': 10, 'tags': ['breakfast','lactose_free','vitamin_c_pair','low_caffeine']},
    {'slot': 'Breakfast', 'name': 'Avocado Toast with Egg', 'cuisine': 'Global', 'kcal': 370, 'protein': 17, 'tags': ['breakfast','high_protein']},
    {'slot': 'Lunch', 'name': 'Grilled Chicken with Brown Rice', 'cuisine': 'Global', 'kcal': 520, 'protein': 38, 'tags': ['lunch','high_protein','low_gi','low_sodium']},
    {'slot': 'Lunch', 'name': 'Quinoa Chickpea Power Bowl', 'cuisine': 'Global', 'kcal': 500, 'protein': 20, 'tags': ['lunch','vegetarian','gluten_aware','iron_rich','vitamin_c_pair']},
    {'slot': 'Dinner', 'name': 'Baked Fish with Roasted Vegetables', 'cuisine': 'Global', 'kcal': 470, 'protein': 33, 'tags': ['dinner','omega3_rich','vitamin_d_support','low_sodium']},
    {'slot': 'Dinner', 'name': 'Stuffed Bell Peppers with Turkey', 'cuisine': 'Global', 'kcal': 460, 'protein': 31, 'tags': ['dinner','high_protein','low_gi']},
    {'slot': 'Dinner', 'name': 'Grilled Tofu Stir Fry', 'cuisine': 'Global', 'kcal': 450, 'protein': 23, 'tags': ['dinner','vegetarian','lactose_free','gluten_aware','high_protein']},
    {'slot': 'Snack', 'name': 'Apple with Peanut Butter', 'cuisine': 'Global', 'kcal': 220, 'protein': 6, 'tags': ['snack','low_gi','lactose_free']},
    {'slot': 'Snack', 'name': 'Trail Mix with Pumpkin Seeds', 'cuisine': 'Global', 'kcal': 240, 'protein': 8, 'tags': ['snack','iron_rich','lactose_free']},
    {'slot': 'Snack', 'name': 'Protein Shake (Water Base)', 'cuisine': 'Global', 'kcal': 180, 'protein': 22, 'tags': ['snack','high_protein','lactose_free']},
]

NUTRITIONISTS = [
    {'id': 1, 'name': 'Dr. Hira Nadeem', 'specialty': 'Clinical Nutrition', 'experience': '8 years', 'rating': 4.9, 'reviews': 126, 'bio': 'Specializes in metabolic health, diabetes-friendly planning, and sustainable weight management.', 'fee': 'PKR 3,000', 'availability': ['Mon 6:00 PM', 'Wed 4:30 PM', 'Sat 11:00 AM']},
    {'id': 2, 'name': 'Ayesha Saeed, RDN', 'specialty': 'Sports & Performance Nutrition', 'experience': '6 years', 'rating': 4.8, 'reviews': 94, 'bio': 'Focuses on high-protein meal design, body composition goals, and habit formation for students and professionals.', 'fee': 'PKR 2,500', 'availability': ['Tue 5:00 PM', 'Thu 7:00 PM', 'Sun 12:00 PM']},
    {'id': 3, 'name': 'Usman Khalid, Dietitian', 'specialty': 'Digestive Health & Food Sensitivities', 'experience': '7 years', 'rating': 4.7, 'reviews': 78, 'bio': 'Works with users dealing with lactose, gluten, and sodium-sensitive meal planning.', 'fee': 'PKR 2,200', 'availability': ['Mon 3:00 PM', 'Fri 5:30 PM', 'Sat 2:00 PM']},
]

ALLERGY_LIBRARY = {
    'dairy': {'block': ['contains_dairy'], 'note': 'Dairy-containing meals will be excluded from recommendations.'},
    'milk': {'block': ['contains_dairy'], 'note': 'Milk-based options will be removed from the plan.'},
    'gluten': {'block': ['contains_gluten'], 'note': 'Meals containing gluten will be excluded from the plan.'},
    'wheat': {'block': ['contains_gluten'], 'note': 'Wheat-based meals will be filtered out.'},
    'caffeine': {'block': ['high_caffeine'], 'note': 'High-caffeine options will be limited or excluded.'},
    'salt': {'block': ['high_sodium'], 'note': 'High-sodium items will be restricted.'},
}

def infer_markers_from_text(text: str):
    text = text.lower()
    markers = set()
    checks = {
        'lactose_intolerance': r'lactose|dairy\\s*intoler',
        'caffeine_sensitivity': r'caffeine|coffee\\s*sensit',
        'gluten_sensitivity': r'gluten|celiac|coeliac',
        'low_iron_absorption': r'iron',
        'vitamin_d_need': r'vitamin\\s*d',
        'omega3_need': r'omega\\s*3|dha|epa',
        'sodium_sensitivity': r'sodium|salt',
        'insulin_resistance_risk': r'insulin|glucose|glycemic|glycaemic'
    }
    for key, pattern in checks.items():
        if re.search(pattern, text):
            markers.add(key)
    return list(markers)


def build_targets(goal: str):
    if goal == 'weight_loss':
        return {'Calories': '1,700–1,900 kcal', 'Protein': '100–130 g', 'Carbs': '40–45%', 'Fat': '25–30%'}
    if goal == 'muscle_gain':
        return {'Calories': '2,200–2,500 kcal', 'Protein': '130–160 g', 'Carbs': '45–50%', 'Fat': '25–30%'}
    return {'Calories': '1,900–2,200 kcal', 'Protein': '90–120 g', 'Carbs': '45–50%', 'Fat': '25–30%'}


def analyze_profile(data, uploaded_text=''):
    selected = set(data.get('markers', []))
    selected.update(infer_markers_from_text(uploaded_text))
    insights = []
    prefer = []
    block = []
    for key in selected:
        rule = GENETIC_RULES.get(key)
        if not rule:
            continue
        insights.append({'title': rule['title'], 'summary': rule['summary']})
        prefer.extend(rule['tags_prefer'])
        block.extend(rule['tags_block'])
    allergies = [a.strip().lower() for a in (data.get('allergies') or '').split(',') if a.strip()]
    allergy_notes = []
    for allergy in allergies:
        if allergy in ALLERGY_LIBRARY:
            block.extend(ALLERGY_LIBRARY[allergy]['block'])
            allergy_notes.append(ALLERGY_LIBRARY[allergy]['note'])
    score = min(97, 72 + len(insights) * 5 + len(allergy_notes) * 2)
    return {
        'name': data.get('name', 'User'),
        'goal': data.get('goal', 'maintenance'),
        'diet': data.get('diet', 'balanced'),
        'cuisine': data.get('cuisine', 'Pakistani'),
        'insights': insights or [{'title': 'Personal Baseline', 'summary': 'No explicit indicator was selected, so the planner will generate a balanced recommendation using goals, preferences, and restrictions.'}],
        'targets': build_targets(data.get('goal', 'maintenance')),
        'prefer_tags': prefer,
        'block_tags': block,
        'personalization_score': score,
        'allergies': allergies,
        'allergy_notes': allergy_notes,
    }


def meal_allowed(meal, profile):
    tags = set(meal['tags'])
    for bad in profile.get('block_tags', []):
        if bad in tags:
            return False
    diet = profile.get('diet', 'balanced')
    if diet == 'vegetarian' and meal['slot'] != 'Snack' and 'vegetarian' not in tags:
        return False
    if diet == 'high_protein' and meal['slot'] in ['Lunch', 'Dinner'] and 'high_protein' not in tags:
        return False
    return True


def meal_score(meal, profile):
    score = 0
    tags = set(meal['tags'])
    for wanted in profile.get('prefer_tags', []):
        if wanted in tags:
            score += 3
    if profile.get('cuisine') and meal['cuisine'].lower() == profile['cuisine'].lower():
        score += 3
    if profile.get('goal') == 'weight_loss' and 'low_gi' in tags:
        score += 2
    if profile.get('goal') == 'muscle_gain' and 'high_protein' in tags:
        score += 2
    return score


def generate_plan(profile):
    plan = []
    slots = ['Breakfast', 'Lunch', 'Snack', 'Dinner']
    used = set()
    for day in range(1, 4):
        day_plan = []
        total_kcal = 0
        total_protein = 0
        for slot in slots:
            candidates = [m for m in MEALS if m['slot'] == slot and meal_allowed(m, profile)]
            candidates.sort(key=lambda m: (meal_score(m, profile), m['protein']), reverse=True)
            pick = None
            for c in candidates:
                if c['name'] not in used:
                    pick = c
                    break
            pick = pick or (candidates[0] if candidates else None)
            if pick:
                used.add(pick['name'])
                total_kcal += pick['kcal']
                total_protein += pick['protein']
                day_plan.append(pick)
        plan.append({'day': f'Day {day}', 'total_kcal': total_kcal, 'total_protein': total_protein, 'meals': day_plan})
    return plan


def evaluate_food_log(log_items, goal='maintenance'):
    catalog = {m['name'].lower(): m for m in MEALS}
    totals = {'kcal': 0, 'protein': 0, 'found': [], 'missing': []}
    for item in log_items:
        name = item.strip().lower()
        if not name:
            continue
        meal = catalog.get(name)
        if meal:
            totals['kcal'] += meal['kcal']
            totals['protein'] += meal['protein']
            totals['found'].append(meal['name'])
        else:
            totals['missing'].append(item.strip())
    target_kcal = 1800 if goal == 'weight_loss' else 2400 if goal == 'muscle_gain' else 2100
    target_protein = 115 if goal == 'weight_loss' else 145 if goal == 'muscle_gain' else 100
    progress = {
        'kcal_pct': min(100, round((totals['kcal'] / target_kcal) * 100)) if target_kcal else 0,
        'protein_pct': min(100, round((totals['protein'] / target_protein) * 100)) if target_protein else 0,
        'target_kcal': target_kcal,
        'target_protein': target_protein,
    }
    return {'totals': totals, 'progress': progress}


def risk_summary(profile, progress=None):
    insights = []
    if any(i.get('title') == 'Glycemic Balance Needed' for i in profile.get('insights', [])):
        insights.append({'risk': 'Glycemic Variability', 'level': 'Moderate', 'advice': 'Maintain balanced carbohydrates, avoid refined sugar spikes, and combine carbohydrates with protein and fiber.'})
    if any(i.get('title') == 'Sodium Sensitivity' for i in profile.get('insights', [])):
        insights.append({'risk': 'Excess Sodium Intake', 'level': 'Moderate', 'advice': 'Favor lower-sodium options and reduce heavily processed meals.'})
    if any(i.get('title') == 'Low Iron Absorption Risk' for i in profile.get('insights', [])):
        insights.append({'risk': 'Iron Intake Gap', 'level': 'Mild', 'advice': 'Use iron-rich meals and pair them with vitamin C sources.'})
    if not insights:
        insights.append({'risk': 'General Wellness', 'level': 'Low', 'advice': 'Stay consistent with your selected meal pattern and hydration routine.'})
    if progress and progress['progress']['protein_pct'] < 60:
        insights.append({'risk': 'Protein Intake Gap', 'level': 'Moderate', 'advice': 'Add a protein-forward snack or lean protein source to support your goal.'})
    return insights[:4]

@app.route('/')
def home():
    return render_template('landing.html')

@app.route('/app')
def app_home():
    return render_template('app.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.post('/api/genetic/analyze')
def genetic_analyze():
    form = request.form if request.form else request.json or {}
    markers = request.form.getlist('markers') if request.form else (form.get('markers', []) or [])
    data = {
        'name': form.get('name', 'User'),
        'goal': form.get('goal', 'maintenance'),
        'diet': form.get('diet', 'balanced'),
        'cuisine': form.get('cuisine', 'Pakistani'),
        'allergies': form.get('allergies', ''),
        'markers': markers,
    }
    uploaded_text = ''
    if 'geneticFile' in request.files:
        f = request.files['geneticFile']
        if f and f.filename:
            filename = secure_filename(f.filename)
            path = Path(app.config['UPLOAD_FOLDER']) / filename
            f.save(path)
            try:
                uploaded_text = path.read_text(encoding='utf-8', errors='ignore')[:15000]
            except Exception:
                uploaded_text = ''
    profile = analyze_profile(data, uploaded_text)
    return jsonify(profile)

@app.post('/api/meal/generate')
def meal_generate():
    profile = request.get_json(force=True)
    plan = generate_plan(profile)
    return jsonify({'profile': profile, 'plan': plan, 'recommendation_note': 'Meal suggestions are generated from profile, restrictions, and cuisine preference for academic presentation.'})

@app.post('/api/goal/progress')
def goal_progress():
    data = request.get_json(force=True)
    goal = data.get('goal', 'maintenance')
    log_items = data.get('foods', [])
    return jsonify(evaluate_food_log(log_items, goal))

@app.post('/api/allergy/check')
def allergy_check():
    data = request.get_json(force=True)
    allergies = [a.strip().lower() for a in (data.get('allergies') or '').split(',') if a.strip()]
    meal_name = (data.get('meal_name') or '').strip().lower()
    catalog = {m['name'].lower(): m for m in MEALS}
    meal = catalog.get(meal_name)
    if not meal:
        return jsonify({'status': 'unknown', 'message': 'Meal not found in the prototype library. Try one generated by the planner.'})
    blocked, notes = [], []
    tags = set(meal['tags'])
    for allergy in allergies:
        rule = ALLERGY_LIBRARY.get(allergy)
        if rule and any(tag in tags for tag in rule['block']):
            blocked.append(allergy)
            notes.append(rule['note'])
    if blocked:
        return jsonify({'status': 'blocked', 'message': f'Warning: {meal["name"]} conflicts with: {", ".join(blocked)}', 'notes': notes, 'meal': meal})
    return jsonify({'status': 'safe', 'message': f'{meal["name"]} appears compatible with the entered restrictions in this prototype.', 'meal': meal})

@app.post('/api/dashboard/summary')
def dashboard_summary():
    data = request.get_json(force=True)
    profile = data.get('profile', {})
    foods = data.get('foods', [])
    progress = evaluate_food_log(foods, profile.get('goal', 'maintenance'))
    risks = risk_summary(profile, progress)
    return jsonify({
        'daily_kcal': progress['totals']['kcal'],
        'daily_protein': progress['totals']['protein'],
        'goal_progress': progress['progress'],
        'risk_cards': risks,
        'adherence_score': min(100, round((progress['progress']['kcal_pct'] + progress['progress']['protein_pct']) / 2))
    })

@app.get('/api/nutritionists')
def nutritionists():
    return jsonify({'nutritionists': NUTRITIONISTS})

@app.post('/api/nutritionists/book')
def nutritionist_booking():
    data = request.get_json(force=True)
    name = data.get('name', 'User')
    nutritionist_id = int(data.get('nutritionist_id', 0))
    slot = data.get('slot', '')
    nutritionist = next((n for n in NUTRITIONISTS if n['id'] == nutritionist_id), None)
    if not nutritionist:
        return jsonify({'success': False, 'message': 'Nutritionist not found.'}), 404
    return jsonify({'success': True, 'message': f'Consultation request placed for {name} with {nutritionist["name"]} at {slot}.', 'nutritionist': nutritionist})

if __name__ == '__main__':
    app.run(debug=True)
