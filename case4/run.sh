#!/bin/sh
docker network create case4-net || true

# MySQL
docker rm -f case4-mysql
docker run -d \
    --name case4-mysql \
    --network case4-net \
    -e MYSQL_ROOT_PASSWORD=rootpassword \
    -e MYSQL_DATABASE=jokes_db \
    mysql:5.7

# phpMyAdmin
docker rm -f case4-pma
docker run -d \
    --name case4-pma \
    --network case4-net \
    -p 8080:80 \
    -e PMA_HOST=case4-mysql \
    phpmyadmin/phpmyadmin

# Python App
docker rm -f case4-app
docker run -d \
    --name case4-app \
    --network case4-net \
    -p 80:8000 \
    -e DELAY=60 \
    -v $(pwd)/app:/app \
    python:3.9-slim \
    sh -c "pip install requests mysql-connector-python && python /app/main.py"
