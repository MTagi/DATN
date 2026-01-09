#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== TestBank AI - Build ===${NC}"
echo ""

# Check if .env file exists
if [ ! -f backend/.env ]; then
    echo -e "${YELLOW}Warning: backend/.env file not found${NC}"
    echo "Creating backend/.env from example..."
    if [ -f .env.example ]; then
        cp .env.example backend/.env
        echo -e "${RED}Please edit backend/.env file and configure your settings${NC}"
    else
        echo -e "${RED}Error: .env.example not found. Please create backend/.env manually${NC}"
    fi
fi

echo -e "${GREEN}Building TestBank AI...${NC}"
echo ""

# Build all services
docker compose up --build -d

echo ""
echo -e "${GREEN}TestBank AI is starting...${NC}"
echo ""
echo "Services:"
echo "  - Frontend: http://localhost:85"
echo "  - Backend API: http://localhost:85/api"
echo "  - API Docs: http://localhost:85/docs"
echo "  - Database: localhost:1805"
echo ""
echo "To view logs:"
echo "  docker compose logs -f"
echo ""
echo "To stop:"
echo "  ./stop.sh"
echo "  or: docker compose down"
