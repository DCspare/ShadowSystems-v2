### 🧠 Shadow Systems: Operator Commands (Phase 2 Baseline)

---

#### 🏗️ 1. Orchestration (Docker Compose - IDX Development Mode)
*Manage the lifecycle of our core Manager and Worker services in Google Project IDX.*

```bash
# --- START & BUILD (Development) ---
# Use this to launch all services or update them after a code/dependency change
docker compose -f docker-compose.dev.yml up --build -d

# --- STOP & CLEAN (Development) ---
# Stop all containers but keep data (removes the virtual network)
docker compose -f docker-compose.dev.yml down

# --- SERVICE MANAGEMENT (Development) ---
# Example 1: Restart only the manager after a code change in its directory
docker compose -f docker-compose.dev.yml restart manager

# Example 2: Stop a specific worker
docker compose -f docker-compose.dev.yml stop worker-video

# Example 3: Rebuild a specific service's image (e.g., after Dockerfile change)
docker compose -f docker-compose.dev.yml build --no-cache manager
```

---

#### 🔍 2. Observability (Logs & Health)
*Monitoring the internal heartbeat of the "Shadow Brain" services.*

```bash
# --- LIVE LOGS ---
# Watch the manager service in real-time for FastAPI/DB/Redis messages
docker compose -f docker-compose.dev.yml logs -f manager

# Watch the worker-video service for its startup and task processing (future)
docker compose -f docker-compose.dev.yml logs -f worker-video

# --- RESOURCE METRICS ---
# Check live container health and memory usage (Critical in Potato Mode)
docker stats --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"
```

---

#### 💻 3 A. Infrastructure Control (Linux & Shell - IDX)
*Direct manipulation of the host environment and container interiors specifically for IDX.*

```bash
# --- PERMISSION HARDENING (Nix specific) ---
# Ensure session folders/data are writable. Done by .idx/dev.nix initially.
chown -R $(id -u):$(id -g) apps/ config/ data/
chmod -R 777 data/ # Broad permissions for dev volumes

# --- INTERNAL SHELL ACCESS ---
# Example: Enter the Manager's bash for manual Python debugging
docker exec -it sv-manager-dev bash

# Example: Verify file paths inside the manager container
docker exec sv-manager-dev ls -R /app/shared
```

#### 🧹 3 B: The "Aggressive Prune" Script (IDX Development)
*Cleans up unused Docker resources to save disk space on IDX.*

```bash
# 1. Stop everything in your development stack
docker compose -f docker-compose.dev.yml down

# 2. Nuclear Clean (Removes stopped containers + unused networks + dangling images + build cache)
# CRITICAL: Be careful with 'docker system prune --volumes' as it can remove DB/Redis data if local!
# Since we use Cloud DBs in DEV, 'docker system prune -af' is usually safer for images/cache.
docker system prune -af 
```

---

#### 📡 4. API Interaction (Curl Testing - Manager Core)
*Communicating with the Manager (Port 8000) to drive core logic through the endpoints.*

```bash
# --- SYSTEM HEALTH ---
# Check if the manager is alive and its database connections are active
curl http://localhost:8000/api/health
# Expected Output: {"status":"ok","service":"manager","redis_status":"connected","mongo_status":"connected"}

# --- DATABASE MANAGEMENT ---
# Initialize or re-create MongoDB indexes. Idempotent.
# NOTE: In PROD mode, this endpoint will require an X-Shadow-Secret header.
curl -X POST http://localhost:8000/api/init-db
# Expected Output: {"message":"Database indexes initialized successfully."}

# --- AUTHENTICATION (Guest Registration) ---
# Registers a new guest user and sets a session cookie (in DEV mode).
# NOTE: In PROD mode, this endpoint will require an X-Shadow-Secret header.
curl -i -X POST http://localhost:8000/api/auth/guest
# Expected Output: HTTP/1.1 200 OK (with Set-Cookie header), JSON: {"status":"registered","user_id":"guest_xyz","role":"guest"}

# --- SECURITY MIDDLEWARE TEST (Admin Access) ---
# Test the middleware: access denied for an admin path with a wrong secret (DEV/PROD)
curl -X POST http://localhost:8000/api/admin/some-action -H "X-Shadow-Secret: wrong_key"
# Expected Output: {"detail":"🛡️ Access Denied: Invalid X-Shadow-Secret"} (Status 403 Forbidden)

# Test the middleware: access allowed for an admin path with the correct secret (DEV/PROD)
# IMPORTANT: Replace 'dev_admin_secret_placeholder' with your actual ADMIN_SECRET from .env
curl -X POST http://localhost:8000/api/admin/some-action -H "X-Shadow-Secret: dev_admin_secret_placeholder"
# Expected Output: {"detail":"Not Found"} (Status 404 Not Found - correct, as endpoint doesn't exist yet, but middleware passed)
```

---

#### 🐙 5 A. Repository Management (Git Sync)
*Saving progress and version-tagging stable milestones.*

```bash
# --- SNAPSHOT & SYNC (Current state) ---
# Stage all changes (new routers, configs, logic)
git add .

# Create an immutable version point
# Example for current state:
git commit -m "feat(manager): Implemented stable core API endpoints with robust database connectivity, security middleware, and enhanced logging."

# --- VERSIONING (Example for current state) ---
git tag -a v0.1.0-manager-core -m "Shadow Systems Manager Core API stable with middleware, DB & Redis. Ready for Bot integration."
git push origin main --tags
```

#### 🕸️ 5 B. Git Feature Workflow (Safety Net)
*Standard procedure for starting new code to avoid breaking `main`.*

```bash
# 1. START: Create a new branch for a feature (e.g., integrating Pyrogram Bot)
git checkout -b feat/manager-pyrogram-bot

# 2. SAVE: Stage and commit changes frequently as you code
git add .
git commit -m "feat(manager): Adding Pyrogram client startup/shutdown"

# ... (Continue with the full workflow in GIT_WORKFLOW.md as needed) ...
```

---

#### 🧪 6. Real World Diagnostics (Shadow Protocols)
*This section will be populated as we build more features.*

```bash
# Currently under development.
# Example: Scenario A: The "Stuck Bot" (Fixing Peer/Channel Invalid Errors)
# Will be added in later phases once the bot_manager is integrated.
```