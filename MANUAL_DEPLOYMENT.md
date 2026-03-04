# Manual Deployment Guide for LMS

## Prerequisites
Your local database has been backed up to: `local_backup.sql`

## Step 1: Verify Server Access

First, test if you can SSH into the server:

```bash
ssh -p 2222 root@154.66.211.3
```

If this fails, check:
- Is the server running?
- Is port 22 open in the firewall?
- Is the IP address correct?

## Step 2: Transfer Files to Server

Once SSH works, transfer your files:

```bash
# Create deployment directory on server
ssh -p 2222 root@154.66.211.3 "mkdir -p /opt/lms-prod"

# Transfer project files (from project root)
scp -r backend docker-compose.yml docker-compose.prod.yml nginx root@154.66.211.3:/opt/lms-prod/
scp -r frontend root@154.66.211.3:/opt/lms-prod/

# Transfer database backup
scp local_backup.sql root@154.66.211.3:/opt/lms-prod/
```

## Step 3: Install Docker on Server

SSH into the server and install Docker:

```bash
ssh -p 2222 root@154.66.211.3

# Install Docker
curl -fsSL https://get.docker.com | sh

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose
```

## Step 4: Configure Environment

On the server, create the `.env` file:

```bash
cd /opt/lms-prod/backend
cp .env.example .env
nano .env  # Edit with your production values
```

Update these critical values:
- `DEBUG=False`
- `ALLOWED_HOSTS=154.66.211.3,yourdomain.com`
- `SECRET_KEY=<generate-new-secret-key>`
- `DB_PASSWORD=<strong-password>`

## Step 5: Start Services

```bash
cd /opt/lms-prod

# Build and start all services
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# Check status
docker compose ps
```

## Step 6: Restore Database

```bash
# Wait for database to be ready
sleep 10

# Restore your local database to the container
docker compose exec -T db psql -U postgres -d hosiacademylms < local_backup.sql

# Or if that fails, copy the file into the container first:
docker cp local_backup.sql lms_db:/tmp/
docker compose exec db psql -U postgres -d hosiacademylms -f /tmp/local_backup.sql
```

## Step 7: Run Migrations

```bash
# Run any new migrations
docker compose exec backend python manage.py migrate

# Collect static files
docker compose exec backend python manage.py collectstatic --noinput

# Create superuser (if needed)
docker compose exec backend python manage.py createsuperuser
```

## Step 8: Verify Deployment

Test the endpoints:

```bash
# Health check
curl http://154.66.211.3/health/

# API health
curl http://154.66.211.3/api/health/

# Frontend (should return HTML)
curl http://154.66.211.3/
```

## Troubleshooting

### View Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f socketio
docker compose logs -f nginx
```

### Restart Services
```bash
docker compose restart
```

### Stop Services
```bash
docker compose down
```

### Rebuild After Changes
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

## Next Steps

1. Configure domain name DNS to point to `154.66.211.3`
2. Set up SSL/HTTPS with Let's Encrypt
3. Configure firewall rules (allow ports 80, 443, 22)
4. Set up automated backups
5. Configure monitoring and alerts
