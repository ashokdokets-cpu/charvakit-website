cd C:\projects\charvakit-new

$demoUrls = @'
# Charvak Demo URL Reference

> **Keep this file handy during demos.** Every URL, login, and flow is documented here.
> Last updated: Session 140 (2026-12-11)

---

## Quick Start — 2-Minute TPO Pitch Flow

| # | URL | Time | What to show |
|---|---|---|---|
| 1 | https://acet.charvakit.com/for-colleges | 15s | Hero + problem + 6 features + ROI calculator |
| 2 | https://acet.charvakit.com/college/admin/dashboard | 15s | TPO dashboard (5 students, live analytics) |
| 3 | https://acet.charvakit.com/coding-practice | 15s | Coding problem + Judge0 execution |
| 4 | https://acet.charvakit.com/job-hunter | 15s | 1,826 India jobs with 91% match scores |
| 5 | https://acet.charvakit.com/ai-tutor | 20s | AI Coach: "TCS NQT strategy" |
| 6 | https://acet.charvakit.com/college/admin/upgrade | 15s | Rs 499 x seats -> Razorpay checkout |
| 7 | https://acet.charvakit.com/for-colleges | 10s | "Book Free 4-Week Pilot" |

**Total: ~2 minutes**

---

## College URLs (Production)

| URL | Purpose | Login |
|---|---|---|
| https://acet.charvakit.com/college/login | ACCET Admin Login | charvakit@gmail.com |
| https://gec.charvakit.com/college/login | GEC Admin Login | charvakit@gmail.com |
| https://svr.charvakit.com/college/login | SVR Admin Login | charvakit@gmail.com |
| https://acet.charvakit.com/college/admin/dashboard | TPO Dashboard | After magic link |
| https://acet.charvakit.com/college/admin/analytics | Placement Analytics | After magic link |
| https://acet.charvakit.com/college/admin/upgrade | Activate Pilot Plan (Rs 499) | After magic link |
| https://acet.charvakit.com/college/admin/billing | Invoices & Billing | After magic link |
| https://acet.charvakit.com/college/admin/coding-analytics | Coding Analytics | After magic link |
| https://acet.charvakit.com/college/students | All Enrolled Students | After magic link |
| https://acet.charvakit.com/college/student-suite | Student Suite Hub | Student login |
| https://acet.charvakit.com/college/logout | Sign Out | N/A |

---

## Student URLs (Production)

| URL | Purpose |
|---|---|
| https://acet.charvakit.com/college/login | Student Login |
| https://acet.charvakit.com/student/dashboard | Student Dashboard |
| https://acet.charvakit.com/student/upgrade | Upgrade to Pro (Rs 199/month) |
| https://acet.charvakit.com/student/billing | Billing & Subscription |
| https://acet.charvakit.com/coding-practice | 238 Coding Problems |
| https://acet.charvakit.com/coding-practice/dashboard | Coding Stats |
| https://acet.charvakit.com/coding-practice/daily | Daily Challenge |
| https://acet.charvakit.com/job-hunter | 1,826 India Jobs |
| https://acet.charvakit.com/job-hunter/applications | My Applications |
| https://acet.charvakit.com/ai-tutor | AI Career Coach |
| https://acet.charvakit.com/college/student-suite/tutor | Basic Tutor (legacy) |
| https://acet.charvakit.com/college/student-suite/research | Research Tool |
| https://acet.charvakit.com/college/student-suite/assignment | Assignment Helper |

---

## Public / Marketing URLs

| URL | Purpose |
|---|---|
| https://acet.charvakit.com/ | Homepage |
| https://acet.charvakit.com/pricing | Master Pricing (College Rs 499 + Student Rs 199) |
| https://acet.charvakit.com/for-colleges | TPO Landing Page |
| https://acet.charvakit.com/ai-courses | AI Course Catalog |
| https://acet.charvakit.com/ai-credits-pricing | Credit Packs |
| https://acet.charvakit.com/demo | 5 Live Demos (no login) |
| https://acet.charvakit.com/products | All Products |
| https://acet.charvakit.com/why-charvak | Why Charvak |
| https://acet.charvakit.com/about | About |
| https://acet.charvakit.com/contact | Contact |
| https://acet.charvakit.com/faq | FAQ |

---

## Demo Credentials

### Admin Accounts
| Role | Email |
|---|---|
| Super Admin | charvakit@gmail.com |
| GEC Admin | hr@charvakit.com |
| ACCET Admin | charvakit@gmail.com |
| SVR Admin | charvakit@gmail.com |

### Demo Students (ACCET)
| Student | Email |
|---|---|
| Ravi Kumar (primary) | ravi.kumar@acet-demo.edu.in |
| Priya Sharma | priya.sharma@acet-demo.edu.in |
| Suresh Reddy | suresh.reddy@acet-demo.edu.in |
| Lakshmi Devi | lakshmi.devi@acet-demo.edu.in |
| Karthik N | karthik.n@acet-demo.edu.in |

**All accounts use MAGIC LINK auth (no passwords):**
1. Go to `/college/login`
2. Enter email
3. Check email inbox for login link (or uvicorn terminal during local dev)
4. Click link -> logged in

---

## Local Development URLs

Replace `acet.charvakit.com` with `acet.localhost:8099`:

- http://acet.localhost:8099/college/login
- http://acet.localhost:8099/college/admin/dashboard
- http://acet.localhost:8099/student/dashboard
- http://acet.localhost:8099/ai-tutor
- http://acet.localhost:8099/coding-practice
- http://acet.localhost:8099/job-hunter

---

## Complete Pricing Funnel
Step 1: Email with pitch
|
Step 2: https://acet.charvakit.com/for-colleges
(Hero: "Give every student a shot at Rs 4-8 LPA jobs")
|
Step 3: Click "Book Free 4-Week Pilot"
(Form: college name, TPO name, email, phone, student count)
|
Step 4: Submit -> email to hr@charvakit.com
|
Step 5: You onboard -> yourcollege.charvakit.com created
|
Step 6: TPO logs in at https://yourcollege.charvakit.com/college/login
|
Step 7: Lands on /college/admin/dashboard
|
Step 8: Click "Activate Pilot" -> /college/admin/upgrade
(Enter 500 students -> Rs 2,49,500 total -> Razorpay)
|
Step 9: After payment -> subscription active
|
Step 10: TPO uploads CSV -> all students get Pro features automatically
|
Step 11: Students log in at https://yourcollege.charvakit.com/college/login
|
Step 12: They get /coding-practice, /job-hunter, /ai-tutor (all Pro features bundled)

text

---

## Pre-Demo Checklist

Before any demo, verify:

- [ ] All URLs load (no 404s)
- [ ] Currency dropdown shows Rs INR (not mojibake)
- [ ] Nav shows "Pricing" button
- [ ] /for-colleges booking form works
- [ ] /ai-tutor returns real AI response
- [ ] /coding-practice Judge0 works
- [ ] /job-hunter shows 1,800+ jobs
- [ ] Razorpay checkout modal opens
- [ ] Browser cache cleared (Ctrl+Shift+R on all URLs)
- [ ] Two browser windows prepared (Admin + Student)
- [ ] Fallback screenshots ready

---

## Session Isolation for Demos

**CRITICAL:** Don't mix Admin and Student sessions in the same browser.

**Setup:**
- **Window A (Admin):** charvakit@gmail.com -> /college/admin/dashboard
- **Window B (Student):** ravi.kumar@acet-demo.edu.in -> /student/dashboard

Use two separate browser windows (or one regular + one incognito).

---

## Emergency Fallback

If live demo fails:

1. **Screenshots backup:** See `DEMO_SCREENSHOTS/` folder
2. **Video walkthrough:** See `DEMO_VIDEO.mp4`
3. **API fallback:** https://acet.charvakit.com/demo (5 live demos, no login)
4. **Pitch without tech:** Use DEMO_SCRIPT.md verbally with screenshots

---

## Pricing Quick Reference

| Plan | Price | Who | What |
|---|---|---|---|
| Free | Rs 0 | Everyone | 3 kits/month, 5 jobs/month, basic coding |
| Student Pro | Rs 199/month | Individual students | Unlimited kits, jobs, AI coach, coding, mock drives, certificates |
| College Pilot | Rs 499/student/semester | Colleges | Everything in Pro + TPO dashboard, analytics, bulk onboarding, white-label |

**Rs 499 replaces Rs 20,000-30,000/semester of tools.**
'@

$utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText("$PWD\DEMO_URLS.md", $demoUrls, $utf8NoBom)
Write-Host "✅ DEMO_URLS.md created" -ForegroundColor Green
Write-Host "  Size: $([math]::Round((Get-Item DEMO_URLS.md).Length/1KB, 1)) KB"
Write-Host "  Lines: $((Get-Content DEMO_URLS.md).Count)"
---

## Coaching Center Portal (Session 152-157)

### Local Testing
- **Allen Career Institute (Growth)**: `http://allen.localhost:8099/coaching/login`
  - Admin: `admin@allen.coach.com`
- **Career Power (Starter)**: `http://careerpower.localhost:8099/coaching/login`
  - Admin: `admin@careerpower.coach.com`

### Key Routes (after login)
| Route | Purpose |
|---|---|
| `/coaching/admin/dashboard` | Center dashboard (students, batches, plan) |
| `/coaching/admin/students/import` | CSV student import (gated by plan) |
| `/coaching/admin/batches/new` | Create batch (gated by plan) |
| `/coaching/admin/analytics` | Cohort performance & readiness |
| `/coaching/admin/upgrade` | Plan comparison & upgrade |

### Production (after Render DB seed)
- **Allen**: `https://allen.charvakit.com/coaching/login`
- **Career Power**: `https://careerpower.charvakit.com/coaching/login`

---

## Session 162: Public Coaching Landing Page
- **/for-coaching** — Public marketing page for coaching centers (plans Starter Rs 2,999 / Growth Rs 7,999 / Enterprise Rs 19,999, 14-day trial, live demo portal links)
- **Live demo admin logins** (production, no DNS changes needed):
  - Allen: `https://charvakit-website.onrender.com/coaching/login?center=allen` (`charvakit@gmail.com`)
  - Career Power: `https://charvakit-website.onrender.com/coaching/login?center=careerpower` (`hr@charvakit.com`)
- **Live demo student logins**:
  - Allen: `https://charvakit-website.onrender.com/coaching/student/login?center=allen` (`ravi.kumar@allen-demo.com` / `priya.sharma@allen-demo.com`)
  - Career Power: `https://charvakit-website.onrender.com/coaching/student/login?center=careerpower` (`amit.verma@cp-demo.com` / `neha.gupta@cp-demo.com`)
