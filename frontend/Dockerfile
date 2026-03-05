# Use the official Node.js image (Alpine is a super small Linux version)
FROM node:20-alpine

# Set the working directory
WORKDIR /app

# Copy package.json and install dependencies
COPY package*.json ./
RUN npm install

# Copy the React source code
COPY . .

# Expose Vite's default port
EXPOSE 5173

# Run the Vite development server
# The --host flag is required for Vite to broadcast outside the Docker container
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]