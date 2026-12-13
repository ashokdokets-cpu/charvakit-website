# Charvak - 2-Minute College Demo Script

## Opening (10 sec)
> "Hi [TPO/Principal], I'm [Name] from Charvak. We help colleges like yours
> prove placement outcomes to NAAC/NBA - while giving every student a real
> shot at Rs 4-8 LPA jobs. Let me show you in 2 minutes."

## Problem (20 sec)
> "Right now, your placement cell struggles with three things:
> 1. Tracking which students are actually preparing - or just showing up
> 2. Proving skill outcomes to accreditation bodies with real evidence
> 3. Getting students placed when they can't pass TCS NQT or Infosys coding rounds
>
> Charvak solves all three, for Rs 499 per student per semester."

## Live Demo (60 sec)

### Screen 1 - College Admin Dashboard (10 sec)
> "Here's your placement cell dashboard - all enrolled students, their progress,
> certificates issued. **Everything is real-time.**"

### Screen 2 - Coding Practice (15 sec)
> "Your students get a professional code editor - Python, Java, C++.
> Practice real TCS, Infosys, Wipro patterns with instant AI feedback.
> **This alone would cost Rs 2,500/year per student on coding practice platforms.**"

### Screen 3 - Job Hunter (15 sec)
> "We surface 1,800+ real India jobs from Adzuna, Naukri, LinkedIn, and JSearch -
> matched to each student by their verified skills. **Not fake listings -
> real jobs they can actually apply to.**"

### Screen 4 - Mock Drives (10 sec)
> "Full mock drives that simulate actual company rounds. Students get scored
> across Aptitude, Coding, Technical, HR. **Your placement cell gets analytics
> on every student.**"

### Screen 5 - AI Career Coach (10 sec)
> "Every student gets a 24/7 AI Career Coach - resume reviews, interview prep,
> career strategy, all included. **This alone replaces a Rs 1,650/month subscription.**"

### Screen 6 - Verified Certificates (10 sec)
> "Every certificate is cryptographically signed. Employers can verify any
> student's skills in 5 seconds by scanning a QR code. **No more fake resumes.**"

## Value (20 sec)
> "Rs 499 per student per semester. Cheaper than a textbook. Bundles:
> - AI Career Coach (worth Rs 1,650/month on premium AI assistants)
> - Verified Certificates (worth Rs 500 each on certificate platforms)
> - Coding Practice (worth Rs 2,500/year on coding practice platforms)
> - Mock Drives (worth Rs 2,000-5,000 each)
> - Job Hunter (1,800+ verified India jobs)
> - Placement Analytics (worth Rs 50,000+ as custom software)
>
> **Total value per student: Rs 20,000-30,000/semester. You pay Rs 499.**"

## Close (10 sec)
> "We're running a 4-week free pilot for 50 students. No contract, no commitment.
> If your placement rate doesn't improve, you don't pay.
> **Can I set up the pilot with your team this week?**"

## Objection Handling

**"Rs 499 is expensive"**
> "Cheaper than one textbook. Replaces 5 tools you're paying for separately."

**"We already use a coding assessment platform"**
> "Great for coding. But no verified certs, no AI coach, no placement analytics
> for NAAC. Run both. See who does better."

**"What if students don't use it?"**
> "Admin dashboard shows exactly who's active. Daily reports to placement cell.
> Plus gamification - streaks, leaderboards, badges."

**"Can we try first?"**
> "Absolutely. Free 4-week pilot for 50 students. We handle onboarding."

## Tech Notes (for the demo runner, not shown to TPO)
- Uses `acet.charvakit.com` (Andhra Christian College of Engineering)
- Student login: ravi.kumar@acet-demo.edu.in (magic link)
- Admin login: charvakit@gmail.com (magic link)
- 5 demo students seeded in ACCET
- 238 coding problems, 1,800+ India jobs, 5 mock certificates
- AI Tutor uses OpenAI (live responses, 3-8 sec latency)

---

## NEW (Sessions 146-148) - Add to Pitch

### Voice Mock Interview (Screen 4 addition)
> "Watch this - I'll click Record and answer the interview question with my voice. **Whisper transcribes it in real-time, then AI scores my answer.** No typing needed. Students practice speaking, not just reading."

### Readiness Score (Dashboard addition)
> "Look at the student table - every student has a **readiness score from 0-100**. Green means ready for placement. Red means needs more prep. Your TPO sees exactly who to focus on."

### Drive Manager (New screen)
> "Here's where I create a placement drive. Company: TCS. Date: next Monday. Eligibility: CSE 2026. **One form. 30 seconds.** Now every student who meets eligibility gets added automatically."

### Updated Screen Flow (with new features)
1. `/for-colleges` - Hero + ROI (15 sec)
2. `/college/admin/dashboard` - **Now with readiness scores** (15 sec)
3. `/coding-practice` - Live Judge0 execution (15 sec)
4. `/job-hunter` - 1,826 India jobs (15 sec)
5. `/interview-prep` - **Record voice answer** (20 sec)
6. `/college/admin/drives` - **Create TCS drive** (15 sec)
7. `/college/admin/upgrade` - ₹499 pricing (15 sec)
8. `/for-colleges` - Book pilot (10 sec)

**Total: ~2 minutes**

---

## Voice Interview Demo Instructions
- Login as student: `ravi.kumar@acet-demo.edu.in`
- Go to `/interview-prep`
- Click "Start Mock Interview"
- Click 🎤 "Record Answer"
- Say: "In my final year project, I built a Python Flask API..."
- Click Stop
- Watch transcript appear + AI score
- Key line: **"Students practice speaking - not just writing"**

## Readiness Column Demo Instructions
- Login as admin: `charvakit@gmail.com`
- Go to `/college/admin/dashboard`
- Scroll to "Enrolled Students" table
- Point to **"Readiness"** column
- Key line: **"Every student has a 0-100 score. Green = placement ready. Red = needs prep. Your TPO knows exactly who to focus on."**

## Drive Manager Demo Instructions
- Login as admin
- Go to `/college/admin/drives`
- Fill: Company = "TCS", Date = next week, Eligibility = "CSE 2026"
- Click Create
- Key line: **"Create a placement drive in 30 seconds. No Excel needed."**


---

## SESSION 151 - Payment Gate Demo

### Before You Start - Test Data Setup
These subscriptions exist in production for demo:
- Priya Sharma (priya.sharma@acet-demo.edu.in) - Individual Pro (₹199/mo)
- ACCET (charvakit@gmail.com admin) - College Pilot (₹499/sem, 100 seats)
- Ravi Kumar (ravi.kumar@acet-demo.edu.in) - Free tier (but gets Pro via ACCET Pilot)

### Demo Flow for Gates (2 min extra)

**Show Free vs Pro Difference:**
1. Login as Priya (Pro): /coding-practice → 238 problems
2. Login as Ravi (Free but on Pilot college): /coding-practice → 238 problems (via Pilot bundle)
3. Login as a student at non-Pilot college: /coding-practice → only 10 problems

**Show What TPO Gets:**
1. Login as admin: /college/admin/dashboard → shows "PILOT PLAN ACTIVE"
2. Click NAAC Evidence Pack → CSV downloads
3. Click Drives → Drive Manager loads
4. Click Analytics → Full analytics with charts

**Show Free Tier Limits (if demoing to students):**
1. Login as free student (non-Pilot): /coding-practice → 10 problems
2. /ai-tutor → "5 messages per day" banner + limit
3. /interview-prep → redirects to /student/upgrade
4. /job-hunter → save 6 jobs → 6th redirects to upgrade

### Key Talking Points

**For TPOs:**
> "Every rupee charged unlocks real features. Your ₹499/student/semester gives all 5 students unlimited coding, AI, interview prep, plus you get NAAC export, drive manager, and analytics. When students graduate, they can buy Pro individually for ₹199/month - that's our revenue."

**For Students:**
> "Free gets you 10 coding problems, 5 AI messages/day. ₹199/month unlocks everything: 238 problems, unlimited AI, voice interviews, unlimited job applications. One verified certificate (worth ₹500) pays for 2.5 months."

**For Decision Makers:**
> "Unlike competitors who charge per-feature, we bundle everything. Ztwin charges ₹250/month for mock interviews only. We charge ₹150/month for the whole platform. And students on your Pilot plan get it all bundled - no double charging."

### Objection Handling with Gates

**"Can we see the paid features before paying?"**
> "Yes - 4-week free pilot gives 50 students full Pro access. See the features, test everything, then decide."

**"What happens when Pilot expires?"**
> "Students drop to free tier (10 problems, 5 AI msgs). But they can upgrade to ₹199/month individually. Colleges renew Pilot at ₹499 for the next semester - 45% cheaper than monthly."

**"Can I upgrade from Monthly to Semester?"**
> "Yes, switch anytime. Monthly is ₹150/student/month. Semester is ₹499/student once (works out to ₹83/month equivalent). Save 45% with semester."

### Demo Safety Checklist
- [ ] Login as admin → verify dashboard shows "PILOT PLAN ACTIVE"
- [ ] Test one Pro student → verify 238 coding problems
- [ ] Test one Free student → verify 10 problems + upgrade banner
- [ ] NAAC CSV downloads
- [ ] Drive Manager loads
- [ ] Analytics renders
- [ ] Have fallback screenshots of all gate states
