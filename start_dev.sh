#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== TestBank AI - Development Mode ===${NC}"
echo ""

# Check if .env file exists
if [ ! -f backend/.env ]; then
    echo -e "${YELLOW}Warning: backend/.env file not found${NC}"
    echo "Creating backend/.env from example..."
    if [ -f .env.example ]; then
        cp .env.example backend/.env
        echo -e "${RED}Please edit backend/.env file and configure your settings${NC}"
        exit 1
    else
        echo -e "${RED}Error: .env.example not found. Please create backend/.env manually${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}Starting TestBank AI in Development Mode...${NC}"
echo -e "${YELLOW}⚡ Hot-reloading enabled for both frontend and backend${NC}"
echo ""

# Start docker compose with dev configuration
docker compose -f docker-compose.dev.yml up --build -d

echo ""
echo -e "${GREEN}TestBank AI Development Mode is starting...${NC}"
echo ""
echo "Services:"
echo "  - Frontend (Dev): http://localhost:85"
echo "  - Backend API (Hot Reload): http://localhost:85/api"
echo "  - API Docs: http://localhost:85/docs"
echo "  - Database: localhost:1805"
echo "  - pgAdmin: http://localhost:5050 (admin@admin.com / admin)"
echo ""
echo -e "${YELLOW}Development Features:${NC}"
echo "  ✅ Frontend hot-reloading (Vite dev mode)"
echo "  ✅ Backend auto-restart on code changes"
echo "  ✅ Source code mounted as volumes"
echo "  ✅ Database with persistent storage"
echo ""
echo -e "${BLUE}Useful commands:${NC}"
echo "  View logs:     docker compose -f docker-compose.dev.yml logs -f"
echo "  Backend logs:  docker compose -f docker-compose.dev.yml logs -f backend"
echo "  Frontend logs: docker compose -f docker-compose.dev.yml logs -f frontend"
echo "  DB logs:       docker compose -f docker-compose.dev.yml logs -f db"
echo "  Stop:          ./stop_dev.sh"
echo "  Or:            docker compose -f docker-compose.dev.yml down"
echo ""
echo -e "${GREEN}Happy coding! 🚀${NC}"
