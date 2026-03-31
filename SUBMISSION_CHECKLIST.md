# Hack2Skills Submission Checklist

## ✅ What You Need to Submit

### 1. Cloud Run Deployment Link
**Status:** ⏳ To be completed

**Steps:**
1. Get a Gemini API key from: https://aistudio.google.com/app/apikey
2. Create a Google Cloud project at: https://console.cloud.google.com/
3. Install Google Cloud SDK: `brew install --cask google-cloud-sdk` (macOS)
4. Run deployment:
   ```bash
   cd "/Users/deeshuk2/Desktop/gen ai apac project"
   ./deploy.sh
   ```
5. Copy the deployment URL that appears at the end
6. Paste it into the submission form

**Expected URL format:**
```
https://farmsense-ai-xxx-uc.a.run.app
```

### 2. Final Project PPT (PDF, max 5MB)
**Status:** ⏳ To be created

**Option A: Convert the markdown presentation**
1. Open `PRESENTATION.md` in this folder
2. Use one of these tools to convert to PowerPoint/PDF:
   - **Online:** https://www.markdowntopdf.com/
   - **VS Code Extension:** Install "Markdown PDF" extension
   - **Command line (if you have pandoc):**
     ```bash
     pandoc PRESENTATION.md -t beamer -o FarmSense_AI_Presentation.pdf
     ```
3. Or manually create slides in PowerPoint/Google Slides using the content

**Option B: Use Google Slides**
1. Create a new presentation at: https://slides.google.com/
2. Copy content from `PRESENTATION.md` 
3. Add the required sections (see below)
4. Export as PDF: File → Download → PDF

**Required Slides (from your attachments):**
- ✅ Title & Team
- ✅ Problem Statement
- ✅ How is it different from existing ideas?
- ✅ How will it solve the problem?
- ✅ USP (Unique Selling Proposition)
- ✅ List of features
- ✅ Process flow diagram / Use-case diagram
- ✅ Technologies used (ADK, MCP, AlloyDB AI)
- ✅ Prototype screenshots

**Screenshots to include:**
1. API documentation at `/docs`
2. Health check response
3. Sample chat request/response
4. Cloud Run deployment dashboard
5. Project structure/code samples

---

## 📸 Quick Screenshots Guide

**Before deploying**, take these screenshots:

**1. Local API Documentation**
- Go to: http://localhost:8000/docs
- Screenshot the full Swagger UI showing endpoints

**2. Health Check**
```bash
curl http://localhost:8000/health | jq
```
- Screenshot the terminal output

**3. Project Structure**
```bash
tree -L 2 -I 'venv|__pycache__|*.pyc'
```
- Screenshot showing the clean folder structure

**After deploying**, take these screenshots:

**4. Cloud Run Service Dashboard**
- Go to: https://console.cloud.google.com/run
- Click on your `farmsense-ai` service
- Screenshot showing: URL, status, metrics

**5. Live API Response**
```bash
curl https://your-url.run.app/health
```
- Screenshot the successful response

**6. Cloud Run Logs** (optional but impressive)
- In the Cloud Run console, click "LOGS"
- Screenshot showing successful requests

---

## 🎯 Deployment Steps (Detailed)

### Prerequisites Check
- [ ] Google Cloud account created
- [ ] Billing enabled on project
- [ ] gcloud CLI installed
- [ ] Gemini API key obtained

### Deployment
```bash
# 1. Navigate to project
cd "/Users/deeshuk2/Desktop/gen ai apac project"

# 2. Login to Google Cloud
gcloud auth login

# 3. Set your project
export GOOGLE_CLOUD_PROJECT="your-project-id"
gcloud config set project $GOOGLE_CLOUD_PROJECT

# 4. Enable APIs
gcloud services enable run.googleapis.com cloudbuild.googleapis.com

# 5. Run deployment script
./deploy.sh

# When prompted, enter your Gemini API key
```

### Verification
```bash
# Replace with your actual URL
SERVICE_URL=$(gcloud run services describe farmsense-ai \
  --region asia-southeast1 \
  --format 'value(status.url)')

# Test health endpoint
curl $SERVICE_URL/health

# Test chat endpoint
curl -X POST $SERVICE_URL/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "My rice leaves have yellow spots"}'

# Open API docs in browser
open $SERVICE_URL/docs
```

---

## 📄 Creating the PDF

### Option 1: Markdown to PDF (Recommended)

**Using VS Code:**
1. Install extension: "Markdown PDF" by yzane
2. Open `PRESENTATION.md`
3. Right-click → "Markdown PDF: Export (pdf)"
4. Save as `FarmSense_AI_Presentation.pdf`

**Using Pandoc (if installed):**
```bash
pandoc PRESENTATION.md -o FarmSense_AI_Presentation.pdf \
  --pdf-engine=xelatex \
  -V geometry:margin=1in
```

### Option 2: Google Slides → PDF

1. Go to https://slides.google.com
2. Create new presentation
3. Add slides covering all 17 sections from `PRESENTATION.md`
4. Insert screenshots
5. File → Download → PDF Document

### Option 3: PowerPoint → PDF

1. Open PowerPoint
2. Create slides from `PRESENTATION.md` content
3. Add diagrams and screenshots
4. File → Export → PDF

**Tip:** Use the architecture diagrams from the markdown (they're in ASCII art format) — you can beautify them using tools like https://asciiflow.com/

---

## ⚡ Quick Start (If You're Short on Time)

**Fastest path to submission:**

```bash
# 1. Deploy to Cloud Run (10 minutes)
cd "/Users/deeshuk2/Desktop/gen ai apac project"
gcloud auth login
export GOOGLE_CLOUD_PROJECT="your-project-id"
gcloud config set project $GOOGLE_CLOUD_PROJECT
gcloud services enable run.googleapis.com cloudbuild.googleapis.com
./deploy.sh
# → Copy the URL that appears

# 2. Create PDF (5 minutes)
# Option A: Use online converter
open https://www.markdowntopdf.com/
# Upload PRESENTATION.md, download PDF

# Option B: Screenshot Google Slides
# Open PRESENTATION.md, copy key points to slides, export PDF

# 3. Submit!
# Paste Cloud Run URL + upload PDF
```

**Total time: ~15 minutes** ⚡

---

## 🎤 Demo Script (For Presentation)

**If you need to present live:**

**1. Introduction (1 min)**
- "FarmSense AI empowers 500M APAC farmers with multilingual Gen AI"
- "Built on Google ADK, MCP, AlloyDB AI"

**2. Problem Demo (1 min)**
- "Farmer Rajesh in Tamil Nadu — rice crop has yellow spots"
- "Speaks Tamil, low literacy, no internet access to experts"

**3. Solution Demo (2 min)**
- Show live API at [your-url]/docs
- Execute `/chat` endpoint with: "My rice leaves have yellow spots"
- Show the response with diagnosis + treatment

**4. Technical Deep-Dive (2 min)**
- Show architecture diagram
- Explain ADK multi-agent design
- Explain MCP tool protocol
- Show AlloyDB AI vector search

**5. Impact & Scale (1 min)**
- 500M+ farmers, 15+ languages
- $50B+ prevented crop losses
- Cloud Run scales infinitely

**6. Q&A (3 min)**

**Total: 10 minutes**

---

## 📋 Final Checklist

Before submitting:
- [ ] Cloud Run deployment successful
- [ ] Deployment URL opens and shows `/docs`
- [ ] Health check endpoint returns `{"status":"ok"}`
- [ ] PDF presentation created (max 5MB)
- [ ] PDF includes all required sections
- [ ] PDF includes screenshots of prototype
- [ ] PDF includes architecture diagrams
- [ ] PDF includes technology stack details
- [ ] Team names added to presentation
- [ ] Contact info added to presentation

**Good luck!** 🚀🌾
