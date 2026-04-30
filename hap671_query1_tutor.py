import streamlit as st
import json
import urllib.request

st.set_page_config(
    page_title="HAP671 Query 1 Tutor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');
* { font-family: 'Inter', sans-serif; }
.stApp { background: #212121; color: #ececec; }
header[data-testid="stHeader"] { background: transparent; }
.chat-wrap { max-width: 860px; margin: 0 auto; padding: 0 1rem 160px 1rem; }
.msg-ai   { display:flex; justify-content:flex-start;  margin:12px 0; gap:10px; align-items:flex-start; }
.msg-user { display:flex; justify-content:flex-end;    margin:12px 0; gap:10px; align-items:flex-start; }
.msg-ai .bubble { background:#2a2a2a; color:#ececec; padding:14px 18px; border-radius:18px 18px 18px 4px; max-width:92%; font-size:0.93rem; line-height:1.88; border:1px solid #3a3a3a; white-space:pre-wrap; }
.msg-user .bubble { background:#2f2f2f; color:#ececec; padding:12px 16px; border-radius:18px 18px 4px 18px; max-width:80%; font-size:0.93rem; line-height:1.6; white-space:pre-wrap; }
.msg-ai .av { width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#ab68ff,#7c3aed);display:flex;align-items:center;justify-content:center;font-size:1rem;flex-shrink:0;margin-top:2px; }
.msg-user .av { width:34px;height:34px;border-radius:50%;background:#19c37d;display:flex;align-items:center;justify-content:center;font-size:0.75rem;font-weight:700;color:white;flex-shrink:0;margin-top:2px; }
.box-green  { background:#052e16;border-left:4px solid #4ade80;border-radius:0 8px 8px 0;padding:12px 16px;margin:8px 0;color:#bbf7d0; }
.box-yellow { background:#1c1600;border-left:4px solid #fbbf24;border-radius:0 8px 8px 0;padding:12px 16px;margin:8px 0;color:#fef08a; }
.box-red    { background:#1f0a0a;border-left:4px solid #f87171;border-radius:0 8px 8px 0;padding:12px 16px;margin:8px 0;color:#fca5a5; }
.box-blue   { background:#0f1f2e;border-left:4px solid #38bdf8;border-radius:0 8px 8px 0;padding:12px 16px;margin:8px 0;color:#bae6fd; }
.box-purple { background:#1a1a2e;border-left:4px solid #818cf8;border-radius:0 8px 8px 0;padding:12px 16px;margin:8px 0;color:#c7d2fe; }
.tag-sql  { background:#f59e0b22;color:#fde68a;border:1px solid #f59e0b;border-radius:12px;padding:2px 10px;font-size:0.78rem;font-weight:600;margin-right:4px; }
.tag-concept { background:#ec489933;color:#f9a8d4;border:1px solid #ec4899;border-radius:12px;padding:2px 10px;font-size:0.78rem;font-weight:600;margin-right:4px; }
.tag-q    { background:#7c3aed33;color:#c4b5fd;border:1px solid #7c3aed;border-radius:12px;padding:2px 10px;font-size:0.78rem;font-weight:600;margin-right:4px; }
.ai-badge { background:#7c3aed33;color:#c4b5fd;border:1px solid #7c3aed;border-radius:8px;padding:1px 7px;font-size:0.7rem;font-weight:600;margin-left:5px; }
.progress-bar-wrap { position:fixed;top:0;left:0;right:0;height:3px;z-index:9999;background:#333; }
.progress-bar-fill { height:100%;background:linear-gradient(90deg,#7c3aed,#19c37d);transition:width 0.5s; }
.top-bar { position:sticky;top:0;background:#212121;border-bottom:1px solid #333;padding:10px 0 8px;margin-bottom:6px;z-index:100; }
.top-bar h2 { text-align:center;font-size:0.9rem;font-weight:500;color:#aaa;margin:0; }
.stButton > button { background:#2a2a2a!important;color:#ececec!important;border:1px solid #444!important;border-radius:20px!important;font-size:0.82rem!important;padding:5px 14px!important;transition:all 0.15s!important; }
.stButton > button:hover { background:#3a3a3a!important;border-color:#7c3aed!important; }
</style>
""", unsafe_allow_html=True)

# ── API key ────────────────────────────────────────────────────
def get_api_key():
    try: return st.secrets["ANTHROPIC_API_KEY"]
    except: return st.session_state.get("api_key", "")

with st.sidebar:
    st.markdown("### 🔑 API Key")
    k = st.text_input("Anthropic API Key", value=st.session_state.get("api_key",""),
                      type="password", placeholder="sk-ant-...", label_visibility="collapsed")
    if k: st.session_state["api_key"] = k; st.success("✅ Key saved")
    api_key = get_api_key()
    if api_key: st.markdown("<span style='color:#4ade80;font-size:0.82rem'>🤖 AI grading active</span>", unsafe_allow_html=True)
    else:       st.markdown("<span style='color:#fbbf24;font-size:0.82rem'>⚠️ No key — fallback grading</span>", unsafe_allow_html=True)
    st.markdown("---")
    g = st.session_state.get("grades", {})
    st.markdown(f"**Score:** {sum(1 for v in g.values() if v=='correct')} ✅  {sum(1 for v in g.values() if v=='partial')} ⚠️")
    st.caption("📚 HAP 671 — Query 1 Assignment\nUsing dbo.clean table")

# ═══════════════════════════════════════════════════════════════
# TASKS  — 10 queries from the assignment
# ═══════════════════════════════════════════════════════════════
TASKS = [

  {
    "id":"q1","qnum":"Query 1","title":"Total Unique Patients","icon":"👥",
    "type":"code_sql",
    "intro":"""<strong>HAP 671 — Query 1 Assignment</strong>

<div class='box-purple'>
We are working with <strong>dbo.clean</strong> — the fully cleaned clinical dataset from the previous assignment.

Key columns:
• <strong>id</strong> — patient identifier
• <strong>icd9</strong> — diagnosis code
• <strong>AgeAtDx</strong> — age at diagnosis
• <strong>minagefirstdm</strong> — age at first diabetes diagnosis
• <strong>minagedeath</strong> — age at death (NULL if alive)

Note: One patient (id) can have MANY rows — one per diagnosis.
</div>
<span class='tag-sql'>🗄️ SQL</span>""",
    "question":"Write SQL to count the total number of UNIQUE patients in dbo.clean.\n\nThe expected answer is 829,629. Explain why you use DISTINCT here.",
    "answer_guidance":"SELECT COUNT(DISTINCT(id)) AS pat_count FROM dbo.clean; -- returns 829,629\n\nWhy DISTINCT: each patient has multiple rows (one per diagnosis). Without DISTINCT, COUNT(id) would count all 14 million rows. DISTINCT ensures we count each unique patient ID only once regardless of how many diagnoses they have.",
    "hint":"One patient can appear many times in dbo.clean — once per diagnosis. COUNT(id) without DISTINCT would give 14 million. What keyword ensures you count each patient only once?",
  },

  {
    "id":"q2","qnum":"Query 2","title":"Total Unique Diagnoses","icon":"🏥",
    "type":"code_sql",
    "intro":"""<div class='box-purple'>
Similar to Query 1 — but now we want the number of unique diagnosis codes (icd9), not unique patients.
Each icd9 code represents a distinct medical diagnosis.
</div>
<span class='tag-sql'>🗄️ SQL</span>""",
    "question":"Write SQL to count the total number of unique ICD9 diagnosis codes in dbo.clean.\n\nThe expected answer is 10,761. Why use COUNT(DISTINCT icd9) instead of COUNT(icd9)?",
    "answer_guidance":"SELECT COUNT(DISTINCT(icd9)) AS diag_count FROM dbo.clean; -- returns 10,761\n\nWhy DISTINCT: The same icd9 code appears for many patients. We want unique codes, not total occurrences. COUNT(icd9) would return 14 million rows. COUNT(DISTINCT icd9) returns 10,761 unique diagnosis types.",
    "hint":"The same diagnosis code (e.g., I401.9) appears for hundreds of thousands of patients. COUNT(icd9) counts all rows. What keyword makes it count each code only once?",
  },

  {
    "id":"q3","qnum":"Query 3","title":"Average & Std Dev of Age","icon":"📐",
    "type":"mixed",
    "intro":"""<div class='box-purple'>
Descriptive statistics for three age variables:
• <strong>AgeAtDx</strong> — age at diagnosis
• <strong>minagefirstdm</strong> — age at first diabetes diagnosis
• <strong>minagedeath</strong> — age at death

All three are stored as text — must cast to FLOAT before computing statistics.
</div>
<span class='tag-sql'>🗄️ SQL</span> + <span class='tag-concept'>💬 Explanation</span>""",
    "question":"(1) Write SQL to calculate AVG and STDEV for AgeAtDx, minagefirstdm, and minagedeath in a SINGLE query.\n(2) Why must you use TRY_CAST(column AS FLOAT) instead of just using the column directly?\n(3) From the results: AvgAgeDx≈62.0, AvgMinage_first≈61.6, Avgminagedeath≈71.4. What does this tell you clinically?",
    "answer_guidance":"SELECT AVG(TRY_CAST(ageatdx AS FLOAT)) AS AvgAgeDx, STDEV(TRY_CAST(ageatdx AS FLOAT)) AS stdAgeDx, AVG(TRY_CAST(minagefirstdm AS FLOAT)) AS AvgMinage_first, STDEV(TRY_CAST(minagefirstdm AS FLOAT)) AS stdMinage_first, AVG(TRY_CAST(minagedeath AS FLOAT)) AS Avgminagedeath, STDEV(TRY_CAST(minagedeath AS FLOAT)) AS stdminagedeath FROM clean;\n\nTRY_CAST needed: columns are text — direct AVG on text throws an error. TRY_CAST safely converts to float and returns NULL for non-numeric values (like 'NULL' text strings) instead of crashing.\n\nClinical interpretation: average diagnosis age ~62, average diabetes onset ~61.6 (very close to diagnosis), average death age ~71.4. Patients are diagnosed later in life and die about 9 years after first diagnosis.",
    "hint":"All three columns are text (varchar) not numeric. SQL cannot AVG a text column directly. TRY_CAST(ageatdx AS FLOAT) converts to a number. Why TRY_CAST and not CAST? Because if any value is non-numeric (e.g., the string 'NULL'), TRY_CAST returns NULL (ignored in AVG) while CAST throws an error.",
  },

  {
    "id":"q4","qnum":"Query 4","title":"Diagnosis Frequencies — Most Common","icon":"📊",
    "type":"code_sql",
    "intro":"""<div class='box-purple'>
We want to know: how many patients have each diagnosis code, and which diagnosis is most common?

This is a simple aggregation: GROUP BY icd9, COUNT rows per group, ORDER to find the most frequent.
</div>
<span class='tag-sql'>🗄️ SQL</span>""",
    "question":"Write SQL to find the frequency of each ICD9 diagnosis code, ordered from most to least frequent.\n\nFrom the results: I401.9 is the most common (706,055 patients). What does this tell you about the dataset?",
    "answer_guidance":"SELECT icd9, COUNT(*) AS Freq_count FROM clean GROUP BY icd9 ORDER BY Freq_count DESC;\n\nI401.9 = Essential hypertension (unspecified). It being the most common diagnosis in a dataset of 14 million records confirms this is a cardiovascular/chronic disease dataset. The top diagnoses are all cardiovascular conditions (I272.4, I305.1, I530.81 etc.). ORDER BY DESC shows most frequent first.",
    "hint":"GROUP BY icd9 puts all rows with the same diagnosis code together. COUNT(*) counts how many rows are in each group (= how many patients had that diagnosis). ORDER BY Freq_count DESC puts the highest count first.",
  },

  {
    "id":"q5","qnum":"Query 5","title":"Alive vs Dead Patients","icon":"❤️",
    "type":"mixed",
    "intro":"""<div class='box-purple'>
Alive patients: minagedeath IS NULL (no death recorded)
Dead patients: minagedeath IS NOT NULL (death age recorded)

We count them using CASE WHEN inside COUNT().
Results: 10,215,005 alive rows, 3,902,745 dead rows.
</div>
<span class='tag-sql'>🗄️ SQL</span> + <span class='tag-concept'>💬 Explanation</span>""",
    "question":"(1) Write SQL to count alive patients (minagedeath is NULL) and dead patients (minagedeath is NOT NULL) in a SINGLE SELECT statement.\n\n(2) The student used COUNT(CASE WHEN ... THEN 1 END) and COUNT(CASE WHEN ... THEN 0 END). Is there a subtle issue with using THEN 0 for the dead patients? What does COUNT count?",
    "answer_guidance":"SELECT COUNT(CASE WHEN TRY_CAST(minagedeath AS FLOAT) IS NULL THEN 1 END) AS alivepatients, COUNT(CASE WHEN TRY_CAST(minagedeath AS FLOAT) IS NOT NULL THEN 0 END) AS deathpatients FROM clean;\n\nSubtle issue with THEN 0: COUNT counts NON-NULL values. CASE WHEN...THEN 0 returns 0 (which is not NULL) so COUNT still counts it. CASE WHEN...THEN 1 also returns non-NULL. Both work numerically but THEN 1 is cleaner — THEN 0 works only because COUNT counts any non-NULL value, not just 1. A cleaner alternative: SUM(CASE WHEN... THEN 1 ELSE 0 END).",
    "hint":"COUNT counts NON-NULL values in a column. CASE WHEN condition THEN 1 END returns 1 when true and NULL when false. COUNT only counts the 1s (not the NULLs). So what happens if you write THEN 0 instead of THEN 1? Does COUNT treat 0 differently from 1?",
  },

  {
    "id":"q6","qnum":"Query 6","title":"Alive vs Dead Per ICD9 Code","icon":"📋",
    "type":"code_sql",
    "intro":"""<div class='box-purple'>
Same logic as Query 5 — but now broken down by each diagnosis code.
This tells us: for each disease, how many patients are alive vs dead?

Add GROUP BY icd9 to the Query 5 logic.
</div>
<span class='tag-sql'>🗄️ SQL</span>""",
    "question":"Write SQL to calculate the number of alive and dead patients FOR EACH ICD9 diagnosis code.\n\nWhat additional clause do you need compared to Query 5, and what does it do to the results?",
    "answer_guidance":"SELECT icd9, COUNT(CASE WHEN TRY_CAST(minagedeath AS FLOAT) IS NULL THEN 1 END) AS alivepatients, COUNT(CASE WHEN TRY_CAST(minagedeath AS FLOAT) IS NOT NULL THEN 1 END) AS deathpatients FROM clean GROUP BY icd9;\n\nAdditional clause: GROUP BY icd9. Without it you get one row for the entire table (like Query 5). With GROUP BY icd9, you get one row per unique diagnosis code showing its alive/dead breakdown. Each group's CASE WHEN counts apply only within that icd9 group.",
    "hint":"Query 5 gives ONE row for the whole table. To get one row PER diagnosis code, what SQL clause groups rows with the same icd9 together before counting? Add it at the end of your Query 5 SQL.",
  },

  {
    "id":"q7","qnum":"Query 7","title":"Avg, Median & StdDev Per Diagnosis","icon":"📈",
    "type":"mixed",
    "intro":"""<div class='box-purple'>
Two parts:

<strong>Part A — Per-diagnosis statistics:</strong>
For each ICD9 code: count of patients, avg age at diagnosis, stdev age at diagnosis

<strong>Part B — Overall median age:</strong>
SQL Server has no MEDIAN function. Use the TOP 50 PERCENT trick:
Median = average of the max of the bottom 50% and the max of the top 50%
</div>
<span class='tag-sql'>🗄️ SQL</span> + <span class='tag-concept'>💬 Explanation</span>""",
    "question":"(1) Write SQL for Part A: per-icd9 patient count, AVG, STDEV of AgeAtDx.\n\n(2) Write SQL for the median using the TOP 50 PERCENT approach.\n\n(3) The median AgeAtDx is 101.458333. Does this seem right? What might cause a high median?",
    "answer_guidance":"""Part A:
SELECT icd9, COUNT(id) AS PatFreq, AVG(TRY_CAST(ageatdx AS FLOAT)) AS AvgAgeDx, STDEV(TRY_CAST(ageatdx AS FLOAT)) AS stdAgeDx FROM clean GROUP BY icd9;

Part B - Median:
SELECT (
  (SELECT MAX(TRY_CAST(Ageatdx AS FLOAT)) FROM (SELECT TOP 50 PERCENT ageatdx FROM dbo.clean ORDER BY ageatdx) AS BottomHalf)
  +
  (SELECT MAX(TRY_CAST(Ageatdx AS FLOAT)) FROM (SELECT TOP 50 PERCENT ageatdx FROM dbo.clean ORDER BY ageatdx DESC) AS TopHalf)
)/2 AS median;

Result: 101.458333 seems surprisingly high for a median age at diagnosis. This may be because AgeAtDx is stored as a fractional year (e.g., 69.166 = 69 years and 2 months) which is fine, but a median of 101 is very high. It could indicate the data represents elderly patients or there are still some outlier ages pulling the median up. The avg was ~62 which is more expected — the discrepancy between mean and median warrants investigation.""",
    "hint":"For median: SQL Server's TOP 50 PERCENT trick gets the boundary values. The bottom half ordered ASC gives you the lower midpoint; top 50% ordered DESC gives the upper midpoint. Average the two MAX values. For Part A: add GROUP BY icd9 to a standard AVG/STDEV query.",
  },

  {
    "id":"q8","qnum":"Query 8","title":"Top 20 Co-occurring Diagnoses","icon":"🔗",
    "type":"mixed",
    "intro":"""<div class='box-purple'>
Co-occurring diagnoses: two different diagnosis codes that appear for the SAME patient.

Technique: self-join dbo.clean on a.id = b.id (same patient) where a.icd9 < b.icd9 (prevents duplicate pairs like A+B and B+A).

The condition a.icd9 < b.icd9 is alphabetical ordering — it ensures each pair appears only once.
</div>
<span class='tag-sql'>🗄️ SQL</span> + <span class='tag-concept'>💬 Explanation</span>""",
    "question":"(1) Write SQL to find the top 20 co-occurring diagnosis pairs.\n\n(2) Why do we use a.icd9 < b.icd9 instead of a.icd9 != b.icd9?\n\n(3) What does a self-join mean, and why is it the right technique here?",
    "answer_guidance":"SELECT TOP 20 a.id, a.icd9, b.icd9 FROM clean a JOIN clean b ON a.id = b.id WHERE a.icd9 < b.icd9;\n\nWhy < not !=: icd9 != b.icd9 would return both (I304.21, I305.1) AND (I305.1, I304.21) — each pair appears twice. Using < ensures alphabetical ordering so each pair appears only once. It's a deduplication technique.\n\nSelf-join: joining a table to itself. Here: table 'a' and table 'b' are both dbo.clean. Matching on a.id=b.id finds all pairs of diagnoses for the SAME patient. Without self-join you'd have no way to find diagnoses that co-occur in the same patient.",
    "hint":"A self-join joins a table to itself using two aliases (a and b). ON a.id=b.id finds same-patient rows. Why a.icd9 < b.icd9 instead of !=? Try it: if patient 126809 has I304.21 and I305.1, what rows does != give? What does < give? How many times does each pair appear?",
  },

  {
    "id":"q9","qnum":"Query 9","title":"Patients WITH Diabetes Mellitus (DM)","icon":"🩺",
    "type":"mixed",
    "intro":"""<div class='box-purple'>
Diabetes Mellitus (DM) is identified by ICD9 codes starting with <strong>I240</strong>.
There are two subcodes: I240.0 (7 patients) and I240.9 (934 patients).

Two approaches to find them:
<strong>Process 1:</strong> Direct WHERE with LIKE 'I240%'
<strong>Process 2:</strong> 2-step temp table approach
</div>
<span class='tag-sql'>🗄️ SQL</span> + <span class='tag-concept'>💬 Explanation</span>""",
    "question":"(1) Write Process 1 SQL using LIKE to find patients with DM (icd9 starting with I240).\n\n(2) Write Process 2 SQL using the 2-step temp table approach.\n\n(3) What does the % wildcard mean in LIKE 'I240%'? Why not use = 'I240.0'?",
    "answer_guidance":"""Process 1:
SELECT icd9, COUNT(id) AS PatNum FROM clean WHERE icd9 LIKE 'I240%' GROUP BY icd9;
-- Returns: I240.0 = 7 patients, I240.9 = 934 patients

Process 2:
DROP TABLE IF EXISTS #temp;
SELECT icd9 INTO #temp FROM clean WHERE icd9 LIKE 'I240%';
DROP TABLE IF EXISTS #Only_I240;
SELECT icd9 INTO #Only_I240 FROM dbo.clean WHERE icd9 IN (SELECT icd9 FROM #temp);
SELECT icd9, COUNT(*) AS patNum FROM #Only_I240 GROUP BY icd9;

LIKE 'I240%': the % wildcard matches any characters after I240. So it matches I240.0, I240.9, I2401, I240XYZ etc. Using = 'I240.0' would only match the exact string — you'd miss I240.9 (934 patients!).""",
    "hint":"LIKE 'I240%' means: icd9 starts with 'I240' followed by ANYTHING (the % is a wildcard). It catches I240.0 AND I240.9. Using = 'I240.0' would miss I240.9. For Process 2: same 2-step pattern as the cleaning assignment — store matching codes in #temp, then use IN (SELECT icd9 FROM #temp) to filter.",
  },

  {
    "id":"q10","qnum":"Query 10","title":"Patients WITHOUT Diabetes Mellitus","icon":"🚫",
    "type":"mixed",
    "intro":"""<div class='box-purple'>
The opposite of Query 9 — patients whose diagnosis is NOT a DM code.

Simple change: use <strong>NOT LIKE</strong> instead of LIKE.

Same two-process approach as Query 9.
</div>
<span class='tag-sql'>🗄️ SQL</span> + <span class='tag-concept'>💬 Explanation</span>""",
    "question":"(1) Write Process 1 SQL using NOT LIKE to find all non-DM diagnoses.\n\n(2) Write Process 2 SQL using the 2-step temp table approach for non-DM patients.\n\n(3) What is the conceptual difference between Query 9 and Query 10, and together what question do they answer?",
    "answer_guidance":"""Process 1:
SELECT icd9, COUNT(id) AS PatNum FROM clean WHERE icd9 NOT LIKE 'I240%' GROUP BY icd9;

Process 2:
DROP TABLE IF EXISTS #temp;
SELECT icd9 INTO #temp FROM clean WHERE icd9 NOT LIKE 'I240%';
DROP TABLE IF EXISTS #withno_I240;
SELECT icd9 INTO #withno_I240 FROM dbo.clean WHERE icd9 IN (SELECT icd9 FROM #temp);
SELECT icd9, COUNT(*) AS patNum FROM #withno_I240 GROUP BY icd9;

Conceptual difference: Q9 filters IN the DM group (LIKE), Q10 filters OUT the DM group (NOT LIKE). Together they provide a complete stratification of the patient population by whether or not they have Diabetes Mellitus — useful for comparing disease burden, mortality, and co-morbidities between diabetic and non-diabetic patients.""",
    "hint":"NOT LIKE 'I240%' is the exact opposite of LIKE 'I240%' — it matches every icd9 that does NOT start with I240. For Process 2: same structure as Query 9 but use NOT LIKE in the #temp creation step. Together Q9+Q10 split all patients into two mutually exclusive groups: DM and non-DM.",
  },
]

# ═══════════════════════════════════════════════════════════════
# AI GRADER
# ═══════════════════════════════════════════════════════════════
def call_claude(task, student_answer, hint_used, api_key):
    is_code = any(c in student_answer.upper() for c in ["SELECT","FROM","WHERE","GROUP","COUNT","AVG","JOIN"])
    type_note = "SQL code question." if is_code else "Conceptual + SQL question."
    system = f"""You are a health informatics professor grading SQL analytical queries. {type_note}
NEVER reveal the correct answer. Say what is right, what is missing, ask ONE Socratic question.
Grade: correct=all key concepts present, partial=some right but incomplete, incorrect=wrong or vague.
Return ONLY valid JSON: {{"grade":"correct|partial|incorrect","feedback":"2-3 sentences","nudge":"one guiding question"}}"""
    user = f"Task: {task['title']}\nQuestion: {task['question']}\nAnswer guidance (do NOT reveal): {task['answer_guidance']}\nStudent answer: {student_answer}\nHint given: {hint_used}"
    payload = json.dumps({"model":"claude-sonnet-4-20250514","max_tokens":500,"system":system,"messages":[{"role":"user","content":user}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages",data=payload,
          headers={"Content-Type":"application/json","x-api-key":api_key,"anthropic-version":"2023-06-01"},method="POST")
    with urllib.request.urlopen(req,timeout=30) as resp: data=json.loads(resp.read())
    raw=data["content"][0]["text"].strip()
    if "```" in raw:
        for part in raw.split("```"):
            part=part.strip().lstrip("json").strip()
            try: r=json.loads(part); return r["grade"],r["feedback"],r["nudge"]
            except: continue
    r=json.loads(raw); return r["grade"],r["feedback"],r["nudge"]

KW = {
    "q1":  ["distinct","count","829629","id","unique","patient"],
    "q2":  ["distinct","count","10761","icd9","unique","diagnosis"],
    "q3":  ["avg","stdev","try_cast","float","ageatdx","minagedeath","minagefirstdm","text","cast"],
    "q4":  ["group by","icd9","count","order by","desc","freq","i401"],
    "q5":  ["case when","is null","is not null","count","alive","dead","minagedeath","try_cast"],
    "q6":  ["group by","icd9","case when","is null","is not null","count","alive","dead"],
    "q7":  ["avg","stdev","group by","icd9","median","top 50 percent","max","bottomhalf","tophalf"],
    "q8":  ["self join","a.id","b.id","< b.icd9","co-occur","join","alias","duplicate","pair"],
    "q9":  ["like","i240%","wildcard","%","not like","temp","process","count","dm","diabetes"],
    "q10": ["not like","i240%","wildcard","temp","process","count","non-dm","opposite","stratif"],
}

def fallback(task_id, answer):
    low=answer.lower(); hits=sum(1 for k in KW.get(task_id,[]) if k in low); wc=len(answer.split())
    if wc<8: return "incorrect","Too brief — please write the SQL or explain your reasoning.","What SQL clause is central to this query?"
    if hits>=3 and wc>=15: return "correct","You've covered the key ideas.",""
    if hits>=2 or wc>=35: return "partial",f"{hits} key concepts found. Let's go deeper.","What else is needed to complete this query?"
    return "incorrect","Missing core SQL concepts.","What function or clause does this query require?"

def grade(task,answer,hint_used):
    api_key=get_api_key()
    if api_key and api_key.startswith("sk-"):
        try: return call_claude(task,answer,hint_used,api_key)
        except: pass
    return fallback(task["id"],answer)

def render_fb(gv,fb,nudge,title):
    badge="<span class='ai-badge'>🤖 AI</span>" if (get_api_key() and get_api_key().startswith("sk-")) else "<span class='ai-badge'>⚡ Auto</span>"
    if gv=="correct":
        extra=f"\n\n<div class='box-blue'>💡 {nudge}</div>" if nudge else ""
        return f"<div class='box-green'>✅ {badge} <strong>Great work on {title}!</strong>\n{fb}{extra}</div>\n\nType <strong>next</strong> to continue 👉"
    elif gv=="partial":
        return f"<div class='box-yellow'>⚠️ {badge} <strong>On the right track!</strong>\n{fb}</div>\n\n<div class='box-blue'>💭 <strong>Think about:</strong> {nudge}</div>\n\nRevise or type <strong>hint</strong>."
    return f"<div class='box-red'>❌ {badge} <strong>Not quite yet.</strong>\n{fb}</div>\n\n<div class='box-blue'>💭 <strong>Guiding question:</strong> {nudge}</div>\n\nTry again or type <strong>hint</strong>."

# ═══════════════════════════════════════════════════════════════
# SESSION STATE
# ═══════════════════════════════════════════════════════════════
def init():
    defs={"messages":[],"task_idx":0,"stage":"welcome","hint_count":0,"hint_used":False,
          "grades":{},"initialized":False,"awaiting_next":False,"pending_answer":None}
    for k,v in defs.items():
        if k not in st.session_state: st.session_state[k]=v
init()
def ai(t): st.session_state.messages.append({"role":"ai","content":t})
def usr(t): st.session_state.messages.append({"role":"user","content":t})

WELCOME="""📊 <strong>Welcome to the HAP 671 Query 1 Tutor!</strong>

I'm your AI guide for the <em>Query 1</em> assignment using the cleaned <strong>dbo.clean</strong> table.

<div class='box-purple'>
<strong>📋 10 Queries:</strong>
1️⃣ Total unique patients (829,629)
2️⃣ Total unique diagnoses (10,761)
3️⃣ Average &amp; standard deviation of age
4️⃣ Diagnosis frequencies — most common (I401.9)
5️⃣ Alive vs dead patients total
6️⃣ Alive vs dead per ICD9 code
7️⃣ Avg, median &amp; stdev per diagnosis
8️⃣ Top 20 co-occurring diagnoses (self-join)
9️⃣ Patients WITH Diabetes Mellitus (LIKE 'I240%')
🔟 Patients WITHOUT Diabetes Mellitus (NOT LIKE)
</div>

<div class='box-green'>✨ Add your Anthropic API key in the sidebar for full AI grading.</div>

Type <strong>hint</strong> anytime · Type <strong>next</strong> after correct

Click <strong>Start</strong> 👇"""

if not st.session_state.initialized: ai(WELCOME); st.session_state.initialized=True

def present_task(idx):
    t=TASKS[idx]
    type_tag={"code_sql":"<span class='tag-sql'>🗄️ SQL</span>","concept":"<span class='tag-concept'>💬</span>","mixed":"<span class='tag-sql'>🗄️ SQL</span>+<span class='tag-concept'>💬</span>"}.get(t["type"],"")
    return f"{t['icon']} <strong>Query {idx+1}/10 — {t['title']}</strong>  <span class='tag-q'>{t['qnum']}</span> {type_tag}\n\n{t['intro']}\n\n<strong>❓ Question:</strong>\n{t['question']}"

NEXT_W={"next","continue","ready","go","yes","ok","sure","move on","proceed","got it","start","begin"}

def process_next():
    st.session_state.awaiting_next=False; st.session_state.hint_count=0; st.session_state.hint_used=False
    nxt=st.session_state.task_idx+1; st.session_state.task_idx=nxt
    if nxt>=len(TASKS):
        st.session_state.stage="done"; g=st.session_state.grades
        c=sum(1 for v in g.values() if v=="correct"); p=sum(1 for v in g.values() if v=="partial")
        score=int(((c+0.5*p)/len(TASKS))*100)
        icons={"correct":"✅","partial":"⚠️","incorrect":"❌","":"⬜"}
        rows="\n".join(f"{icons.get(g.get(t2['id'],''),'⬜')}  {t2['icon']} {t2['title']}" for t2 in TASKS)
        ai(f"""🎓 <strong>Query 1 Assignment Complete! Scorecard:</strong>

{rows}

<div class='box-green'><strong>Score: {c}/{len(TASKS)} fully correct — {score}%</strong></div>

<strong>Key SQL Concepts Recap:</strong>
👥 Q1-2: COUNT(DISTINCT col) for unique counts
📐 Q3: TRY_CAST(col AS FLOAT) for safe text→number conversion + AVG/STDEV
📊 Q4: GROUP BY + COUNT(*) + ORDER BY DESC
❤️ Q5-6: COUNT(CASE WHEN...IS NULL THEN 1 END) for conditional counting
📈 Q7: TOP 50 PERCENT trick for SQL Server median
🔗 Q8: Self-join (a.id=b.id) + a.icd9 < b.icd9 for co-occurrence deduplication
🩺 Q9-10: LIKE 'I240%' vs NOT LIKE 'I240%' for pattern filtering

Type <strong>restart</strong> to try again 🔄""")
    else: ai(present_task(nxt))

def handle(raw):
    txt=raw.strip()
    if not txt: return
    low=txt.lower()
    if "restart" in low:
        for k in list(st.session_state.keys()): del st.session_state[k]; st.rerun()
    if st.session_state.stage=="welcome":
        usr(txt); st.session_state.stage="task"; ai(f"Let's begin! 🚀\n\n{present_task(0)}"); return
    if st.session_state.stage=="done":
        usr(txt); ai("Complete! Type <strong>restart</strong> to try again."); return
    tidx=st.session_state.task_idx; t=TASKS[tidx]
    if any(w in low for w in ["hint","help","stuck","confused","idk","don't know"]):
        usr(txt); st.session_state.hint_used=True; hc=st.session_state.hint_count
        ai(f"💡 <strong>Hint {hc+1} for {t['title']}:</strong>\n<div class='box-blue'>{t['hint']}</div>\nGive it another try 🧭"); st.session_state.hint_count=hc+1; return
    if any(w in low for w in NEXT_W) and st.session_state.awaiting_next:
        usr(txt); process_next(); return
    usr(txt); st.session_state.pending_answer=txt; ai("🤖 <em style='color:#7c3aed'>Grading...</em>")

def grade_pending():
    txt=st.session_state.pending_answer; tidx=st.session_state.task_idx; t=TASKS[tidx]
    msgs=st.session_state.messages
    if msgs and "Grading" in msgs[-1]["content"]: msgs.pop()
    gv,fb,nudge=grade(t,txt,st.session_state.hint_used)
    prev=st.session_state.grades.get(t["id"],"")
    if gv=="correct" or (gv=="partial" and prev!="correct"): st.session_state.grades[t["id"]]=gv
    feedback=render_fb(gv,fb,nudge,t["title"])
    if gv=="correct":
        st.session_state.awaiting_next=True
        nav=f"query {tidx+2}" if tidx+1<len(TASKS) else "final scorecard"
        feedback=feedback.replace("Type <strong>next</strong> to continue 👉",f"Type <strong>next</strong> for {nav} 👉")
    ai(feedback); st.session_state.pending_answer=None

if st.session_state.get("pending_answer"): grade_pending()

# ── RENDER ─────────────────────────────────────────────────────
tidx=st.session_state.task_idx; total=len(TASKS)
pct=int((tidx/total)*100) if st.session_state.stage=="task" and tidx<total else (100 if st.session_state.stage=="done" else 0)
st.markdown(f'<div class="progress-bar-wrap"><div class="progress-bar-fill" style="width:{pct}%"></div></div>',unsafe_allow_html=True)
label=(f"{TASKS[tidx]['icon']} {TASKS[tidx]['title']}" if st.session_state.stage=="task" and tidx<total else ("✅ Complete" if st.session_state.stage=="done" else "Ready"))
st.markdown(f'<div class="top-bar"><h2>📊 HAP671 Query 1 Tutor &nbsp;·&nbsp; {label}</h2></div>',unsafe_allow_html=True)
st.markdown('<div class="chat-wrap">',unsafe_allow_html=True)
for msg in st.session_state.messages:
    if msg["role"]=="ai": st.markdown(f'<div class="msg-ai"><div class="av">🎓</div><div class="bubble">{msg["content"]}</div></div>',unsafe_allow_html=True)
    else: st.markdown(f'<div class="msg-user"><div class="bubble">{msg["content"]}</div><div class="av">You</div></div>',unsafe_allow_html=True)
st.markdown('</div>',unsafe_allow_html=True)
s=st.session_state.stage; cols=st.columns([1,1,1,4])
if s=="welcome":
    with cols[0]:
        if st.button("🚀 Start"): handle("start"); st.rerun()
elif s=="task":
    with cols[0]:
        if st.button("💡 Hint"): handle("hint"); st.rerun()
    with cols[1]:
        if st.button("▶️ Next"): handle("next"); st.rerun()
elif s=="done":
    with cols[0]:
        if st.button("🔄 Restart"): handle("restart"); st.rerun()
inp=st.chat_input("Type your SQL or explanation… (hint / next)")
if inp: handle(inp); st.rerun()
