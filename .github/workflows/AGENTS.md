<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-02-05 | Updated: 2026-02-05 -->

# workflows (GitHub Actions Pipeline Definitions)

## Purpose

GitHub Actions workflow YAML definitions that automate the CI/CD pipeline. These files orchestrate automated testing, building, and deployment stages triggered by repository events (push to main, pull requests).

## Key Files

| File | Description |
|------|-------------|
| `deploy.yml` | Main deployment pipeline: Test → Build → Deploy stages with PostgreSQL integration |

## Workflow Architecture

### Deploy Pipeline (`deploy.yml`)

**Trigger Conditions:**
- **Push to main:** All stages run (test → build → deploy)
- **Pull requests to main:** Test stage only
- **Other branches:** Test stage only

**Pipeline Stages:**

```
Push Event
    │
    ├─→ [Test Job]
    │       ├─ Checkout code
    │       ├─ Setup Python 3.13
    │       ├─ Install dependencies
    │       ├─ Run pytest
    │       └─ Status: Always runs (blocks downstream on failure)
    │
    ├─→ [Build Job] (if main branch && push event && test passes)
    │       ├─ Checkout code
    │       ├─ docker build
    │       └─ Status: Depends on test success
    │
    └─→ [Deploy Job] (if main branch && push event && build passes)
            ├─ Checkout code
            ├─ Setup SSH credentials
            └─ Execute remote deployment
```

---

## Job Specifications

### Job 1: Test

**Runner:** `ubuntu-latest`

**Runs:** Always (every push and pull request)

**Services:**

PostgreSQL 15 database for integration tests:
- **Image:** `postgres:15`
- **Username:** `test`
- **Password:** `test`
- **Database:** `test_home_finance`
- **Port:** `5432:5432` (container:host)
- **Health Check:**
  - Command: `pg_isready`
  - Interval: 10 seconds
  - Timeout: 5 seconds
  - Retries: 5

**Environment Variables:**
- `DATABASE_URL` = `postgresql+asyncpg://test:test@localhost:5432/test_home_finance`
- `SECRET_KEY` = `test-secret-key` (test-only, safe to hardcode)

**Steps:**

1. **Checkout Code**
   ```yaml
   - uses: actions/checkout@v4
   ```
   Clones the repository at the commit being tested.

2. **Setup Python 3.13**
   ```yaml
   - uses: actions/setup-python@v5
     with:
       python-version: '3.13'
   ```
   Installs Python 3.13 runtime environment.

3. **Install Dependencies**
   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
   - Upgrades pip to latest version
   - Installs all project dependencies from `requirements.txt`
   - Includes: FastAPI, SQLAlchemy, pytest, asyncpg, etc.

4. **Run Tests**
   ```bash
   pytest tests/ -v
   ```
   - Runs all tests in `tests/` directory
   - `-v` flag for verbose output
   - Exits with non-zero code if any test fails (stops pipeline)

**Success Criteria:**
- All tests must pass
- pytest return code = 0
- If fails, build and deploy jobs are skipped

---

### Job 2: Build

**Runner:** `ubuntu-latest`

**Condition:** `github.event_name == 'push' && github.ref == 'refs/heads/main'`

**Depends On:** `test` job (waits for test success)

**Runs:** Main branch pushes only (not PRs, not other branches)

**Environment Variables:** None (inherits from runner)

**Steps:**

1. **Checkout Code**
   ```yaml
   - uses: actions/checkout@v4
   ```
   Clones the repository.

2. **Build Docker Image**
   ```bash
   docker build -t home-finance-api:latest .
   ```
   - Builds Docker image from `Dockerfile` in repository root
   - Tags image as `home-finance-api:latest`
   - Image contains the complete FastAPI application
   - Output is stored in local Docker daemon (available to next jobs in same workflow)

**Success Criteria:**
- Dockerfile must be valid
- All build steps must succeed
- Image must build without errors

**Note:** Image is built in the workflow runner's Docker daemon. To push to registry, would need additional steps (docker login, docker push, etc.)

---

### Job 3: Deploy

**Runner:** `ubuntu-latest`

**Condition:** `github.event_name == 'push' && github.ref == 'refs/heads/main'`

**Depends On:** `build` job (waits for build success)

**Runs:** Main branch pushes only, after build succeeds

**GitHub Secrets Required:**
- `SSH_PRIVATE_KEY` - Private SSH key for server authentication (PEM format, multiline)
- `SERVER_HOST` - Deployment server hostname or IP address (e.g., `192.168.1.100` or `api.example.com`)
- `SERVER_USER` - SSH username for login (e.g., `deploy`, `ubuntu`, `root`)

**Environment Variables:**
```yaml
SSH_PRIVATE_KEY: ${{ secrets.SSH_PRIVATE_KEY }}
SERVER_HOST: ${{ secrets.SERVER_HOST }}
SERVER_USER: ${{ secrets.SERVER_USER }}
```

**Steps:**

1. **Checkout Code**
   ```yaml
   - uses: actions/checkout@v4
   ```
   Clones the repository (for reference, scripts, or docker-compose.yml).

2. **Deploy to Server**

   **Current Implementation (Placeholder):**
   ```bash
   echo "Deployment would happen here"
   ```
   Currently just prints a message. Actual deployment is commented out.

   **Full Deployment Steps (Commented Out):**
   ```bash
   # Create SSH directory
   mkdir -p ~/.ssh

   # Write private key to file
   echo "$SSH_PRIVATE_KEY" > ~/.ssh/id_rsa

   # Restrict key permissions (required for SSH)
   chmod 600 ~/.ssh/id_rsa

   # Execute deployment command on remote server
   ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_HOST \
       "cd /app && docker-compose pull && docker-compose up -d"
   ```

   **Breakdown:**
   - Sets up SSH authentication using GitHub Secrets
   - Connects to remote server via SSH
   - Navigates to `/app` directory on server
   - Pulls latest Docker images (assumes `home-finance-api:latest` available in registry)
   - Starts/restarts containers with `docker-compose up -d` (detached mode)

**Server Requirements:**
- SSH access enabled
- Docker and docker-compose installed
- Application directory at `/app`
- `docker-compose.yml` configured in `/app`
- User can run docker commands (or use sudo)

**Success Criteria:**
- SSH connection succeeds
- Remote commands execute without error
- docker-compose successfully starts containers

---

## Trigger Patterns & Event Matrix

| Event | Branch | Conditions | Jobs Executed | Purpose |
|-------|--------|-----------|--------------|---------|
| Push | main | Always | test, build, deploy | Full production deployment pipeline |
| Push | develop | Always | test only | Feature validation on dev branch |
| Push | feature/* | Always | test only | Feature branch validation |
| Pull Request | main | Always | test only | PR validation before merge |
| Pull Request | develop | Always | test only | PR validation before merge |

**Key Behaviors:**
- `test` job always runs (no conditions)
- `build` job: only if test passes AND push event AND main branch
- `deploy` job: only if build passes AND push event AND main branch
- PR events skip build and deploy (test-only validation)

---

## Configuration & Secrets

### GitHub Secrets Setup

Navigate to: **Settings → Secrets and variables → Actions**

**Required Secrets for Deploy Job:**

```
SSH_PRIVATE_KEY
├─ Type: Secret (multiline text)
├─ Value: -----BEGIN RSA PRIVATE KEY-----
│          (base64-encoded private key)
│          -----END RSA PRIVATE KEY-----
├─ Format: PEM (not OpenSSH format)
└─ Usage: ${{ secrets.SSH_PRIVATE_KEY }}

SERVER_HOST
├─ Type: Secret
├─ Value: 192.168.1.100 or api.example.com
└─ Usage: ${{ secrets.SERVER_HOST }}

SERVER_USER
├─ Type: Secret
├─ Value: ubuntu or deploy or ubuntu
└─ Usage: ${{ secrets.SERVER_USER }}
```

### Environment Configuration

**Database (Test Job):**
- PostgreSQL 15 container started automatically
- Port 5432 internally, mapped to 5432 on runner
- Database `test_home_finance` created from `POSTGRES_DB` env var

**Python:**
- Python 3.13 installed by actions/setup-python
- pip automatically available

**Docker:**
- Docker daemon available on ubuntu-latest runner
- Docker Compose available
- Can build and run containers

---

## For AI Agents: Working with Workflows

### Modifying Test Job

**When to modify:**
- Adding new test categories
- Changing Python version
- Updating database credentials (if test DB changes)
- Adding new environment variables for tests

**Guidelines:**
- Always keep `needs:` and `if:` conditions intact
- Don't expose secrets in steps (use `${{ secrets.NAME }}`)
- Test changes locally: `pytest tests/ -v`

**Example: Add pytest flags**
```yaml
- name: Run tests
  env:
    DATABASE_URL: ...
  run: |
    pytest tests/ -v --cov=app --cov-report=term-missing
```

### Modifying Build Job

**When to modify:**
- Dockerfile changes require rebuild
- Changing image registry or tags
- Adding build-time secrets or arguments

**Guidelines:**
- Keep `needs: test` dependency
- Keep conditional `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`
- Test locally: `docker build -t home-finance-api:latest .`

**Example: Tag with commit hash**
```yaml
- name: Build Docker image
  run: |
    docker build -t home-finance-api:${{ github.sha }} .
    docker tag home-finance-api:${{ github.sha }} home-finance-api:latest
```

### Modifying Deploy Job

**When to modify:**
- Server IP/hostname changes
- Deployment method changes (ansible, terraform, direct ssh, etc.)
- Adding pre/post-deployment checks

**Guidelines:**
- Keep `needs: build` dependency
- Keep conditional `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`
- Never hardcode credentials (always use `${{ secrets.NAME }}`)
- Test SSH access before deploying: `ssh -T user@host`

**Example: Enable actual deployment**
```yaml
- name: Deploy to server
  env:
    SSH_PRIVATE_KEY: ${{ secrets.SSH_PRIVATE_KEY }}
    SERVER_HOST: ${{ secrets.SERVER_HOST }}
    SERVER_USER: ${{ secrets.SERVER_USER }}
  run: |
    mkdir -p ~/.ssh
    echo "$SSH_PRIVATE_KEY" > ~/.ssh/id_rsa
    chmod 600 ~/.ssh/id_rsa
    ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_HOST \
        "cd /app && docker-compose pull && docker-compose up -d"
```

### Debugging Workflow Failures

**Test Job Fails:**
1. Check GitHub Actions workflow run logs (Actions tab in GitHub)
2. Look for red X on "Run tests" step
3. Review pytest output for failing test
4. Reproduce locally: `pytest tests/ -v`
5. Check DATABASE_URL and SECRET_KEY environment variables
6. Verify PostgreSQL service is healthy

**Build Job Fails:**
1. Check Docker build output in logs
2. Look for missing base images or build arguments
3. Reproduce locally: `docker build -t home-finance-api:latest .`
4. Verify Dockerfile exists in repository root
5. Check for syntax errors in Dockerfile

**Deploy Job Fails:**
1. Check SSH connection steps
2. Verify GitHub Secrets are configured (`SSH_PRIVATE_KEY`, `SERVER_HOST`, `SERVER_USER`)
3. Test SSH manually: `ssh -i key.pem user@host`
4. Verify server has Docker and docker-compose installed
5. Check `/app` directory exists on server and has proper `docker-compose.yml`
6. Verify user has Docker daemon access

### Common Tasks

**Add environment variable to all jobs:**
```yaml
env:
  NEW_VAR: value
# Place under job name to affect only that job
# Place under workflow level to affect all jobs
```

**Add a new step to test job:**
```yaml
- name: Descriptive step name
  run: |
    command-1
    command-2
  env:
    STEP_VAR: value
```

**Skip a job conditionally:**
```yaml
jobs:
  build:
    if: github.event_name == 'push'  # Only run on push, not PR
```

**Run tests only on specific files:**
```yaml
- name: Run tests
  run: pytest tests/test_auth.py -v
```

---

## Job Dependencies & Flow Control

### Dependency Chain

```
test (always)
  └─→ build (only if: main + push + test passes)
      └─→ deploy (only if: main + push + build passes)
```

### Conditional Execution

**Test Job:**
- No `if:` condition = always runs
- Runs on any push or PR
- Blocks downstream jobs if fails

**Build Job:**
- `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`
- Only runs on main branch pushes
- Skipped on PRs and other branches
- Requires test to pass (dependency)

**Deploy Job:**
- `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`
- Only runs on main branch pushes
- Skipped on PRs and other branches
- Requires build to pass (dependency)

### Dependency Impact

| Scenario | Test | Build | Deploy |
|----------|------|-------|--------|
| PR to main | ✓ Runs | ✗ Skipped | ✗ Skipped |
| Push to develop | ✓ Runs | ✗ Skipped | ✗ Skipped |
| Push to main, test passes | ✓ Runs | ✓ Runs | ✓ Runs |
| Push to main, test fails | ✓ Runs | ✗ Blocked | ✗ Blocked |
| Push to main, build fails | ✓ Runs | ✓ Runs | ✗ Blocked |

---

## Validation Checklist

Before modifying workflows, verify:

- [ ] `needs:` dependencies are preserved (test → build → deploy)
- [ ] `if:` conditions match intended trigger behavior
- [ ] All GitHub Secrets used in deploy job are configured in Settings
- [ ] No hardcoded credentials or sensitive data in YAML
- [ ] PostgreSQL 15 version matches application requirements
- [ ] Python 3.13 version matches development environment
- [ ] Test database name and credentials match app configuration
- [ ] Docker image name matches docker-compose.yml references
- [ ] Deployment path (`/app`) matches server configuration
- [ ] SSH key format is PEM (not OpenSSH ed25519)

---

## Key Business Rules

1. **Test Always:** Test job has no conditions, always validates code quality
2. **Test Before Build:** Build job blocked until test passes
3. **Build Before Deploy:** Deploy job blocked until build passes
4. **Main Only:** Build and deploy only triggered on main branch pushes
5. **No Secrets in Code:** All credentials in GitHub Secrets, never hardcoded
6. **Isolated Test DB:** Test uses separate `test_home_finance` database
7. **Consistent Docker Tags:** Uses `latest` tag for automatic updates
8. **Pull Requests Safe:** PRs only run tests, never build/deploy to production

---

## Dependencies & Integrations

### GitHub Actions Built-ins
- `actions/checkout@v4` - Repository checkout
- `actions/setup-python@v5` - Python environment setup

### External Services
- PostgreSQL 15 (test database container)
- Docker daemon (image build)
- Self-hosted deployment server (SSH target)

### Repository Files
- `Dockerfile` - Required for build job (must exist in root)
- `requirements.txt` - Required for test job
- `tests/` - Required for test job
- `/app/docker-compose.yml` - Required on deployment server

### Project Dependencies
- Python 3.13+ (specified in workflow)
- pytest (from requirements.txt for tests)
- SQLAlchemy, asyncpg (for PostgreSQL integration)
- Docker daemon (for build and deploy)

---

## Performance & Limits

**Runner:**
- Ubuntu-latest runner (~2-4 vCPU)
- Typical test execution: 1-2 minutes
- Docker build time: 2-5 minutes depending on base image size
- Deploy time: <1 minute (SSH execution)

**GitHub Actions Limits:**
- Max job execution time: 6 hours
- Workflow timeout: 35 days
- Concurrent jobs: Limited by plan (usually 20 concurrent)

**Database (Test):**
- PostgreSQL 15 container
- Fresh database for each workflow run
- Destroyed after workflow completes

---

<!-- MANUAL: Any manually added notes below this line are preserved on regeneration -->
