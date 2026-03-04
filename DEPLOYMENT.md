# SmartTrackAI Deployment Guide

Your code is fully prepared for production deployment! I've fixed the build errors in the Next.js frontend, updated the Backend and AI Engine to support production URLs, and created an infrastructure blueprint.

Follow these 3 simple steps to get your app live.

## Step 1: Push to GitHub
If your code isn't on GitHub yet, you need to push it. Both Vercel and Render deploy automatically from GitHub.
```bash
git add .
git commit -m "Prepare for production deployment"
git push origin main
```

## Step 2: Deploy Backend & Database to Render
We will deploy the PostgreSQL DB, the NestJS Backend, and the FastAPI AI Engine to Render first so we can get their live URLs.

1. Go to [Render Dashboard](https://dashboard.render.com).
2. Click **New +** and select **Blueprint**.
3. Connect your GitHub repository.
4. Render will automatically detect the `render.yaml` file I created in your project root.
5. Click **Apply**. Render will start spinning up the Database, AI Engine, and Backend.
6. Once deployed, note down the URLs provided by Render for your **Backend** and your **AI Engine**.

## Step 3: Deploy Frontend to Vercel
Now that your API layer is live, we connect Vercel to it.

1. Go to [Vercel Dashboard](https://vercel.com/dashboard).
2. Click **Add New** → **Project**.
3. Import your GitHub repository.
4. **Important**: Change the Framework Preset to **Next.js** (it usually detects this automatically).
5. Open the **Environment Variables** section and add:
   - Name: `NEXT_PUBLIC_API_URL`
   - Value: `[Your Render Backend URL from Step 2]`
6. Click **Deploy**.

## Final Step: Connect Them Together
Once Vercel gives you your live frontend URL (e.g., `https://smarttrackai.vercel.app`), you need to tell your Render backend to accept traffic from it.

1. Go back to your [Render Dashboard](https://dashboard.render.com).
2. Open your **Backend Web Service**.
3. Go to **Environment** and update the `ALLOWED_ORIGINS` variable. Set it to your exact Vercel URL.
4. Do the same for your **AI Engine Web Service**.
5. Render will automatically restart your services with the new security rules.

**You're done! Your app is now live and ready for real users.**
