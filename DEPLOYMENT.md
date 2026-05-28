# 🚀 PRODUCTION DEPLOYMENT GUIDE

Complete guide to deploy Fixify backend to production servers.

---

## DEPLOYMENT OPTIONS

### 1. **Heroku** (Easiest, Free tier available)
### 2. **AWS** (EC2, RDS, Scalable)
### 3. **DigitalOcean** (Affordable, Simple)
### 4. **Railway.app** (New, Very easy)
### 5. **Self-hosted VPS** (Full control)

---

## OPTION 1: DEPLOY TO HEROKU

### Prerequisites
- [ ] Heroku account (https://www.heroku.com)
- [ ] Git installed
- [ ] Heroku CLI installed

### Step 1: Prepare Code

```bash
# In Fixify-backend folder
cd backend

# Create Procfile
echo "web: gunicorn app:app" > Procfile

# Create runtime.txt
echo "python-3.11.5" > runtime.txt

# Update requirements.txt with production server
pip install gunicorn
pip freeze > requirements.txt
```

### Step 2: Update Production Config

Edit `config.py`:
```python
class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    # Heroku provides DATABASE_URL env var
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://...'
    ).replace('postgres://', 'postgresql://')
```

### Step 3: Create Heroku App

```bash
# Login to Heroku
heroku login

# Create new app
heroku create fixify-backend

# Add MySQL database (ClearDB addon)
heroku addons:create cleardb:ignite

# Set environment variables
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-production-secret-key
heroku config:set JWT_SECRET_KEY=your-jwt-secret-key
heroku config:set MAIL_USERNAME=your-email@gmail.com
heroku config:set MAIL_PASSWORD=your-app-password
```

### Step 4: Initialize Database

```bash
# Run migrations
heroku run python init_db.py

# Check if successful
heroku logs --tail
```

### Step 5: Deploy

```bash
# Push to Heroku
git push heroku main

# View logs
heroku logs --tail

# Test app
curl https://fixify-backend.herokuapp.com/api/health
```

### Step 6: Configure CORS

Update `.env` on Heroku:
```bash
heroku config:set FRONTEND_URL=https://your-react-app.vercel.app
```

### Update React Frontend

In React app:
```javascript
const API = axios.create({
  baseURL: 'https://fixify-backend.herokuapp.com/api'
});
```

---

## OPTION 2: DEPLOY TO AWS

### Option 2a: Using AWS Elastic Beanstalk (Easiest)

#### Step 1: Install EB CLI
```bash
pip install awsebcli
```

#### Step 2: Create Procfile
```bash
echo "web: gunicorn app:app" > Procfile
```

#### Step 3: Initialize EB App
```bash
cd backend
eb init -p python-3.11 fixify-backend --region us-east-1
```

#### Step 4: Create Environment
```bash
eb create fixify-prod
```

#### Step 5: Set Environment Variables
```bash
eb setenv FLASK_ENV=production \
  SECRET_KEY=your-secret \
  MAIL_USERNAME=your-email@gmail.com \
  MAIL_PASSWORD=your-password
```

#### Step 6: Deploy
```bash
git add .
git commit -m "Deploy to production"
eb deploy
```

#### Step 7: Create RDS Database

1. Go to AWS Console → RDS
2. Create MySQL database
3. Get connection string
4. Set environment variable:
```bash
eb setenv DATABASE_URL=mysql+pymysql://user:pass@rds-endpoint:3306/dbname
```

#### Step 8: Initialize Database
```bash
eb ssh
python init_db.py
```

---

## OPTION 3: DEPLOY TO DIGITALOCEAN

### Step 1: Create Droplet

1. Go to DigitalOcean console
2. Create new Droplet
3. Choose: Ubuntu 22.04, $5/month
4. Add SSH key

### Step 2: Connect to Droplet

```bash
ssh root@your_droplet_ip
```

### Step 3: Install Dependencies

```bash
# Update system
apt update && apt upgrade -y

# Install Python, MySQL
apt install python3-pip python3-venv mysql-server -y

# Install Nginx (reverse proxy)
apt install nginx -y

# Install Supervisor (process manager)
apt install supervisor -y
```

### Step 4: Setup Application

```bash
# Create app directory
mkdir /var/www/fixify
cd /var/www/fixify

# Clone repository
git clone https://github.com/your-repo.git .

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r backend/requirements.txt
pip install gunicorn
```

### Step 5: Configure MySQL

```bash
# Login to MySQL
mysql -u root

# Create database
CREATE DATABASE fixify_db;
CREATE USER 'fixify_user'@'localhost' IDENTIFIED BY 'strong_password';
GRANT ALL PRIVILEGES ON fixify_db.* TO 'fixify_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### Step 6: Create .env File

```bash
cd /var/www/fixify/backend
nano .env
```

Paste your configuration

### Step 7: Initialize Database

```bash
source /var/www/fixify/venv/bin/activate
cd /var/www/fixify/backend
python init_db.py
```

### Step 8: Configure Gunicorn

Create `/var/www/fixify/wsgi.py`:
```python
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/backend')
from app import create_app

app = create_app('production')

if __name__ == '__main__':
    app.run()
```

### Step 9: Setup Supervisor

Create `/etc/supervisor/conf.d/fixify.conf`:
```ini
[program:fixify]
directory=/var/www/fixify
command=/var/www/fixify/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app
autostart=true
autorestart=true
user=www-data
stdout_logfile=/var/log/gunicorn.log
stderr_logfile=/var/log/gunicorn.log
```

Start supervisor:
```bash
supervisorctl reread
supervisorctl update
supervisorctl start fixify
```

### Step 10: Configure Nginx

Edit `/etc/nginx/sites-available/fixify`:
```nginx
server {
    listen 80;
    server_name your_domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:
```bash
ln -s /etc/nginx/sites-available/fixify /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

### Step 11: SSL Certificate (HTTPS)

```bash
apt install certbot python3-certbot-nginx -y
certbot --nginx -d your_domain.com
```

---

## OPTION 4: DEPLOY TO RAILWAY.APP

### Step 1: Create Account
Go to https://railway.app and sign up

### Step 2: Create New Project
1. Click "Create New"
2. Connect GitHub repo
3. Select repository

### Step 3: Add MySQL Database
1. Click "Add"
2. Select "MySQL"
3. Railway creates database automatically

### Step 4: Configure Environment

```bash
# In Railway dashboard, add variables:
FLASK_ENV=production
SECRET_KEY=your-secret
JWT_SECRET_KEY=your-jwt-secret
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

Railway automatically uses DATABASE_URL from MySQL

### Step 5: Add Procfile

In project root:
```bash
echo "web: cd backend && gunicorn app:app" > Procfile
```

### Step 6: Deploy

```bash
git push
# Railway auto-deploys on git push!
```

---

## BEST PRACTICES FOR PRODUCTION

### 1. **Environment Configuration**

```python
# config.py
class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    PROPAGATE_EXCEPTIONS = True
    FLASK_ENV = 'production'
```

### 2. **Security Headers**

In `app.py`:
```python
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response
```

### 3. **Logging**

```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    file_handler = RotatingFileHandler('logs/fixify.log', maxBytes=10240000, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

### 4. **Database Connection Pooling**

```python
# config.py
SQLALCHEMY_ENGINE_OPTIONS = {
    'pool_size': 10,
    'pool_recycle': 3600,
    'pool_pre_ping': True,
}
```

### 5. **Rate Limiting**

```bash
pip install Flask-Limiter
```

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/auth/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    return AuthController.login()
```

### 6. **Error Tracking (Sentry)**

```bash
pip install sentry-sdk
```

```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0
)
```

### 7. **HTTPS Enforcement**

```python
@app.route('/')
def enforce_https():
    if not request.is_secure and app.env == 'production':
        return redirect(request.url.replace('http://', 'https://', 1))
```

### 8. **CORS for Production**

```python
CORS(app, resources={
    r"/api/*": {
        "origins": ["https://yourdomain.com"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
```

### 9. **Database Backups**

```bash
# Automated MySQL backup
mysqldump -u user -p database > backup_$(date +%Y%m%d).sql

# Or use cloud backup service
```

### 10. **Monitoring**

Set up alerts for:
- Server uptime
- Database connections
- Error rates
- Response times

---

## DEPLOYMENT CHECKLIST

### Before Deployment

- [ ] All tests passing
- [ ] No console errors
- [ ] `.env` configured for production
- [ ] Database migrations tested
- [ ] Security headers configured
- [ ] CORS settings correct
- [ ] HTTPS enabled
- [ ] Rate limiting configured
- [ ] Error logging setup
- [ ] Database backup strategy

### After Deployment

- [ ] Test health endpoint
- [ ] Test signup/login flow
- [ ] Check logs for errors
- [ ] Verify email sending
- [ ] Test JWT token auth
- [ ] Monitor server resources
- [ ] Setup uptime monitoring
- [ ] Configure alerts
- [ ] Document deployment
- [ ] Plan maintenance

---

## SCALING CONSIDERATIONS

### Database Scaling
```python
# Use read replicas for scaling reads
# Implement caching with Redis
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@app.route('/users/<id>')
@cache.cached(timeout=300)
def get_user(id):
    ...
```

### Load Balancing
- Use load balancer (Nginx, HAProxy)
- Run multiple app instances
- Use session management (Redis)

### Caching
- Cache frequently accessed data
- Cache API responses
- Cache database queries

### Database Optimization
- Add indexes on frequently queried columns
- Use connection pooling
- Archive old data

---

## MAINTENANCE

### Regular Tasks

**Weekly:**
- [ ] Check error logs
- [ ] Monitor server resources
- [ ] Verify backups

**Monthly:**
- [ ] Review security logs
- [ ] Update dependencies
- [ ] Check SSL certificate expiry

**Quarterly:**
- [ ] Performance audit
- [ ] Security audit
- [ ] Database optimization

### Updates

```bash
# Safely update dependencies
pip list --outdated
pip install --upgrade package-name

# Test in staging first
# Then deploy to production
```

---

## TROUBLESHOOTING PRODUCTION ISSUES

### High CPU Usage
```bash
# Check running processes
top

# Profile Flask app
pip install flask-profiler
```

### Database Connection Errors
```python
# Increase pool size
SQLALCHEMY_ENGINE_OPTIONS = {
    'pool_size': 20,
    'max_overflow': 40
}
```

### Out of Memory
```bash
# Check memory usage
free -m

# Restart app
supervisorctl restart fixify
```

### Slow Response Times
```bash
# Check database queries
# Enable query logging in Flask
app.config['SQLALCHEMY_ECHO'] = True
```

---

## RESOURCES

- **Heroku Deployment**: https://devcenter.heroku.com/articles/deploying-python
- **AWS Deployment**: https://docs.aws.amazon.com/elasticbeanstalk/
- **DigitalOcean**: https://docs.digitalocean.com/
- **Flask Deployment**: https://flask.palletsprojects.com/en/latest/deploying/
- **Gunicorn**: https://gunicorn.org/

---

**Choose your deployment platform and get Fixify backend live! 🚀**
