#!/bin/bash

# Portfolio Website Deployment Script for AWS EC2
# This script automates the deployment process

set -e  # Exit on any error

echo "🚀 Starting Portfolio Website Deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root. Please run as a regular user with sudo privileges."
   exit 1
fi

# Update system packages
print_status "Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install required packages
print_status "Installing required packages..."
sudo apt install -y python3 python3-pip python3-venv nginx git curl

# Install Node.js (for any future frontend updates)
print_status "Installing Node.js..."
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Create application directory
print_status "Creating application directory..."
sudo mkdir -p /var/www/portfolio
sudo chown -R $USER:$USER /var/www/portfolio

# Copy frontend files
print_status "Deploying frontend files..."
cp -r frontend/* /var/www/portfolio/frontend/

# Set up backend
print_status "Setting up backend..."
cp -r backend /var/www/portfolio/
cd /var/www/portfolio/backend

# Create virtual environment
print_status "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
print_status "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# Initialize database
print_status "Initializing database..."
python src/init_data.py

# Configure Nginx
print_status "Configuring Nginx..."
sudo cp /home/$USER/portfolio_deployment/nginx.conf /etc/nginx/sites-available/portfolio
sudo ln -sf /etc/nginx/sites-available/portfolio /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
print_status "Testing Nginx configuration..."
sudo nginx -t

# Create systemd service for the backend
print_status "Creating systemd service..."
sudo tee /etc/systemd/system/portfolio-backend.service > /dev/null <<EOF
[Unit]
Description=Portfolio Backend
After=network.target

[Service]
User=$USER
Group=www-data
WorkingDirectory=/var/www/portfolio/backend
Environment=PATH=/var/www/portfolio/backend/venv/bin
ExecStart=/var/www/portfolio/backend/venv/bin/gunicorn --config gunicorn.conf.py app:app
ExecReload=/bin/kill -s HUP \$MAINPID
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Enable and start services
print_status "Starting services..."
sudo systemctl daemon-reload
sudo systemctl enable portfolio-backend
sudo systemctl start portfolio-backend
sudo systemctl enable nginx
sudo systemctl restart nginx

# Check service status
print_status "Checking service status..."
sudo systemctl status portfolio-backend --no-pager
sudo systemctl status nginx --no-pager

# Configure firewall
print_status "Configuring firewall..."
sudo ufw allow 'Nginx Full'
sudo ufw allow ssh
sudo ufw --force enable

print_status "✅ Deployment completed successfully!"
print_status "Your portfolio website should now be accessible at your server's IP address or domain."
print_status "Admin panel: http://your-server-ip/admin"
print_status "Default admin credentials: username=admin, password=admin123"
print_warning "Remember to:"
print_warning "1. Update the domain name in /etc/nginx/sites-available/portfolio"
print_warning "2. Change the default admin password"
print_warning "3. Set up SSL certificate (Let's Encrypt recommended)"
print_warning "4. Configure your domain's DNS to point to this server"

