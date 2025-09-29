## 🎯 MVP GOAL

> Deliver a self-care App that helps users build emotional awareness and healthy mental habits with minimal friction.

---

## 🧩 MVP FEATURE SCOPE

| Core Feature                | Purpose                                                                             |
| --------------------------- | ----------------------------------------------------------------------------------- |
| **Daily Mood Check-In**     | Simple input (emoji + optional tag) → drives personalization and habit triggers.    |
| **AI Companion (Lite)**     | Guided journaling assistant with prompt suggestions (offline-first).                |
| **Micro Habit Cards**       | 3 swipeable cards/day (e.g. breath, reflect, gratitude). Gamified as daily rituals. |
| **Psychoeducation Feed**    | Modular lessons ("What is Anxiety?", "Grounding Techniques") in bite-size formats.  |
| **Emotional Insight Page**  | Mood history, journaling streak, most-used emotions (basic analytics).              |
| **Offline Journal Storage** | Journaling and mood logs work without internet, syncs later.                        |

---

## 🖼️ Wireframe Sketch (Screen-by-Screen)

> Here's a **screen-based flow** — I can generate visual diagrams if you'd like. For now, here's the structured logic:

---

### 1. **Onboarding (3-screen carousel)**

> Intent: Set tone, personalize experience, seed behavioral loop

* Screen 1: “Your space for emotional growth”
* Screen 2: Select main focus: `→ reduce anxiety`, `→ feel more in control`, `→ build healthier habits`
* Screen 3: Set preferred check-in time (optional nudge)

---

### 2. **Home Dashboard (Daily Loop Hub)**

> “What’s one small way you can care for yourself today?”

* ✅ Mood Check-In (emoji + optional tag + 1-line reason)
* 🧠 Suggested Habit Card (e.g. “Breathe with me - 3 deep breaths”)
* ✍️ AI Journal Prompt (e.g. “What’s one thing that made you smile today?”)
* 📚 1 Quick Learn Card (e.g. “Microgrounding for busy days”)

---

### 3. **Journal Companion**

* Prompt: “Write about your current emotion. Or let me guide you.”
* Option to select a prompt: (“Reflect on today”, “Visualize a safe space”, “What’s worrying you?”)
* AI Companion Suggestions: Offers reframes or questions only after user writes
* Offline autosave with encrypted local storage

---

### 4. **Mood Insights Screen**

* Mood trends by day (simple graph)
* Emotion tags word cloud (most common feelings)
* Journaling streak (days in a row)
* Suggested next step: “Your week has shown rising stress. Try a short grounding session.”

---

### 5. **Psychoeducation Library**

* Filterable cards: “Burnout”, “Sleep & Emotions”, “Addiction Recovery”
* Format: Swipe → Read → Try It
* Optional voice reading for accessibility
* Bookmark feature for offline reading

---

### 6. **Profile & Settings**

* Notification preferences (daily nudge time)
* Data & Privacy controls (Export, delete, AI guidance opt-in/out)
* Language and Accessibility options

---

## 🛠️ MVP Tech Stack (Suggestive)

| Layer               | Suggested Stack                                          |
| ------------------- | -------------------------------------------------------- |
| Frontend (Mobile)   | Flutter or React Native (offline-first support)          |
| Backend API         | Django Rest / FastAPI (scalable, easy auth)              |
| AI Companion (Lite) | Embedded local LLM (for offline) or ChatGPT API fallback |
| Storage             | SQLite on device, sync via Firebase/Django when online   |
| Analytics & Nudges  | Custom trigger logic, Firebase or PostHog for insights   |

---