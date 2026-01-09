#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}Stopping TestBank AI Development Mode...${NC}"

docker compose -f docker-compose.dev.yml down

echo -e "${GREEN}TestBank AI Development Mode stopped.${NC}"
echo ""
echo "To start again: ./start_dev.sh"
