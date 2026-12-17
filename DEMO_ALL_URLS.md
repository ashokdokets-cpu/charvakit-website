# Charvak — Master Demo URLs & Credentials (Colleges + College Students + Coaching Centers + Coaching Students)

## LOCAL (uvicorn http://127.0.0.1:8099)

### Colleges
- Main: http://localhost:8099/
- For Colleges: http://localhost:8099/for-colleges
- ACCET admin: http://acet.localhost:8099/college/login
- ACCET dashboard: http://acet.localhost:8099/college/admin/dashboard
- ACCET analytics: http://acet.localhost:8099/college/admin/analytics
- ACCET upgrade: http://acet.localhost:8099/college/admin/upgrade
- ACCET billing: http://acet.localhost:8099/college/admin/billing
- ACCET students: http://acet.localhost:8099/college/students
- ACCET NAAC export: http://acet.localhost:8099/college/admin/export/naac
- GEC admin: http://gec.localhost:8099/college/login
- SVR admin: http://svr.localhost:8099/college/login

### College Students
- Login: http://acet.localhost:8099/college/login
- Dashboard: http://acet.localhost:8099/student/dashboard
- Upgrade: http://acet.localhost:8099/student/upgrade
- Coding practice: http://acet.localhost:8099/coding-practice
- Job hunter: http://acet.localhost:8099/job-hunter
- AI Tutor: http://acet.localhost:8099/ai-tutor
- Interview prep: http://acet.localhost:8099/interview-prep
- Student suite: http://acet.localhost:8099/college/student-suite

### Coaching Centers
- For Coaching: http://localhost:8099/for-coaching
- Allen admin: http://allen.localhost:8099/coaching/login (or http://localhost:8099/coaching/login?center=allen)
- Allen dashboard: http://allen.localhost:8099/coaching/admin/dashboard
- Allen analytics: http://allen.localhost:8099/coaching/admin/analytics
- Allen upgrade: http://allen.localhost:8099/coaching/admin/upgrade
- Allen import: http://allen.localhost:8099/coaching/admin/students/import
- Career Power admin: http://careerpower.localhost:8099/coaching/login

### Coaching Students
- Allen student login: http://allen.localhost:8099/coaching/student/login
- Allen student dashboard: http://allen.localhost:8099/coaching/student/dashboard
- Allen student upgrade: http://allen.localhost:8099/coaching/student/upgrade
- Career Power student login: http://careerpower.localhost:8099/coaching/student/login

### Local Emails
- College admins: charvakit@gmail.com
- College students: ravi.kumar@acet-demo.edu.in, priya.sharma@acet-demo.edu.in, suresh.reddy@acet-demo.edu.in
- Allen admin: admin@allen.coach.com
- Career Power admin: admin@careerpower.coach.com
- Allen students: ravi.kumar@allen-demo.com, priya.sharma@allen-demo.com, suresh.reddy@allen-demo.com
- Career Power students: amit.verma@cp-demo.com, neha.gupta@cp-demo.com

## PRODUCTION (https://charvakit-website.onrender.com)

### Main
- Home: https://charvakit-website.onrender.com/
- Pricing: https://charvakit-website.onrender.com/pricing
- For Colleges: https://charvakit-website.onrender.com/for-colleges
- For Coaching: https://charvakit-website.onrender.com/for-coaching
- Demos: https://charvakit-website.onrender.com/demo

### Colleges
- ACCET admin: https://acet.charvakit.com/college/login
- ACCET dashboard: https://acet.charvakit.com/college/admin/dashboard
- ACCET analytics: https://acet.charvakit.com/college/admin/analytics
- ACCET upgrade: https://acet.charvakit.com/college/admin/upgrade
- ACCET billing: https://acet.charvakit.com/college/admin/billing
- ACCET students: https://acet.charvakit.com/college/students
- ACCET NAAC export: https://acet.charvakit.com/college/admin/export/naac
- GEC admin: https://gec.charvakit.com/college/login
- SVR admin: https://svr.charvakit.com/college/login

### College Students
- Login: https://acet.charvakit.com/college/login
- Dashboard: https://acet.charvakit.com/student/dashboard
- Upgrade: https://acet.charvakit.com/student/upgrade
- Coding practice: https://acet.charvakit.com/coding-practice
- Job hunter: https://acet.charvakit.com/job-hunter
- AI Tutor: https://acet.charvakit.com/ai-tutor
- Interview prep: https://acet.charvakit.com/interview-prep
- Student suite: https://acet.charvakit.com/college/student-suite

### Coaching Centers (no DNS changes needed — use ?center=)
- For Coaching: https://charvakit-website.onrender.com/for-coaching
- Allen admin: https://charvakit-website.onrender.com/coaching/login?center=allen
- Allen dashboard: https://charvakit-website.onrender.com/coaching/admin/dashboard
- Allen analytics: https://charvakit-website.onrender.com/coaching/admin/analytics
- Allen upgrade: https://charvakit-website.onrender.com/coaching/admin/upgrade
- Allen import: https://charvakit-website.onrender.com/coaching/admin/students/import
- Career Power admin: https://charvakit-website.onrender.com/coaching/login?center=careerpower
- Career Power dashboard: https://charvakit-website.onrender.com/coaching/admin/dashboard

### Coaching Students
- Allen login: https://charvakit-website.onrender.com/coaching/student/login?center=allen
- Allen dashboard: https://charvakit-website.onrender.com/coaching/student/dashboard?center=allen
- Allen upgrade: https://charvakit-website.onrender.com/coaching/student/upgrade?center=allen
- Career Power login: https://charvakit-website.onrender.com/coaching/student/login?center=careerpower

### Production Emails
- College admins: charvakit@gmail.com
- College students: ravi.kumar@acet-demo.edu.in, priya.sharma@acet-demo.edu.in
- Allen admin: charvakit@gmail.com
- Career Power admin: hr@charvakit.com
- Allen students: ravi.kumar@allen-demo.com, priya.sharma@allen-demo.com, suresh.reddy@allen-demo.com
- Career Power students: amit.verma@cp-demo.com, neha.gupta@cp-demo.com

## Magic Link Notes
- Local: magic link prints in uvicorn terminal.
- Production: magic link prints in Render -> Logs (`[MAGIC LINK]`, `[ADMIN MAGIC LINK]`, `[COACHING MAGIC LINK]`, `[COACHING STUDENT MAGIC LINK]`).
- Coaching on onrender.com/localhost without subdomain: include `?center=<slug>`.
