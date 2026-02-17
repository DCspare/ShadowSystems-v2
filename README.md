# 🎬 StreamVault Ecosystem (V2)
> **The Zero-Cost Enterprise Streaming Network**  
> *Turning "Always Free" Cloud Infrastructure into a Netflix-Scale Streaming Service.*

![Status](https://img.shields.io/badge/Status-V2_Blueprint-blue?style=for-the-badge) ![Infrastructure](https://img.shields.io/badge/Host-Oracle_OCI_ARM64-orange?style=for-the-badge) ![Cost](https://img.shields.io/badge/Monthly_Cost-%240.00-brightgreen?style=for-the-badge)
![Built With](https://img.shields.io/badge/Built_With-FastAPI_Python_GoLang-blueviolet?style=for-the-badge)
![Databases](https://img.shields.io/badge/Databases-MongoDB_Atlas_Upstash_Redis-red?style=for-the-badge)
![Deployment](https://img.shields.io/badge/Deployment-Docker_IDX-informational?style=for-the-badge)
---

## 📖 Executive Summary
StreamVault is a microservices-based **Content Delivery Network (CDN)** designed to host, index, and stream terabytes of video content using **Telegram** as unlimited backend storage and **Oracle Cloud (Free Tier)** as the high-speed delivery engine.

Unlike standard Telegram bots, StreamVault separates the **Application Logic** (Manager) from the **Heavy Lifting** (Worker Swarm), utilizing a custom **Nginx Slice Caching** layer to serve viral content directly from disk—saving bandwidth and preventing API bans.

---

## 🏗️ System Architecture
The system runs as a **Single-Node Docker Cluster** (Docker Compose) on an Oracle Ampere A1 server (4 vCPU, 24GB RAM). During development, we leverage **Google Project IDX** and **Cloud-Native Databases (MongoDB Atlas, Upstash Redis)**.

```mermaid
graph TD
    User(Web Visitor) --> Cloudflare
    Cloudflare --> Nginx(Nginx Gateway)
    
    subgraph "Oracle VPS (The Engine) / Google Project IDX"
        Nginx --> Cache[200GB SSD Cache (Local data/cache)]
        Nginx --> Frontend[Next.js Website]
        Nginx --> API[Manager API / FastAPI]
        
        API --> DB[(MongoDB Atlas)]
        API --> Redis[(Upstash Redis)]
        API --> Workers[Worker Swarm / Pyrogram]
    end
    
    Workers --> Telegram[(Telegram Cloud)]
    Workers --> Backup[(Abyss.to / Mirror)]
```

### 📂 Monorepo Structure
We use a unified codebase to manage both V2 (StreamVault) and Lite (ReadVault). All shared database schemas and utility functions reside in `/apps/shared` to promote code reuse and maintain architectural clarity.

```text
/
├── .github/                        # CI/CD Automation
│   └── workflows/
│       └── deploy.yml              # GitHub Actions (Auto-Deploy to Oracle/HF)
│
├── .gitignore                      # Git rules (Ignores .env, venv, node_modules)
├── .env                            # Local Secrets (Git Ignored)
├── AI_GENERATION_PROMPT.md         # The System Prompt for LLMs
├── docker-compose.dev.yml          # Our Potato Mode / IDX Development Orchestration
├── docker-compose.yml              # The Master Swarm Orchestration (Prod)
├── README.md                       # The Project Guide
├── OPERATOR_MANUAL.md              # Living document of operational commands and Curl tests
├── Survivors-Log.md                # A log of past failures and their fixes
│
├── apps/                           # MONOREPO APPS
│   ├── shared/                     # Global shared Python modules (schemas, utilities)
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── redis_service.py
│   │   ├── schemas.py
│   │   └── utils.py
│   │   
│   ├── gateway/                    # The Nginx Load Balancer
│   ├── manager/                    # The Brain (FastAPI + Manager Bot)
│   │   ├── core/                   # Configs
│   │   ├── routers/
│   │   ├── services/               # DB, Redis, Bot Manager services
│   │   ├── main.py                 # App Entry Point
│   │   └── Dockerfile
│   │
│   ├── stream-engine/              # The Muscle (Go Streaming)
│   ├── web/                        # The Face (Next.js Frontend)
│   ├── worker-manga/               # [ReadVault] Ingestion Worker
│   └── worker-video/               # [StreamVault] Heavy Worker
├── config/                         # External Configuration Files
│   └── workers/                    # Store for Session Strings (Safe Mount)
│
├── data/                           # MOUNTED VOLUMES (Data Persistence)
│   ├── cache/                      # 200GB Cache (Mapped to Nginx)
│   ├── mongo/                      # Database Files
│   ├── redis/                      # Redis Memory Dump
│   └── sessions/                   # Bot .session files
│
└── docs/                           # BLUEPRINT ARCHIVE
    └── v2_blueprint/
        ├── context_01_infrastructure.md
        ├── context_02_frontend_ux.md
        ├── context_03_telegram_logic.md
        ├── context_04_database.md
        ├── context_05_future_roadmap.md
        ├── context_06_admin_panel.md
        ├── context_07_franchise_model.md
        ├── context_08_monetization_ads.md
        ├── context_09_growth_survival.md
        ├── context_10_development_workflow.md
        ├── context_11_music_engine.md
        ├── context_11_music_engine.md
        ├── context_readvault.md
        └── Extra_Bot_Features.md
```
---

## ✅ Current Phase Status: Manager Core API Stable (v0.1.0)
The foundational Manager API (`apps/manager`) is stable and functional. It successfully integrates:
*   FastAPI endpoints (`/api/health`, `/api/init-db`, `/api/auth/guest`).
*   Cloud-native database connectivity (MongoDB Atlas & Upstash Redis).
*   Robust logging (masked credentials, `LOG_LEVEL` adaptive).
*   A custom `GatekeeperMiddleware` for security, compliant with the Duality Principle (DEV vs. PROD).
*   Correct CORS handling.
*   Containerization via Docker and orchestration via `docker-compose.dev.yml` for IDX.
*   Shared Python module integration via `/apps/shared`.

## 🗺️ Project Roadmap & Blueprints
The project documentation is split into specific architectural domains. **Refer to these files in the `docs/v2_blueprint/` folder before starting development.**

### **Phase 2: Oracle Cloud Migration (Active)**

#### 🧱 [Blueprint 2.1: Infrastructure & Backend](./docs/v2_blueprint/context_01_infrastructure.md)
> *The Engine Room.* Details the Docker Compose setup, Nginx Slice Caching rules, Prometheus Monitoring, and Security Tunnels (Cloudflare).

#### 🔭 [Blueprint 2.2: Frontend Web Experience](./docs/v2_blueprint/context_02_frontend_ux.md)
> *The User Experience.* Covers the Next.js Glassmorphism UI, Video Player interactions (Soft Subtitles, Shortcuts), Authentication (Magic Links/QR), and Ad-Revenue logic.

#### 🤖 [Blueprint 2.3: Telegram Microservices](./docs/v2_blueprint/context_03_telegram_logic.md)
> *The Logic Core.* Explains the Manager Bot (Admin), Worker Swarm (Load Balancing), Ingestion Pipelines (Leech/Zip), and Abuse Handling systems.

*(Note: Phase 1 Legacy Code is deprecated. V2 is a full architectural rewrite).*

---

## ✨ Competitive Edge (Features)
- **Zero-Cost Storage:** Leveraging Telegram's unlimited cloud.
- **Microservices Architecture:** Scalable, resilient components.
- **Nginx Slice Caching:** High-speed delivery, bandwidth saving.
- **Monetization Focused:** Built-in ad networks & referral loops.
- **Privacy & Security:** White-label proxies, IP binding, secured API endpoints.
- **Operator-Friendly:** Comprehensive manual & debugging tools.

---

## 🚀 Quick Deployment (Google Project IDX - Current Environment)

### Prerequisites
1.  **Google Project IDX Workspace.**
2.  **GitHub Account.**
3.  **MongoDB Atlas (Free M0 Sandbox):** URI string.
4.  **Upstash Redis (Free Tier):** `rediss://` URI string.
5.  **Telegram Accounts:** `TG_API_ID`, `TG_API_HASH`, `TG_BOT_TOKEN`, `TG_OWNER_ID`.

### Installation
```bash
# 1. Clone Repo (or if using IDX, clone directly)
# Assuming you cloned to 'shadowsystems-2' in IDX
cd shadowsystems-2 

# 2. Permissions (Handled by .idx/dev.nix, but good to know)
# chown -R 1000:1000 data/ 
# chmod -R 777 data/sessions # for SQLite sessions

# 3. Config .env
cp .env.example .env # Ensure this is up to date in the future
nano .env # Paste your actual API keys and DB URLs

# 4. Ignite the Core Manager Services
docker compose -f docker-compose.dev.yml up --build -d
```

### Initial Setup & Testing
1.  **Open IDX Web Preview:** Should point to `localhost:8080`. You will interact with `http://localhost:8000` internally for Manager API.
2.  **Initialize Database (Once per fresh DB):**
    ```bash
    curl -X POST http://localhost:8000/api/init-db
    ```
3.  **Test API Health:**
    ```bash
    curl http://localhost:8000/api/health
    ```
4.  **Register a Guest Session:**
    ```bash
    curl -i -X POST http://localhost:8000/api/auth/guest
    ```
5.  **Test Secure Admin Endpoint (with correct secret):**
    *(Use the actual `ADMIN_SECRET` value from your `.env` file)*
    ```bash
    curl -X POST http://localhost:8000/api/admin/some-action -H "X-Shadow-Secret: your_admin_secret_here"
    ```
    *This should return `404 Not Found`, confirming the middleware successfully passed the request.*

---

## 📜 License
*Proprietary Source-Available Software.*  
Designed for educational research on High-Load Telegram Systems.