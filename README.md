# Portfolio Website - AWS EC2 Deployment Guide

## 📋 Overview
This package contains a complete interactive 3D portfolio website with:
- **Frontend**: React-based portfolio with 3D automation engine
- **Backend**: Flask API with admin dashboard
- **Database**: SQLite with portfolio data
- **Admin Panel**: Content management system

## 🏗️ Architecture
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Nginx         │    │   Flask Backend  │    │   SQLite DB     │
│   (Port 80)     │────│   (Port 5000)    │────│   (Local File)  │
│   Static Files  │    │   API Endpoints  │    │   Portfolio Data│
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🚀 Quick Deployment (Automated)

### Prerequisites
- AWS EC2 instance (Ubuntu 20.04+ recommended)
- Minimum: t2.micro (1 vCPU, 1GB RAM)
- Recommended: t2.small or larger for better performance
- Security group allowing HTTP (port 80) and SSH (port 22)

### Step 1: Launch EC2 Instance
1. **Launch Instance**:
   - AMI: Ubuntu Server 20.04 LTS or 22.04 LTS
   - Instance Type: t2.micro (free tier) or t2.small
   - Storage: 8GB minimum (20GB recommended)

2. **Configure Security Group**:
   ```
   Type        Protocol    Port Range    Source
   SSH         TCP         22           Your IP
   HTTP        TCP         80           0.0.0.0/0
   HTTPS       TCP         443          0.0.0.0/0 (optional)
   ```

3. **Create/Select Key Pair**: Download and save your .pem file

### Step 2: Connect to Instance
```bash
# Replace with your key file and instance IP
ssh -i your-key.pem ubuntu@your-ec2-ip
```

### Step 3: Upload and Deploy
```bash
# On your local machine, upload the deployment package
scp -i your-key.pem portfolio_deployment.zip ubuntu@your-ec2-ip:~/

# On the EC2 instance
sudo apt update
sudo apt install -y unzip
unzip portfolio_deployment.zip
cd portfolio_deployment
chmod +x deploy.sh
./deploy.sh
```

## 🔧 Manual Deployment (Step by Step)

### Step 1: System Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y python3 python3-pip python3-venv nginx git curl

# Install Node.js (optional, for future updates)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs
```

### Step 2: Application Setup
```bash
# Create application directory
sudo mkdir -p /var/www/portfolio
sudo chown -R $USER:$USER /var/www/portfolio

# Copy files
cp -r frontend /var/www/portfolio/
cp -r backend /var/www/portfolio/
```

### Step 3: Backend Setup
```bash
cd /var/www/portfolio/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# Initialize database
python src/init_data.py
```

### Step 4: Nginx Configuration
```bash
# Copy Nginx config
sudo cp nginx.conf /etc/nginx/sites-available/portfolio
sudo ln -sf /etc/nginx/sites-available/portfolio /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t
```

### Step 5: Systemd Service
```bash
# Create service file
sudo nano /etc/systemd/system/portfolio-backend.service
```

Add this content:
```ini
[Unit]
Description=Portfolio Backend
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/var/www/portfolio/backend
Environment=PATH=/var/www/portfolio/backend/venv/bin
ExecStart=/var/www/portfolio/backend/venv/bin/gunicorn --config gunicorn.conf.py app:app
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always

[Install]
WantedBy=multi-user.target
```

### Step 6: Start Services
```bash
# Enable and start services
sudo systemctl daemon-reload
sudo systemctl enable portfolio-backend
sudo systemctl start portfolio-backend
sudo systemctl enable nginx
sudo systemctl restart nginx

# Configure firewall
sudo ufw allow 'Nginx Full'
sudo ufw allow ssh
sudo ufw --force enable
```

## 🔍 Verification

### Check Service Status
```bash
# Check backend service
sudo systemctl status portfolio-backend

# Check Nginx
sudo systemctl status nginx

# Check logs
sudo journalctl -u portfolio-backend -f
sudo tail -f /var/log/nginx/error.log
```

### Test Website
1. **Frontend**: Visit `http://your-ec2-ip`
2. **Admin Panel**: Visit `http://your-ec2-ip/admin`
3. **API**: Test `http://your-ec2-ip/api/portfolio/projects`

## 🔐 Security & Configuration

### Default Admin Credentials
- **Username**: admin
- **Password**: admin123
- **⚠️ IMPORTANT**: Change these immediately after deployment!

### Change Admin Password
1. Access admin panel: `http://your-server-ip/admin`
2. Login with default credentials
3. Update password in the admin interface

### Domain Configuration
1. **Update Nginx config**:
   ```bash
   sudo nano /etc/nginx/sites-available/portfolio
   # Change server_name to your domain
   ```

2. **Restart Nginx**:
   ```bash
   sudo systemctl restart nginx
   ```

### SSL Certificate (Recommended)
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate (replace with your domain)
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

## 🛠️ Maintenance

### Update Content
- Use the admin panel at `/admin` to update projects, skills, and content
- Changes are saved to the database automatically

### Backup Database
```bash
# Backup
cp /var/www/portfolio/backend/portfolio.db ~/portfolio_backup_$(date +%Y%m%d).db

# Restore
cp ~/portfolio_backup_YYYYMMDD.db /var/www/portfolio/backend/portfolio.db
sudo systemctl restart portfolio-backend
```

### Update Application
```bash
# Stop services
sudo systemctl stop portfolio-backend

# Update files (upload new version)
# ... copy new files ...

# Restart services
sudo systemctl start portfolio-backend
sudo systemctl restart nginx
```

## 📊 Monitoring

### View Logs
```bash
# Backend logs
sudo journalctl -u portfolio-backend -f

# Nginx access logs
sudo tail -f /var/log/nginx/access.log

# Nginx error logs
sudo tail -f /var/log/nginx/error.log
```

### Performance Monitoring
```bash
# Check system resources
htop
df -h
free -h

# Check service status
sudo systemctl status portfolio-backend nginx
```

## 🆘 Troubleshooting

### Common Issues

1. **Service won't start**:
   ```bash
   sudo journalctl -u portfolio-backend --no-pager
   ```

2. **Nginx configuration error**:
   ```bash
   sudo nginx -t
   ```

3. **Permission issues**:
   ```bash
   sudo chown -R ubuntu:www-data /var/www/portfolio
   sudo chmod -R 755 /var/www/portfolio
   ```

4. **Database issues**:
   ```bash
   cd /var/www/portfolio/backend
   source venv/bin/activate
   python src/init_data.py
   ```

### Reset to Default
```bash
# Stop services
sudo systemctl stop portfolio-backend

# Reset database
cd /var/www/portfolio/backend
source venv/bin/activate
rm -f portfolio.db
python src/init_data.py

# Restart service
sudo systemctl start portfolio-backend
```

## 📞 Support

### File Structure
```
portfolio_deployment/
├── frontend/           # Built React application
├── backend/           # Flask API and database
├── nginx.conf         # Nginx configuration
├── deploy.sh          # Automated deployment script
├── gunicorn.conf.py   # Gunicorn configuration
└── README.md          # This file
```

### Key Files
- **Frontend**: `/var/www/portfolio/frontend/`
- **Backend**: `/var/www/portfolio/backend/`
- **Database**: `/var/www/portfolio/backend/portfolio.db`
- **Logs**: `/var/log/nginx/` and `journalctl -u portfolio-backend`

---

🎉 **Congratulations!** Your portfolio website should now be live and accessible to the world!

