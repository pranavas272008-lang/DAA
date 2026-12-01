# 🌐 24/7 Online Deployment Guide: 3D Queue Manager

To run this application online **all the time** so that anyone (professors, evaluators, teammates) can access it 24/7 from any device:

---

## 🏆 Option 1: Render.com (Recommended — 100% Free Forever, 24/7)

Render provides a **free cloud container service** that builds directly from GitHub and keeps your app online 24/7 with a public `https://...onrender.com` link.

### Step-by-Step Instructions:

1. **Push your project to GitHub:**
   - Create a new repository on [github.com](https://github.com) (e.g. `3d-queue-manager`).
   - Push this folder to your repository:
     ```bash
     git init
     git add .
     git commit -m "Production ready 3D Queue Manager"
     git branch -M main
     git remote add origin https://github.com/YOUR_USERNAME/3d-queue-manager.git
     git push -u origin main
     ```

2. **Connect to Render:**
   - Go to [render.com](https://render.com) and sign up / log in with your GitHub account.
   - Click **"New +"** in the top navigation and select **"Web Service"**.
   - Select your `3d-queue-manager` repository from the list.

3. **Configure the Web Service:**
   - **Name:** `3d-queue-manager` (or any custom name)
   - **Language / Runtime:** **Docker** (Render will automatically detect the root `Dockerfile` we created)
   - **Region:** Any region close to you (e.g. Singapore, Oregon, Frankfurt)
   - **Instance Type:** **Free ($0/month)**
   - Click **"Create Web Service"**.

4. **Done!**
   - Render will build the React frontend, start the FastAPI server, and give you a permanent public URL:
     ```
     https://3d-queue-manager.onrender.com
     ```
   - **It runs 24/7 online automatically.** Any future code commits pushed to GitHub will auto-deploy.

---

## 🚂 Option 2: Railway.app (Alternative 1-Click Cloud)

1. Go to [railway.app](https://railway.app) and sign in with GitHub.
2. Click **"New Project"** $\rightarrow$ **"Deploy from GitHub repo"**.
3. Select your `3d-queue-manager` repository.
4. Railway will automatically build and assign a permanent public domain (e.g. `https://3d-queue-manager.up.railway.app`).

---

## ⚡ Option 3: Instant Public Online Link (From Your Computer Right Now)

If you need a live public link immediately without pushing to GitHub first:

1. Double-click **`start-online.bat`** in the project folder.
2. It starts your application and generates an instant public HTTPS URL via localtunnel:
   ```
   your url is: https://funny-printers-share.loca.lt
   ```
3. Share that link with anyone — it connects directly to your live app over the internet.
