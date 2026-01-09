FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build application
RUN npm run build

# Expose port
EXPOSE 2505

# Use Vite preview server
CMD ["npm", "run", "preview", "--", "--host", "0.0.0.0", "--port", "2505"]
