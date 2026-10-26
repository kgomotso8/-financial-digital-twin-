# Financial Digital Twin – Shipping Instructions

## Overview
This repository contains a Streamlit‑based financial‑digital‑twin application that provides:
- Emoji‑free UI
- Voice ↔ text interaction (speech‑recognition & text‑to‑speech)
- Multilingual UI
- Document upload, analysis and export to **PDF** or **Word**
- Time‑aware greeting & user memory
- Core financial‑advisor modules (Brain, ML, RL, Grocery, Wealth, RAG, Canvas)

The app is now containerized with a **Dockerfile** (see `Dockerfile` at the repo root).  Below are the steps to build, run, and optionally push the image to a container registry.

---

## 1️⃣ Build the Docker Image
```powershell
# From the repository root
docker build -t financial-digital-twin:latest .
```
- The build uses the lightweight `python:3.11-slim` base image.
- All Python dependencies are installed from `requirements.txt`.
- The `frontend/app.py` entry‑point runs Streamlit on port **8501**.

---

## 2️⃣ Run the Container Locally
```powershell
docker run -d \
    --name fdt-instance \
    -p 8501:8501 \
    -e STREAMLIT_SERVER_HEADLESS=true \
    financial-digital-twin:latest
```
- The container will be reachable at `http://localhost:8501`.
- The `-d` flag runs it detached; use `docker logs -f fdt-instance` to view logs.

### Stop / Remove
```powershell
docker stop fdt-instance && docker rm fdt-instance
```
---

## 3️⃣ (Optional) Push to a Registry
If you want to deploy to a cloud service (e.g., Azure Container Apps, GCP Cloud Run, Railway), push the image to a registry you control.
```powershell
# Tag for the registry (replace <registry>/<repo> accordingly)
docker tag financial-digital-twin:latest <registry>/<repo>:v1.0.0

docker push <registry>/<repo>:v1.0.0
```
- For Azure: `az acr login --name <registry>` then push.
- For GCP: `gcloud auth configure-docker` then push.

---

## 4️⃣ Deploy to a Cloud Service (quick examples)
### Azure Container Apps
```powershell
az containerapp create \
  --name financial-digital-twin \
  --resource-group MyRG \
  --environment MyEnv \
  --image <registry>/<repo>:v1.0.0 \
  --ingress external \
  --target-port 8501
```
### Google Cloud Run
```powershell
gcloud run deploy financial-digital-twin \
  --image <registry>/<repo>:v1.0.0 \
  --platform managed \
  --port 8501 \
  --allow-unauthenticated
```
### Railway (web UI)
- Create a new project → “Deploy from Dockerfile” → Connect the repo → Railway will auto‑build and expose a URL.

---

## 5️⃣ Verify the Deployment
Open the public URL provided by your platform (or `http://localhost:8501` locally) and confirm:
- No emojis appear.
- Voice tab works (microphone permission is required).
- Document upload and export functions generate PDF/DOCX files.
- Language selector changes UI strings.

---

## 6️⃣ Next‑Step Ideas
- Add a CI/CD pipeline (GitHub Actions) to build & push automatically on each push.
- Configure HTTPS and a custom domain.
- Persist user memory in a database (e.g., PostgreSQL) instead of `st.session_state`.
- Scale the container with a managed service (Azure Container Apps Scale‑out, Cloud Run *max‑instances*).

---

**All set!** You now have a reproducible, containerized deployment of the financial digital twin ready for production or further enhancement.
