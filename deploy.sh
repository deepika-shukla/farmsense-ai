#!/bin/bash
# FarmSense AI - Google Cloud Run Deployment Script

set -e

echo "🌾 FarmSense AI - Cloud Run Deployment"
echo "======================================"
echo ""

# Configuration
PROJECT_ID="${GOOGLE_CLOUD_PROJECT:-your-gcp-project-id}"
REGION="${GOOGLE_CLOUD_LOCATION:-asia-southeast1}"
SERVICE_NAME="farmsense-ai"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ Error: gcloud CLI is not installed."
    echo "   Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if project ID is set
if [ "$PROJECT_ID" = "your-gcp-project-id" ]; then
    echo "❌ Error: Please set GOOGLE_CLOUD_PROJECT environment variable"
    echo "   export GOOGLE_CLOUD_PROJECT=your-actual-project-id"
    exit 1
fi

echo "📦 Project: $PROJECT_ID"
echo "🌏 Region: $REGION"
echo "🚀 Service: $SERVICE_NAME"
echo ""

# Prompt for API key
read -p "Enter your GOOGLE_API_KEY (from aistudio.google.com): " API_KEY
if [ -z "$API_KEY" ]; then
    echo "❌ Error: API key is required"
    exit 1
fi

echo ""
echo "Step 1/4: Building Docker image..."
gcloud builds submit --tag "${IMAGE_NAME}" --project="${PROJECT_ID}"

echo ""
echo "Step 2/4: Deploying to Cloud Run..."
gcloud run deploy "${SERVICE_NAME}" \
  --image "${IMAGE_NAME}" \
  --platform managed \
  --region "${REGION}" \
  --allow-unauthenticated \
  --set-env-vars "GOOGLE_API_KEY=${API_KEY},GOOGLE_GENAI_USE_VERTEXAI=0,GEMINI_MODEL=gemini-2.0-flash" \
  --memory 512Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 10 \
  --project "${PROJECT_ID}"

echo ""
echo "Step 3/4: Getting deployment URL..."
SERVICE_URL=$(gcloud run services describe "${SERVICE_NAME}" \
  --platform managed \
  --region "${REGION}" \
  --format 'value(status.url)' \
  --project "${PROJECT_ID}")

echo ""
echo "✅ Deployment Complete!"
echo "=================================="
echo "🌐 Service URL: ${SERVICE_URL}"
echo "📖 API Docs: ${SERVICE_URL}/docs"
echo "✅ Health: ${SERVICE_URL}/health"
echo ""
echo "Test it:"
echo "  curl ${SERVICE_URL}/health"
echo ""
echo "📋 Copy this URL for your submission:"
echo "  ${SERVICE_URL}"
echo "=================================="
