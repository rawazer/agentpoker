# Use Node + Python base
FROM node:20-slim

# Install Python, pip, and supervisor
RUN apt-get update && apt-get install -y python3 python3-pip supervisor && apt-get clean

# Create working directory
WORKDIR /app

# Copy all project files
COPY . .

# Install dependencies
RUN pip3 install -r requirements.txt
RUN npm install

# Expose Flask port
EXPOSE 8080

# Copy supervisor config
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Run both processes
CMD ["/usr/bin/supervisord"]
