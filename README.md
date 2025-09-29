## 📦 Installation
1. **Clone the repository**
```bash
git clone https://github.com/muthaa/Iseras-Api.git
cd Iseras-Api
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Create a `.env` file or add your database and secret configurations to app/core/config.py .

5. **Run migrations**
```bash
alembic revision --autogenerate -m "Initial tables"
alembic upgrade head
```

6. **Seed users**
```bash

```

7. **Start the server**
```bash
uvicorn app.main:app --reload
```
go to http://127.0.0.1:8000/docs - to view swagger api documentation

---

## 🧭 Design North Star

> **Mission**: Empower diverse users — from young adults to underserved communities — with accessible, stigma-free mental health tools that foster self-awareness, resilience, and behavioral change through digital therapeutics grounded in SDG 3.

---

## 🧱 Platform Architecture Strategy

We’ll split it into **3 Layers**: **Core, Delivery, Experience.**

### 1. 🔧 Core Layer (System Brain)

| Component                  | Description                                                                                           |
| -------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Behavior Engine**        | Tracks patterns, triggers nudges, and adapts content based on user behavior and mood data.            |
| **AI Companion**           | NLP-powered journaling & reflective prompts; lightweight CBT check-ins (safe, non-clinical guidance). |
| **Content Graph**          | Modular psychoeducation library structured around anxiety, depression, addiction, burnout.            |
| **Personalization Engine** | Learns user behavior/preferences to adjust language tone, content depth, and nudge frequency.         |
| **Offline Sync Layer**     | Lightweight local caching for journaling and exercises in low-connectivity areas.                     |

---

### 2. 📲 Delivery Layer (User Interface + Integration)

| Module                    | Description                                                                                    |
| ------------------------- | ---------------------------------------------------------------------------------------------- |
| **Mood Tracker**          | Emoji-based + text-based inputs, guided by behavioral nudge logic.                             |
| **Habit Loops**           | Visual daily rituals (meditate, journal, breathe), gamified with streaks and progress circles. |
| **AI Journaling Tool**    | Daily or ad-hoc writing prompt assistant (privacy-first, optional emotion classification).     |
| **Crisis Navigator**      | Escalation flow to connect users with real-time help or redirect to helplines/resources.       |
| **Psychoeducation Decks** | Swipe-based microlearning on topics like grounding, boundaries, addiction coping.              |
| **Progress Insights**     | Gentle visual feedback on mood trends, journaling consistency, emotional vocabulary evolution. |

---

### 3. 🌐 Experience Layer (Design + Strategy)

| Area                | Focus                                                                                                                          |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| **Tone & Language** | Culturally adaptive, non-pathologizing, conversational.                                                                        |
| **Gamification**    | Progress rings, badges for self-awareness streaks, unlockable emotional literacy levels.                                       |
| **Accessibility**   | Offline mode, text-to-speech, low-bandwidth UI, multi-language support.                                                        |
| **Data Privacy**    | Full control over data, end-to-end encryption for journals, opt-in emotion analytics.                                          |
| **Freemium Model**  | Free core: journaling, mood tracker, psychoeducation. Premium: deeper insights, AI companion+, therapist integration (future). |

---

## 🔍 Strategic Deep Dives (Pick 1–2 to Explore Next)

1. **Mental Models for Behavior Change**: e.g., BJ Fogg’s Tiny Habits vs Hooked Model vs CBT-based frameworks — which do we anchor the habit loop on?
2. **AI Companion UX Design**: Tone, capabilities, limitations, escalation boundaries?
3. **Privacy Model**: How do we build trust especially around journaling and emotion prediction?
4. **Emotional Literacy Framework**: Should we design levels (Beginner → Fluent → Reflective)?
5. **Launch MVP Scope**: What’s the *first usable slice*? (core loop, journaling, mood check-in, insight)
6. **Offline Sync Mechanics**: What features must survive fully offline, and how do we sync intelligently?


# **Health Tracking App Backend System Architecture**

## **1. Overview**
The Health Tracking App aims to provide users with a seamless way to monitor their fitness, health trends, and medication schedules through AI-powered analytics and integration with wearable devices.

## **2. Technology Stack**
- **Backend Framework:** Node.js (Express) / Django (Python)
- **Database:** MongoDB / Firebase Firestore
- **Authentication:** JWT & OAuth2
- **Cloud Hosting:** Google Cloud / AWS
- **Health Data Integration:** Google Fit API, Apple HealthKit
- **Notifications:** Firebase Cloud Messaging, Twilio SMS API

## **3. Architecture Components**
### **3.1 API Gateway**
- Manages authentication, request validation, and rate limiting.

### **3.2 User & Profile Management Service**
- Secure login with biometric authentication.
- Personalized health goal setting.

### **3.3 Health Data Management Service**
- Collects and analyzes fitness, sleep, and mood tracking data.
- Integrates with wearable devices and health APIs.

### **3.4 Medication Reminder Service**
- Allows users to set reminders and receive medication alerts.
- Smart reminders based on usage patterns.

### **3.5 AI Health Insights & Recommendations**
- AI-powered suggestions for lifestyle improvement.
- Predictive analytics for health trends.

### **3.6 Notification Service**
- Automated reminders for health activities.
- Emergency alerts for critical health events.

## **4. Modules**
- **User Profile Module:** Secure authentication and profile settings.
- **Health Data Module:** Tracks fitness, sleep, and mood levels.
- **Medication & Reminder Module:** Schedules and alerts for medications.
- **AI Analytics Module:** Provides health recommendations based on data.
- **Notification Module:** Push notifications for reminders and alerts.

## **5. Database Schema**
- **Users Table:** UserID, Name, Email, PasswordHash, DateOfBirth, Gender
- **HealthLogs Table:** LogID, UserID, Type (Workout, Sleep, Mood), Value, Timestamp
- **Workouts Table:** WorkoutID, UserID, Type, Duration, CaloriesBurned, Timestamp
- **MoodTracking Table:** MoodID, UserID, MoodLevel, Notes, Timestamp
- **Medication Table:** MedicationID, UserID, Name, Dosage, Frequency, StartDate, EndDate
- **Reminders Table:** ReminderID, UserID, MedicationID, Schedule, NotificationStatus
- **Notifications Table:** NotificationID, UserID, Message, Type, Status, Timestamp

