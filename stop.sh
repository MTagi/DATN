#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}Stopping TestBank AI...${NC}"

docker compose down

echo -e "${GREEN}TestBank AI stopped.${NC}"
echo ""
echo "To start again: ./start.sh"
