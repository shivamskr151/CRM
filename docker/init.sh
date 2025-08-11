#!bin/bash

if [ -d "/home/frappe/frappe-bench/apps/frappe" ]; then
    echo "Bench already exists, skipping init"
    cd frappe-bench
    
    # Apply the comprehensive email fix
    echo "Applying comprehensive email fix..."
    python3 /workspace/comprehensive_email_fix.py
    
    bench start
else
    echo "Creating new bench..."
fi

bench init --skip-redis-config-generation frappe-bench --version version-15

cd frappe-bench

# Use containers instead of localhost
bench set-mariadb-host mariadb
bench set-redis-cache-host redis://redis:6379
bench set-redis-queue-host redis://redis:6379
bench set-redis-socketio-host redis://redis:6379

# Remove redis, watch from Procfile
sed -i '/redis/d' ./Procfile
sed -i '/watch/d' ./Procfile

# Copy local CRM files instead of cloning from GitHub
echo "Copying local CRM files..."
cp -r /workspace/crm ./apps/crm

bench new-site crm.localhost \
    --force \
    --mariadb-root-password 123 \
    --admin-password admin \
    --no-mariadb-socket

bench --site crm.localhost install-app crm
bench --site crm.localhost set-config developer_mode 1
bench --site crm.localhost set-config mute_emails 0
bench --site crm.localhost set-config server_script_enabled 1
bench --site crm.localhost clear-cache
bench use crm.localhost

# Apply the comprehensive email fix
echo "Applying comprehensive email fix..."
python3 /workspace/comprehensive_email_fix.py

# Apply the invitation fix
echo "Applying invitation fix..."
python3 /workspace/fix_invitation.py

# Apply the user email fix
echo "Applying user email fix..."
python3 /workspace/fix_user_email.py

bench start