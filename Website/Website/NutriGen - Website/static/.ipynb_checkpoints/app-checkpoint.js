const tabs = document.querySelectorAll('.tab-btn');
const panes = document.querySelectorAll('.tab-pane');
if (tabs.length) {
  tabs.forEach(btn => btn.addEventListener('click', () => activateTab(btn.dataset.tab)));
}
function activateTab(tab) {
  tabs.forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
  panes.forEach(p => p.classList.toggle('active', p.id === `tab-${tab}`));
}

const form = document.getElementById('geneticForm');
const sampleBtn = document.getElementById('sampleBtn');
const geneticResults = document.getElementById('geneticResults');
const mealPlanWrap = document.getElementById('mealPlanWrap');
const goalResults = document.getElementById('goalResults');
const allergyResults = document.getElementById('allergyResults');
const dashboardWrap = document.getElementById('dashboardWrap');
const foodLogInput = document.getElementById('foodLogInput');
const allergyInput = document.getElementById('allergyInput');
const allergyMealInput = document.getElementById('allergyMealInput');
const goalSummaryText = document.getElementById('goalSummaryText');
const nutritionistGrid = document.getElementById('nutritionistGrid');
const nutritionistSelect = document.getElementById('nutritionistSelect');
const slotSelect = document.getElementById('slotSelect');
const bookingName = document.getElementById('bookingName');
const bookingResult = document.getElementById('bookingResult');

let currentProfile = null;
let currentGoalProgress = null;
let nutritionists = [];
let currentMealPlan = [];
let calorieChartInstance = null;
let proteinChartInstance = null;

if (sampleBtn) {
  sampleBtn.addEventListener('click', () => {
    form.name.value = 'NutriGen Demo User';
    form.goal.value = 'weight_loss';
    form.diet.value = 'high_protein';
    form.cuisine.value = 'Pakistani';
    form.allergies.value = 'dairy';
    document.querySelectorAll('input[name="markers"]').forEach(el => el.checked = false);
    ['insulin_resistance_risk', 'low_iron_absorption', 'lactose_intolerance'].forEach(key => {
      const box = document.querySelector(`input[name="markers"][value="${key}"]`);
      if (box) box.checked = true;
    });
  });
}

if (form) {
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const fd = new FormData(form);
    const res = await fetch('/api/genetic/analyze', { method: 'POST', body: fd });
    currentProfile = await res.json();
    renderGeneticResults(currentProfile);
    if (goalSummaryText) goalSummaryText.textContent = `${niceGoal(currentProfile.goal)} • ${niceDiet(currentProfile.diet)} • ${currentProfile.cuisine} preference`;
    if (allergyInput) allergyInput.value = (currentProfile.allergies || []).join(', ');
    activateTab('meal');
  });
}

function renderGeneticResults(profile) {
  if (!geneticResults) return;
  geneticResults.classList.remove('hidden');
  const insightCards = profile.insights.map(item => `<article class="card"><h4>${item.title}</h4><p class="muted">${item.summary}</p></article>`).join('');
  const targetCards = Object.entries(profile.targets).map(([k,v]) => `<div class="card target-item"><span class="muted">${k}</span><strong>${v}</strong></div>`).join('');
  const allergyNotes = (profile.allergy_notes || []).length ? `<div class="card"><h4>Restriction rules activated</h4><p class="muted">${profile.allergy_notes.join(' ')}</p></div>` : '';
  geneticResults.innerHTML = `<div class="result-grid">${insightCards}${allergyNotes}</div><div class="targets-grid" style="margin-top:14px;">${targetCards}</div>`;
}

const generatePlanBtn = document.getElementById('generatePlanBtn');
if (generatePlanBtn) {
  generatePlanBtn.addEventListener('click', async () => {
    if (!currentProfile) { alert('Please analyze a profile first.'); activateTab('genetic'); return; }
    const res = await fetch('/api/meal/generate', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(currentProfile) });
    const data = await res.json();
    currentMealPlan = data.plan || [];
    renderMealPlan(data.plan, data.recommendation_note);
  });
}

function renderMealPlan(plan, note) {
  if (!mealPlanWrap) return;
  const html = plan.map(day => `<article class="day-card"><div class="day-head"><h4>${day.day}</h4><span class="muted">${day.total_kcal} kcal • ${day.total_protein} g protein</span></div><div class="day-grid">${day.meals.map(meal => `<div class="card"><h5>${meal.slot}: ${meal.name}</h5><p class="muted">${meal.cuisine} cuisine</p><div class="meal-meta">${meal.kcal} kcal • ${meal.protein} g protein • ${meal.tags.slice(0,4).join(' • ')}</div></div>`).join('')}</div></article>`).join('');
  mealPlanWrap.innerHTML = html + `<div class="card" style="margin-top:14px;"><strong>Planning note</strong><p class="muted">${note}</p></div>`;
}

const exportPdfBtn = document.getElementById('exportPdfBtn');
if (exportPdfBtn) {
  exportPdfBtn.addEventListener('click', () => {
    if (!currentMealPlan || currentMealPlan.length === 0) {
      alert('Please generate a meal plan first.');
      return;
    }
    exportMealPlanPDF();
  });
}

function exportMealPlanPDF() {
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF();
  let y = 20;
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(20);
  doc.text('NutriGen Personalized Meal Plan', 14, y);
  y += 10;
  doc.setFont('helvetica', 'normal');
  doc.setFontSize(11);
  const userName = currentProfile?.name || 'User';
  const goal = currentProfile?.goal || 'Not specified';
  const cuisine = currentProfile?.cuisine || 'Not specified';
  const diet = currentProfile?.diet || 'Not specified';
  doc.text(`Name: ${userName}`, 14, y); y += 7;
  doc.text(`Goal: ${goal}`, 14, y); y += 7;
  doc.text(`Diet Preference: ${diet}`, 14, y); y += 7;
  doc.text(`Preferred Cuisine: ${cuisine}`, 14, y); y += 10;
  doc.setFont('helvetica', 'italic');
  doc.text('Generated through the NutriGen academic prototype.', 14, y); y += 10;

  currentMealPlan.forEach((dayObj) => {
    if (y > 250) { doc.addPage(); y = 20; }
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(14);
    doc.text(`${dayObj.day}`, 14, y); y += 8;
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(11);
    doc.text(`Total Calories: ${dayObj.total_kcal} kcal`, 14, y); y += 6;
    doc.text(`Total Protein: ${dayObj.total_protein} g`, 14, y); y += 8;
    dayObj.meals.forEach(meal => {
      if (y > 270) { doc.addPage(); y = 20; }
      doc.setFont('helvetica', 'bold');
      doc.text(`${meal.slot}: ${meal.name}`, 16, y); y += 6;
      doc.setFont('helvetica', 'normal');
      doc.text(`Cuisine: ${meal.cuisine}`, 18, y); y += 5;
      doc.text(`Calories: ${meal.kcal} kcal | Protein: ${meal.protein} g`, 18, y); y += 5;
      doc.text(`Tags: ${meal.tags.join(', ')}`, 18, y); y += 8;
    });
    y += 4;
  });
  doc.setFont('helvetica', 'italic');
  doc.setFontSize(10);
  doc.text('Disclaimer: This meal plan is generated for academic demonstration purposes and does not replace professional medical advice.', 14, 285);
  doc.save('NutriGen_Meal_Plan.pdf');
}

const trackGoalsBtn = document.getElementById('trackGoalsBtn');
if (trackGoalsBtn) {
  trackGoalsBtn.addEventListener('click', async () => {
    if (!currentProfile) { alert('Please analyze a profile first.'); activateTab('genetic'); return; }
    const foods = foodLogInput.value.split('\n').map(v => v.trim()).filter(Boolean);
    const res = await fetch('/api/goal/progress', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ goal: currentProfile.goal, foods }) });
    currentGoalProgress = await res.json();
    renderGoalProgress(currentGoalProgress);
    activateTab('dashboard');
  });
}

function renderGoalProgress(data) {
  if (!goalResults) return;
  const { totals, progress } = data;
  goalResults.innerHTML = `<div class="progress-wrap"><div class="card"><h4>Calories progress</h4><div class="dashboard-stat">${totals.kcal} / ${progress.target_kcal}</div><div class="progress-bar"><div style="width:${progress.kcal_pct}%"></div></div><p class="muted">${progress.kcal_pct}% of daily calorie target</p></div><div class="card"><h4>Protein progress</h4><div class="dashboard-stat">${totals.protein}g / ${progress.target_protein}g</div><div class="progress-bar"><div style="width:${progress.protein_pct}%"></div></div><p class="muted">${progress.protein_pct}% of daily protein target</p></div></div><div class="card" style="margin-top:14px;"><h4>Logged foods</h4><p class="muted">Matched: ${totals.found.join(', ') || 'None'}</p><p class="muted">Not found in library: ${totals.missing.join(', ') || 'None'}</p></div>`;
}

const allergyCheckBtn = document.getElementById('allergyCheckBtn');
if (allergyCheckBtn) {
  allergyCheckBtn.addEventListener('click', async () => {
    const allergies = allergyInput.value;
    const meal_name = allergyMealInput.value;
    const res = await fetch('/api/allergy/check', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ allergies, meal_name }) });
    const data = await res.json();
    renderAllergyResult(data);
  });
}

function renderAllergyResult(data) {
  if (!allergyResults) return;
  const cls = data.status === 'blocked' ? 'status-blocked' : 'status-safe';
  allergyResults.innerHTML = `<div class="card"><h4 class="${cls}">${data.status === 'blocked' ? 'Restriction conflict detected' : data.status === 'safe' ? 'Meal appears compatible' : 'Meal not recognized'}</h4><p class="muted">${data.message}</p>${(data.notes || []).length ? `<p class="muted">${data.notes.join(' ')}</p>` : ''}</div>`;
}

const dashboardBtn = document.getElementById('dashboardBtn');
if (dashboardBtn) {
  dashboardBtn.addEventListener('click', async () => {
    if (!currentProfile) { alert('Please analyze a profile first.'); activateTab('genetic'); return; }
    const foods = foodLogInput.value.split('\n').map(v => v.trim()).filter(Boolean);
    const res = await fetch('/api/dashboard/summary', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ profile: currentProfile, foods }) });
    const data = await res.json();
    renderDashboard(data);
  });
}

function renderDashboard(data) {
  if (!dashboardWrap) return;
  const risks = data.risk_cards.map(card => `<div class="dashboard-card"><h4>${card.risk}</h4><div class="risk-chip">${card.level}</div><p class="muted">${card.advice}</p></div>`).join('');
  dashboardWrap.innerHTML = `<div class="dashboard-card"><h4>Adherence Score</h4><div class="dashboard-stat">${data.adherence_score}%</div><p class="muted">Overall alignment with daily nutrition targets.</p></div><div class="dashboard-card"><h4>Daily Intake</h4><div class="dashboard-stat">${data.daily_kcal} kcal</div><p class="muted">Protein consumed: ${data.daily_protein} g</p></div>${risks}`;

  const calorieCanvas = document.getElementById('calorieChart');
  const proteinCanvas = document.getElementById('proteinChart');
  if (calorieChartInstance) calorieChartInstance.destroy();
  if (proteinChartInstance) proteinChartInstance.destroy();

  calorieChartInstance = new Chart(calorieCanvas.getContext('2d'), {
    type: 'doughnut',
    data: {
      labels: ['Consumed', 'Remaining'],
      datasets: [{
        data: [data.daily_kcal, Math.max(0, data.goal_progress.target_kcal - data.daily_kcal)],
        backgroundColor: ['#4f8cff', '#1b243b'],
        borderWidth: 0
      }]
    },
    options: { plugins: { legend: { display: false } } }
  });

  proteinChartInstance = new Chart(proteinCanvas.getContext('2d'), {
    type: 'doughnut',
    data: {
      labels: ['Consumed', 'Remaining'],
      datasets: [{
        data: [data.daily_protein, Math.max(0, data.goal_progress.target_protein - data.daily_protein)],
        backgroundColor: ['#1dd1a1', '#1b243b'],
        borderWidth: 0
      }]
    },
    options: { plugins: { legend: { display: false } } }
  });
}

async function loadNutritionists() {
  if (!nutritionistGrid || !nutritionistSelect || !slotSelect) return;
  const res = await fetch('/api/nutritionists');
  const data = await res.json();
  nutritionists = data.nutritionists || [];
  nutritionistGrid.innerHTML = nutritionists.map(n => `<article class="nutritionist-card"><h4>${n.name}</h4><p class="muted">${n.specialty} • ${n.experience}</p><div class="rating">★ ${n.rating} • ${n.reviews} reviews</div><p class="muted" style="margin-top:10px;">${n.bio}</p><p class="muted">Consultation fee: ${n.fee}</p></article>`).join('');
  nutritionistSelect.innerHTML = nutritionists.map(n => `<option value="${n.id}">${n.name} — ${n.specialty}</option>`).join('');
  updateSlots();
}

function updateSlots() {
  if (!nutritionistSelect || !slotSelect) return;
  const selected = nutritionists.find(n => String(n.id) === String(nutritionistSelect.value));
  slotSelect.innerHTML = (selected?.availability || []).map(slot => `<option value="${slot}">${slot}</option>`).join('');
}
if (nutritionistSelect) nutritionistSelect.addEventListener('change', updateSlots);

const bookNutritionistBtn = document.getElementById('bookNutritionistBtn');
if (bookNutritionistBtn) {
  bookNutritionistBtn.addEventListener('click', async () => {
    const payload = { name: bookingName.value || 'User', nutritionist_id: Number(nutritionistSelect.value), slot: slotSelect.value };
    const res = await fetch('/api/nutritionists/book', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
    const data = await res.json();
    bookingResult.innerHTML = `<div class="card"><h4>${data.success ? 'Request submitted' : 'Unable to submit request'}</h4><p class="muted">${data.message}</p></div>`;
  });
}

function niceGoal(goal){ if(goal==='weight_loss') return 'Weight reduction'; if(goal==='muscle_gain') return 'Lean mass gain'; return 'Health maintenance'; }
function niceDiet(diet){ if(diet==='high_protein') return 'High protein'; if(diet==='vegetarian') return 'Vegetarian'; return 'Balanced'; }
loadNutritionists();
