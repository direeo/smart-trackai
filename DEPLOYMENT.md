# The Ultimate 100% Free Deployment Guide

This guide uses a completely free, "no credit card required" modern serverless stack:
- **Database:** Neon.tech (Serverless PostgreSQL)
- **AI Engine:** Hugging Face Spaces (Free Python AI Containers)
- **Backend API:** Vercel (Serverless Node.js Functions)
- **Frontend UI:** Vercel (Next.js)

I have updated your codebase with a `Dockerfile` for Hugging Face, and a specialized `api/index.ts` serverless wrapper so your NestJS Backend can run on Vercel!

Follow these exact steps carefully.

---

## Step 1: Push the New Configurations to GitHub
Make sure all of my recent changes are pushed to your `smart-trackai` repository:
```bash
git add .
git commit -m "Configure 100% free serverless deployment"
git push origin main
```

---

## Step 2: Get a Free Database (Neon.tech)
1. Go to [Neon.tech](https://neon.tech) and sign up/log in.
2. Click **Create Project**.
3. Name it `smarttrackai`, select the Postgres version (usually 15 or 16), and click **Create**.
4. You will immediately be shown a **Connection String** (it looks like `postgres://user:password@hostname...`).
5. **Copy this Database URL** and save it somewhere temporarily!

---

## Step 3: Deploy the AI Engine (Hugging Face)
Hugging Face Spaces is a free platform dedicated entirely to running Python AI apps.

1. Go to [Hugging Face Spaces](https://huggingface.co/spaces) and log in.
2. Click **Create new Space**.
3. Fill out the details:
   - **Space Name:** `smarttrackai-engine`
   - **License:** Openrail or MIT
   - **Select the Space SDK:** Choose **Docker** (Blank)
   - **Space Hardware:** *Free*
4. Click **Create Space**.
5. Once inside your new empty Space, we need to upload the AI code.
   - You can either clone the Hugging Face repo and copy the contents of your `ai-engine` folder into it, OR click "Add file" -> "Upload files" on the Hugging Face site and upload everything inside your `ai-engine` folder (including the `Dockerfile` I made).
6. Once the files are uploaded (especially the Dockerfile), Hugging Face will automatically "Build" and start your FastAPI server!
7. **Copy your Space URL**. It usually looks like: `https://yourusername-smarttrackai-engine.hf.space`.

---

## Step 4: Deploy the Backend (Vercel)
We will now deploy your NestJS API code to Vercel as a Serverless Function.

1. Go to your [Vercel Dashboard](https://vercel.com/dashboard).
2. Click **Add New** → **Project**.
3. Import your `smart-trackai` GitHub repository.
4. **IMPORTANT: Change the Root Directory**
   - Under "Root Directory", click **Edit** and select the `/backend` folder.
5. In the **Environment Variables** section, add these three:
   - Name: `DATABASE_URL`  |  Value: `[Your Neon.tech Connection String from Step 2]`
   - Name: `AI_ENGINE_URL` |  Value: `[Your Hugging Face Space URL from Step 3]`
   - Name: `JWT_SECRET`    |  Value: `my-super-secret-key-for-prod-123`
6. Click **Deploy**.
7. Once finished, **Copy your Backend URL** (e.g., `https://smarttrackai-backend.vercel.app`).

---

## Step 5: Deploy the Frontend (Vercel)
Last step! We deploy the visual dashboard and point it to your Vercel Backend.

1. Go to your [Vercel Dashboard](https://vercel.com/dashboard) again.
2. Click **Add New** → **Project**.
3. Import your `smart-trackai` GitHub repository again.
4. **IMPORTANT: Change the Root Directory**
   - Under "Root Directory", click **Edit** and select the `/frontend` folder.
5. In the **Environment Variables** section, add:
   - Name: `NEXT_PUBLIC_API_URL`
   - Value: `[Your Vercel Backend URL from Step 4]`
6. Click **Deploy**.

## Final Security Step
Once Vercel gives you your live Frontend URL (e.g., `https://smarttrackai-frontend.vercel.app`), go back to your **Backend project on Vercel**, go to Settings -> Environment Variables, and add one final variable:
- Name: `ALLOWED_ORIGINS`
- Value: `https://smarttrackai-frontend.vercel.app` (your exact Frontend URL)
Then trigger a quick "Redeploy" of the backend.

🎉 **You are completely done. That's a production-ready, fully separated architecture running 100% for free!**
