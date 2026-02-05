<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-02-05 | Updated: 2026-02-05 -->

# .github (GitHub Actions CI/CD)

## Purpose

GitHub Actions 워크플로우 및 CI/CD 자동화 설정. 코드 푸시 시 자동으로 테스트, 빌드, 배포를 수행하는 GitHub Actions 파이프라인 관리.

## Key Files

| File | Description |
|------|-------------|
| `workflows/deploy.yml` | 메인 배포 파이프라인: 테스트 → 빌드 → 배포 |

## Subdirectories

| Directory | Purpose |
|-----------|---------|
| `workflows/` | GitHub Actions 워크플로우 YAML 파일 |

## Workflow Architecture

### Deploy Pipeline (`workflows/deploy.yml`)

**Trigger Conditions:**
- Manual push to `main` branch
- Pull requests to `main` branch (test job only)

**Pipeline Stages:**

```
┌─────────────┐
│   Test      │  (Always runs)
├─────────────┤
│   Build     │  (After test, main branch only)
├─────────────┤
│   Deploy    │  (After build, main branch only)
└─────────────┘
```

#### Stage 1: Test (ubuntu-latest)

Runs on every push and PR.

**Services:**
- PostgreSQL 15 (test database)
  - User: `test`
  - Password: `test`
  - Database: `test_home_finance`
  - Port: `5432`

**Steps:**
1. Checkout code (`actions/checkout@v4`)
2. Setup Python 3.13 (`actions/setup-python@v5`)
3. Install dependencies
   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. Run pytest
   ```bash
   pytest tests/ -v
   ```

**Environment Variables:**
- `DATABASE_URL`: `postgresql+asyncpg://test:test@localhost:5432/test_home_finance`
- `SECRET_KEY`: `test-secret-key`

#### Stage 2: Build (ubuntu-latest)

Runs after test succeeds, only on main branch push.

**Condition:** `github.event_name == 'push' && github.ref == 'refs/heads/main'`

**Steps:**
1. Checkout code
2. Build Docker image
   ```bash
   docker build -t home-finance-api:latest .
   ```

**Output:** Docker image `home-finance-api:latest`

#### Stage 3: Deploy (ubuntu-latest)

Runs after build succeeds, only on main branch push.

**Condition:** `github.event_name == 'push' && github.ref == 'refs/heads/main'`

**Environment Variables (GitHub Secrets):**
- `SSH_PRIVATE_KEY` - SSH private key for server access
- `SERVER_HOST` - Deployment server hostname/IP
- `SERVER_USER` - SSH username for deployment

**Deployment Steps (Currently Commented Out):**
```bash
# Setup SSH
mkdir -p ~/.ssh
echo "$SSH_PRIVATE_KEY" > ~/.ssh/id_rsa
chmod 600 ~/.ssh/id_rsa

# Deploy via SSH
ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_HOST "cd /app && docker-compose pull && docker-compose up -d"
```

**Deployment Target:**
- Self-hosted Docker server
- Pulls latest image from workflow
- Runs `docker-compose up -d` to deploy

## For AI Agents

### Working with Workflows

**Modification Guidelines:**

1. **Test Job Changes:**
   - Add/update test commands in `Run tests` step
   - Update Python version in `Set up Python` if upgrading
   - Modify database credentials only if test database changes
   - Never expose secrets in steps (use GitHub Secrets)

2. **Build Job Changes:**
   - Update Docker build command if Dockerfile changes
   - Modify image tagging strategy only if registry changes
   - Keep `needs: test` dependency

3. **Deploy Job Changes:**
   - Update deployment command only if deployment infrastructure changes
   - Add/update GitHub Secrets needed for deployment
   - Modify SSH command if server structure changes
   - Keep `needs: build` dependency

### Common Tasks

**Adding a new workflow:**
1. Create `workflows/new-workflow.yml`
2. Define trigger conditions (`on:` section)
3. Define jobs and steps
4. Test locally with `act` tool if available

**Updating GitHub Secrets:**
1. Go to Settings → Secrets and variables → Actions
2. Add/update `SSH_PRIVATE_KEY`, `SERVER_HOST`, `SERVER_USER`
3. Never commit secrets to repository

**Debugging workflow failures:**
1. Check GitHub Actions tab for workflow run logs
2. Look for red X on failed step
3. Review environment variables and secrets configuration
4. Test locally: `pytest tests/ -v` for test failures
5. Check `docker build` output for build failures

**Enabling deployment:**
1. Uncomment deploy steps in `workflows/deploy.yml`
2. Ensure GitHub Secrets are configured
3. Verify SSH access to deployment server
4. Test SSH command: `ssh -o StrictHostKeyChecking=no $USER@$HOST "echo OK"`

### Workflow Trigger Patterns

| Event | Branch | Jobs Run | Purpose |
|-------|--------|----------|---------|
| Push | main | test, build, deploy | Production deployment |
| Push | other | test only | Feature branch validation |
| Pull Request | main | test only | PR validation before merge |
| Manual Dispatch | (when added) | Configurable | Manual triggers |

### Environment & Dependencies

**GitHub Actions Environment:**
- `ubuntu-latest` - Linux runner
- Python 3.13 pre-installed
- Docker daemon available
- SSH tools available

**Required Secrets (for deploy job):**
- `SSH_PRIVATE_KEY` - Private SSH key (format: PEM)
- `SERVER_HOST` - e.g., `192.168.1.100` or `api.example.com`
- `SERVER_USER` - e.g., `deploy` or `ubuntu`

**Deployment Prerequisites:**
- Self-hosted server with Docker installed
- Application directory at `/app` on server
- `docker-compose.yml` configured in `/app`
- SSH access using provided credentials

### Validation Checklist

Before modifying workflows:

- [ ] Changes preserve `needs:` job dependencies
- [ ] Trigger conditions (`on:`) match intended behavior
- [ ] All required GitHub Secrets exist and are configured
- [ ] Environment variables reference correct services/databases
- [ ] No secrets hardcoded in YAML (use `${{ secrets.NAME }}`)
- [ ] Test job uses correct PostgreSQL version (15)
- [ ] Database credentials match test environment setup
- [ ] SSH deployment paths match server configuration

### Key Business Rules

1. **Test Before Build:** Build job depends on test success
2. **Build Before Deploy:** Deploy job depends on build success
3. **Main Only for Deploy:** Only production branch triggers deploy
4. **No Secrets in Code:** All credentials use GitHub Secrets
5. **Consistent Docker Tags:** Use `latest` or semantic versioning
6. **Database Isolation:** Test uses separate database (`test_home_finance`)

## Dependencies

### GitHub Actions
- `actions/checkout@v4` - Repository checkout
- `actions/setup-python@v5` - Python environment setup

### External Services
- PostgreSQL 15 (test database in workflow)
- Docker (for image build)
- Self-hosted server (for deployment)

### Python Test Dependencies
- `pytest` - Test framework (from `requirements.txt`)
- `sqlalchemy` - ORM
- Database driver for PostgreSQL

<!-- MANUAL: Any manually added notes below this line are preserved on regeneration -->
