# Production Dockerfile for CRM
FROM frappe/bench:latest

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV FRAPPE_SITE=crm.localhost

# Copy CRM source code
COPY . /workspace/crm

# Set working directory
WORKDIR /home/frappe

# Copy initialization script
COPY docker/init.sh /workspace/docker/init.sh
RUN chmod +x /workspace/docker/init.sh

# Create bench directory structure
RUN mkdir -p frappe-bench/apps

# Copy CRM app to bench
RUN cp -r /workspace/crm ./frappe-bench/apps/crm

# Install system dependencies
RUN apt-get update && apt-get install -y \
    mariadb-client \
    redis-tools \
    && rm -rf /var/lib/apt/lists/*

# Create entrypoint script
RUN echo '#!/bin/bash\n\
set -e\n\
\n\
# Wait for database\n\
echo "Waiting for database..."\n\
while ! mysqladmin ping -h"$MARIADB_HOST" -P"$MARIADB_PORT" --silent; do\n\
    sleep 1\n\
done\n\
\n\
# Initialize bench if not exists\n\
if [ ! -d "/home/frappe/frappe-bench/apps/frappe" ]; then\n\
    echo "Initializing bench..."\n\
    cd /home/frappe\n\
    bench init --skip-redis-config-generation frappe-bench --version version-15\n\
    cd frappe-bench\n\
    \n\
    # Configure bench\n\
    bench set-mariadb-host "$MARIADB_HOST"\n\
    bench set-redis-cache-host "$REDIS_CACHE_HOST"\n\
    bench set-redis-queue-host "$REDIS_QUEUE_HOST"\n\
    bench set-redis-socketio-host "$REDIS_SOCKETIO_HOST"\n\
    \n\
    # Remove redis, watch from Procfile\n\
    sed -i "/redis/d" ./Procfile\n\
    sed -i "/watch/d" ./Procfile\n\
    \n\
    # Copy CRM files\n\
    cp -r /workspace/crm ./apps/crm\n\
    \n\
    # Create site\n\
    bench new-site "$FRAPPE_SITE" \\\n\
        --force \\\n\
        --mariadb-root-password "$MARIADB_ROOT_PASSWORD" \\\n\
        --admin-password "$ADMIN_PASSWORD" \\\n\
        --no-mariadb-socket\n\
    \n\
    # Install app\n\
    bench --site "$FRAPPE_SITE" install-app crm\n\
    bench --site "$FRAPPE_SITE" set-config developer_mode 0\n\
    bench --site "$FRAPPE_SITE" set-config mute_emails 0\n\
    bench --site "$FRAPPE_SITE" set-config server_script_enabled 1\n\
    bench --site "$FRAPPE_SITE" clear-cache\n\
    bench use "$FRAPPE_SITE"\n\
    \n\
    # Apply email configuration fix\n\
    echo "Applying email configuration fix..."\n\
    python3 /workspace/comprehensive_email_fix.py\n\
fi\n\
\n\
# Start bench\n\
echo "Starting Frappe Bench..."\n\
cd /home/frappe/frappe-bench\n\
exec bench start\n\
' > /entrypoint.sh

RUN chmod +x /entrypoint.sh

# Expose ports
EXPOSE 8000 9000

# Set entrypoint
ENTRYPOINT ["/entrypoint.sh"]
