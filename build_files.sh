#!/bin/bash
# Build script for Vercel deployment

echo "🚀 Starting build process..."

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create static directories if they don't exist
mkdir -p static
mkdir -p staticfiles

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput --clear

# Ensure admin static files are properly copied
echo "🔧 Ensuring admin static files are available..."
if [ -d "staticfiles/admin" ]; then
    echo "✅ Admin static files found"
else
    echo "⚠️  Admin static files not found, trying to fix..."
    # Force collection with verbosity
    python manage.py collectstatic --noinput --verbosity=2
fi

# Run database migrations
echo "🗄️ Running database migrations..."
python manage.py migrate

# Create sample data
echo "📊 Creating sample data..."
python manage.py create_sample_data

# Fix admin user role
echo "👑 Fixing admin user role..."
python manage.py fix_admin

echo "✅ Build process completed!" 