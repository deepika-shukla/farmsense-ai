# FarmSense AI - Deployment Guide

## Quick Deploy to Google Cloud Run

### Prerequisites

1. **Google Cloud Account** with billing enabled
   - Create project at: https://console.cloud.google.com/
   - Enable billing: https://cloud.google.com/billing/docs/how-to/modify-project

2. **Install Google Cloud SDK**
   ```bash
   # macOS
   brew install --cask google-cloud-sdk
   
   # Or download from: https://cloud.google.com/sdk/docs/install
   ```

3. **Gemini API Key** (free)
   - Get one at: https://aistudio.google.com/app/apikey

### Step-by-Step Deployment

**1. Initialize Google Cloud**
```bash
# Login to Google Cloud
gcloud auth login

# Set your project ID
export GOOGLE_CLOUD_PROJECT="your-project-id-here"
gcloud config set project $GOOGLE_CLOUD_PROJECT

# Enable required APIs
gcloud services enable run.googleapis.com cloudbuild.googleapis.com
```

**2. Make deployment script executable**
```bash
chmod +x deploy.sh
```

**3. Deploy to Cloud Run**
```bash
./deploy.sh
```

When prompted, enter your Gemini API key from step 3 of prerequisites.

The script will:
- Build a Docker container image
- Push it to Google Container Registry
- Deploy to Cloud Run in `asia-southeast1`
- Configure environment variables
- Return your public deployment URL

**4. Get your deployment URL**

After deployment completes, you'll see:
```
✅ Deployment Complete!
==================================
🌐 Service URL: https://farmsense-ai-xxx-uc.a.run.app
📖 API Docs: https://farmsense-ai-xxx-uc.a.run.app/docs
✅ Health: https://farmsense-ai-xxx-uc.a.run.app/health

📋 Copy this URL for your submission:
  https://farmsense-ai-xxx-uc.a.run.app
==================================
```

**5. Test your deployment**
```bash
# Replace with your actual URL
SERVICE_URL="https://farmsense-ai-xxx-uc.a.run.app"

# Health check
curl $SERVICE_URL/health

# Test chat
curl -X POST $SERVICE_URL/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What are common rice diseases in India?"}'
```

---

## Manual Deployment (Alternative)

If you prefer manual control:

```bash
# 1. Set variables
PROJECT_ID="your-project-id"
REGION="asia-southeast1"
SERVICE_NAME="farmsense-ai"
API_KEY="your-gemini-api-key"

# 2. Build image
gcloud builds submit --tag gcr.io/${PROJECT_ID}/${SERVICE_NAME}

# 3. Deploy
gcloud run deploy ${SERVICE_NAME} \
  --image gcr.io/${PROJECT_ID}/${SERVICE_NAME} \
  --platform managed \
  --region ${REGION} \
  --allow-unauthenticated \
  --set-env-vars "GOOGLE_API_KEY=${API_KEY},GOOGLE_GENAI_USE_VERTEXAI=0" \
  --memory 512Mi \
  --cpu 1

# 4. Get URL
gcloud run services describe ${SERVICE_NAME} \
  --platform managed \
  --region ${REGION} \
  --format 'value(status.url)'
```

---

## Troubleshooting

### "Permission denied" error
```bash
# Grant Cloud Build permissions
gcloud projects add-iam-policy-binding $GOOGLE_CLOUD_PROJECT \
  --member=serviceAccount:$(gcloud projects describe $GOOGLE_CLOUD_PROJECT \
  --format="value(projectNumber)")@cloudbuild.gserviceaccount.com \
  --role=roles/run.admin

gcloud iam service-accounts add-iam-policy-binding \
  $(gcloud projects describe $GOOGLE_CLOUD_PROJECT \
  --format="value(projectNumber)")-compute@developer.gserviceaccount.com \
  --member=serviceAccount:$(gcloud projects describe $GOOGLE_CLOUD_PROJECT \
  --format="value(projectNumber)")@cloudbuild.gserviceaccount.com \
  --role=roles/iam.serviceAccountUser
```

### "API not enabled" error
```bash
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

### Service returns 500 errors
Check logs:
```bash
gcloud run services logs read farmsense-ai --region asia-southeast1
```

Common fixes:
- Verify `GOOGLE_API_KEY` is set correctly
- Ensure `GOOGLE_GENAI_USE_VERTEXAI=0` is set
- Check Cloud Run has enough memory (min 512Mi)

---

## Cost Estimation

Cloud Run pricing (as of March 2026):
- **Free tier:** 2M requests/month
- **Compute:** ~$0.00002400/vCPU-second
- **Memory:** ~$0.00000250/GiB-second
- **Requests:** $0.40 per million

**Example costs:**
- 10,000 requests/day (~1 second each, 512MB): **~$3/month**
- 100,000 requests/day: **~$30/month**

Gemini API (free tier):
- 1,500 requests/day free
- $0.075 per 1M input tokens thereafter

**Total estimated cost for hackathon demo: $0** (within free tiers)

---

## Updating Your Deployment

```bash
# Make code changes, then:
./deploy.sh
```

The script will rebuild and redeploy automatically.

---

## Deleting the Service

```bash
gcloud run services delete farmsense-ai --region asia-southeast1
```

---

## Production Considerations

For production deployment, add:

1. **Custom domain**
   ```bash
   gcloud run domain-mappings create --service farmsense-ai \
     --domain api.farmsense.ai --region asia-southeast1
   ```

2. **Secret Manager** (instead of env vars)
   ```bash
   echo -n "your-api-key" | gcloud secrets create gemini-api-key --data-file=-
   ```

3. **Load balancing & CDN**
4. **VPC connector** for AlloyDB access
5. **Cloud Armor** for DDoS protection
6. **Monitoring & alerting** with Cloud Monitoring
