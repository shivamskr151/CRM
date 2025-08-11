#!/bin/bash

echo "🚀 Starting CRM Docker Setup..."

# Stop any existing containers
echo "📦 Stopping existing containers..."
docker-compose down

# Start the services
echo "🔧 Starting services..."
docker-compose up -d

echo "⏳ Waiting for services to be ready..."
echo "📊 You can monitor the logs with: docker-compose logs -f frappe"

# Wait a bit for initial startup
sleep 10

echo ""
echo "✅ Setup complete!"
echo ""
echo "🌐 Access your CRM at: http://localhost:8000"
echo "📱 Admin credentials:"
echo "   Username: Administrator"
echo "   Password: admin"
echo ""
echo "📋 Useful commands:"
echo "   View logs: docker-compose logs -f frappe"
echo "   Stop services: docker-compose down"
echo "   Restart services: docker-compose restart"
echo "   Rebuild: docker-compose up -d --build"
