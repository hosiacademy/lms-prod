# LMS Production Deployment Guide

## Overview

This guide explains how to migrate the LMS from your local machine to a production server (Ubuntu/Linux).

## Prerequisites

1.  **Server**: A Virtual Private Server (VPS) via AWS, DigitalOcean, Linode, or Google Cloud.
    -   Recommended Specs: 
        -   **CPU**: 2+ Cores
        -   **RAM**: 4GB+ (for Docker + Services)
        -   **OS**: Ubuntu 22.04 LTS or Debian 11
2.  **SSH Access**: You must be able to SSH into the server as a `root` or `sudo` user.
3.  **Domain Name**: (Optional but recommended) Pointed to your server's IP.

## Pre-Deployment Steps

1.  **Server Setup**:
    -   SSH into your server: `ssh user@your-server-ip`
    -   Ensure system is updated: `sudo apt update && sudo apt upgrade -y`
    -   (Optional) Setup Firewall: `sudo ufw allow 80` `sudo ufw allow 443` `sudo ufw allow 22` `sudo ufw enable`

2.  **Configure Environment Variables**:
    -   Create a copy of `.env.example` as `.env` inside `backend/` locally.
    -   Update database credentials, secret keys, and allowed hosts.
    -   **Important**: Set `prod` environment variables:
        ```bash
        DEBUG=False
        ALLOWED_HOSTS=your-server-ip,yourdomain.com
        CORS_ALLOWED_ORIGINS=https://yourdomain.com
        
        # Socket.IO Specifics
        SOCKETIO_HOST=0.0.0.0
        SOCKETIO_PORT=8001
        SOCKETIO_CORS_ORIGINS=https://yourdomain.com
        SOCKETIO_REDIS_URL=redis://redis:6379/1
        ```

## Deployment

We have created an automated script to handle the heavy lifting.

1.  **Run the Deployment Script**:
    From your local machine (inside project root):
    
    ```bash
    ./deploy-prod.sh <SERVER_IP> <USER> [SSH_KEY_PATH]
    ```

    Example:
    ```bash
    ./deploy-prod.sh 203.0.113.5 ubuntu ~/.ssh/id_rsa
    ```

2.  **What the script does**:
    -   Installs Docker & Docker Compose if missing.
    -   Transfers your project files securely via `rsync`.
    -   Builds the Docker images on the server.
    -   Starts the services (Database, Backend, Frontend, Nginx, Redis).
    -   Runs database migrations automatically.
    -   Collects static files.

## Post-Deployment

1.  **Create Superuser**:
    SSH into the server and run:
    ```bash
    docker compose exec backend python manage.py createsuperuser
    ```

2.  **Verify**:
    -   Visit `http://your-server-ip` -> Should load the **Frontend**.
    -   Visit `http://your-server-ip/admin` -> Should load **Django Admin**.

## Troubleshooting

-   **Logs**: Check logs if something fails.
    ```bash
    docker compose logs -f backend
    docker compose logs -f frontend
    docker compose logs -f nginx
    ```
-   **Nginx Errors**:
    If you see "Bad Gateway", the backend is not running or unreachable. Check backend logs.
