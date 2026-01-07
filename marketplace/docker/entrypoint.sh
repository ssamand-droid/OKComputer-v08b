#!/bin/bash

# Wait for PostgreSQL
if [ "$DATABASE_URL" ]; then
    echo "Waiting for PostgreSQL..."
    while ! nc -z $(echo $DATABASE_URL | sed 's|postgresql://.*@\(.*\):.*|\1|' | sed 's|/.*||') $(echo $DATABASE_URL | sed 's|postgresql://.*@.*:\(.*\)/.*|\1|'); do
        sleep 1
    done
    echo "PostgreSQL started"
fi

# Wait for Redis
if [ "$REDIS_URL" ]; then
    echo "Waiting for Redis..."
    while ! nc -z $(echo $REDIS_URL | sed 's|redis://\(.*\):.*|\1|' | sed 's|/.*||') $(echo $REDIS_URL | sed 's|redis://.*:\(.*\)|\1|'); do
        sleep 1
    done
    echo "Redis started"
fi

# Apply database migrations
echo "Applying database migrations..."
python manage.py migrate

# Create superuser if it doesn't exist
if [ "$DJANGO_SUPERUSER_EMAIL" ] && [ "$DJANGO_SUPERUSER_PASSWORD" ]; then
    echo "Creating superuser..."
    python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(email='$DJANGO_SUPERUSER_EMAIL').exists():
    User.objects.create_superuser(
        email='$DJANGO_SUPERUSER_EMAIL',
        username='admin',
        password='$DJANGO_SUPERUSER_PASSWORD'
    )
    print('Superuser created')
else:
    print('Superuser already exists')
"
fi

# Compile messages
if [ "$COMPILE_MESSAGES" = "true" ]; then
    echo "Compiling messages..."
    python manage.py compilemessages
fi

# Run the command
echo "Starting the application..."
exec "$@"