# SmartTrackAI Deployment Guide (Railway + Vercel)

Since Render requires a paid plan for some deployments, we have switched to **Railway.app** for the backend, which gives a solid $5 free monthly credit (enough to host this project for months). The frontend will still go on Vercel (100% free forever).

Follow these 3 simple steps to get your app live.

## Step 1: Ensure Code is Pushed to GitHub
If you haven't pushed the latest changes (where we removed `render.yaml` and added `railway.json`), run this in your terminal:
```bash
git add .
git commit -m "Switch backend deployment to Railway"
git push origin main
```

## Step 2: Deploy Backend & Database to Railway
We will deploy the PostgreSQL DB, the NestJS Backend, and the FastAPI AI Engine to Railway first so we can get their live URLs.

1. Go to [Railway Dashboard](https://railway.app/).
2. Click **New Project** → **Deploy from GitHub repo**.
3. Select your `smart-trackai` repository.
4. **Important**: Railway will detect the repository but we need to spin up 3 separate things inside it.
5. In your Railway project view, click **New** → **Database** → **Add PostgreSQL**.
6. Click **New** → **GitHub Repo** again, select `smart-trackai`. Before deploying:
   - Go to **Settings** → **Build**
   - Under **Root Directory**, type: `/ai-engine`
   - This spins up the AI Engine!
7. Click **New** → **GitHub Repo** a third time, select `smart-trackai`. Before deploying:
   - Go to **Settings** → **Build**
   - Under **Root Directory**, type: `/backend`
   - This spins up your NestJS Backend!
8. **Link the Database**: For the Backend service, go to **Variables**, and click **Add Reference** to link the `DATABASE_URL` to the Postgres database you just created.
9. For both the AI Engine and the Backend, go to their **Settings** → **Environment** and click **Generate Domain** to get their live internet URLs. Save these!

## Step 3: Deploy Frontend to Vercel
Now that your API layer is live on Railway, we connect Vercel to it.

1. Go to [Vercel Dashboard](https://vercel.com/dashboard).
2. Click **Add New** → **Project**.
3. Import your `smart-trackai` GitHub repository.
4. Open the **Environment Variables** section and add:
   - Name: `NEXT_PUBLIC_API_URL`
   - Value: `[Your Railway Backend URL you got in Step 2]`
5. Click **Deploy**.

## Final Step: Connect Them Together
Once Vercel gives you your live frontend URL (e.g., `https://smarttrackai.vercel.app`), you need to tell your Railway backend to accept traffic from it.

1. Go back to your [Railway Dashboard](https://railway.app/).
2. Open your **Backend** service.
3. Go to **Variables** and add a new one:
   - Name: `ALLOWED_ORIGINS`
   - Value: `https://smarttrackai.vercel.app` (your exact Vercel URL)
4. Do the exact same thing for your **AI Engine** service.
5. Railway will automatically restart your services with the new security rules.

**You're done! Your app is now live and ready for real users.**
