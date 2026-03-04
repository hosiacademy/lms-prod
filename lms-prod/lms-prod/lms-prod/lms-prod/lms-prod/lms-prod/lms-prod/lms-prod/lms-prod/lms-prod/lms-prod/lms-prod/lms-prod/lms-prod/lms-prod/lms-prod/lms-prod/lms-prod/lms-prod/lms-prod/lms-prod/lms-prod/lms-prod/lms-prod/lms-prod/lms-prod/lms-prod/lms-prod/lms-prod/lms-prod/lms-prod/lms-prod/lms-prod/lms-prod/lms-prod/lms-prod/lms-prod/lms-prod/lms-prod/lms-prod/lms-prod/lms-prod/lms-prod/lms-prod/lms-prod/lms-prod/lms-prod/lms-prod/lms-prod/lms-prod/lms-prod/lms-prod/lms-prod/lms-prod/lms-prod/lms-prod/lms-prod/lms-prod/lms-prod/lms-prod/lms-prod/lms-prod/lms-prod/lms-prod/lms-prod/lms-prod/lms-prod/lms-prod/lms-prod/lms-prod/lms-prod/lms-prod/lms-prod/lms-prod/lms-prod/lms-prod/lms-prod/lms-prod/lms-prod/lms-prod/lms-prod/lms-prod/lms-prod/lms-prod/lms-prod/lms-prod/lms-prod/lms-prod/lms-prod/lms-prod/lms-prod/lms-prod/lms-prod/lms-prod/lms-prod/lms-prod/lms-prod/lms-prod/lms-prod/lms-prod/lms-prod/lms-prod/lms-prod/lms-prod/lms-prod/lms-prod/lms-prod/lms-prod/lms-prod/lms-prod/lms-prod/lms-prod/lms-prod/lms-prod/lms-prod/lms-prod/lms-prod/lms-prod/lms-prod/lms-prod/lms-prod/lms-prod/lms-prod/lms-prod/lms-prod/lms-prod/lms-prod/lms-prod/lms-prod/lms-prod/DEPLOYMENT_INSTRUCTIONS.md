# Corrected Deployment Steps for LMS

Your deployment environment has been cleaned and fixed. Please follow these steps carefully to deploy your application. Do NOT use the `deploy.ps1` or other old scripts.

## Step 1: Configure Your Production Secrets

The deployment will fail if you do not configure your environment variables correctly.

1.  **Navigate to the backend directory:**
    ```bash
    cd /home/tk/lms-prod/backend
    ```

2.  **Create a `.env` file:**
    Copy the example file to create your production environment file.
    ```bash
    cp .env.example .env
    ```

3.  **Edit the `.env` file:**
    Open the file in a text editor (like `nano` or `vim`) and set the following critical variables.
    ```bash
    nano .env
    ```

4.  **Update these values:**
    *   `SECRET_KEY`: **MUST be changed.** You can generate one with `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`.
    *   `DB_PASSWORD`: Set a strong, secure password for your PostgreSQL database.
    *   `ALLOWED_HOSTS`: Add your server's public IP address and domain name if you have one (e.g., `ALLOWED_HOSTS=102.132.123.45,lms.hosi.africa`).
    *   Review and update email settings, JWT tokens, and any other external service credentials.

## Step 2: Run the Deployment Script

Use the corrected `deploy-prod.sh` script. Since you are running it on the server itself, you will use `127.0.0.1` as the server IP.

1.  **Navigate back to the project root:**
    ```bash
    cd /home/tk/lms-prod
    ```

2.  **Make the script executable (if it's not already):**
    ```bash
    chmod +x deploy-prod.sh
    ```

3.  **Run the deployment:**
    ```bash
    ./deploy-prod.sh 127.0.0.1 tk
    ```
    *(This command tells the script to deploy to the local server (`127.0.0.1`) as the user `tk`.)*

## Step 3: Verify Your Deployment

After the script finishes, it should print a success message with the correct URL.

1.  **Check running containers:**
    ```bash
    docker ps
    ```
    You should see several `lms-prod_*` containers running (backend, db, nginx, etc.).

2.  **Check logs:**
    If something is not working, check the logs for errors.
    ```bash
    docker logs lms-prod_backend_1
    ```
    (The container name might be slightly different; use the name from `docker ps`).

3.  **Access your site:**
    Open your web browser and navigate to `http://<your_server_public_ip>`.
