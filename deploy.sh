#!/bin/bash

# Exit on error
set -e

# Configuration
AWS_REGION="us-east-1"  # Change this to your AWS region
FUNCTION_NAME="frame-comparison-model"
IMAGE_NAME="frame-comparison-model"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_REPO="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${IMAGE_NAME}"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Starting deployment process...${NC}"

# Create ECR repository if it doesn't exist
aws ecr describe-repositories --repository-names ${IMAGE_NAME} 2>/dev/null || \
    aws ecr create-repository --repository-name ${IMAGE_NAME}

# Authenticate Docker to ECR
aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

# Force Docker to build in the right AWS ECR format
export DOCKER_BUILDKIT=0
export DOCKER_CLI_EXPERIMENTAL=enabled

# Build Docker image with the specified platform
echo -e "${YELLOW}Building Docker image...${NC}"
docker build --platform linux/amd64 --tag ${IMAGE_NAME} .

# Save Docker image to tar file
echo -e "${YELLOW}Saving Docker image to tar file...${NC}"
docker save -o ${IMAGE_NAME}.tar ${IMAGE_NAME}:latest

# Remove local Docker image to ensure a clean load
echo -e "${YELLOW}Removing local Docker image...${NC}"
docker rmi ${IMAGE_NAME}:latest

# Load Docker image from tar file
echo -e "${YELLOW}Loading Docker image from tar file...${NC}"
docker load -i ${IMAGE_NAME}.tar

# Tag and push image to ECR
echo -e "${YELLOW}Tagging and pushing image to ECR...${NC}"
docker tag ${IMAGE_NAME}:latest ${ECR_REPO}:latest
docker push ${ECR_REPO}:latest

# Update Lambda function with the new image
echo -e "${YELLOW}Updating Lambda function...${NC}"
aws lambda update-function-code \
    --function-name ${FUNCTION_NAME} \
    --image-uri ${ECR_REPO}:latest

# Wait for the update to complete
echo -e "${YELLOW}Waiting for function update to complete...${NC}"
aws lambda wait function-updated --function-name ${FUNCTION_NAME}

echo -e "${GREEN}Deployment completed successfully!${NC}"
echo -e "${GREEN}Function ARN: arn:aws:lambda:${AWS_REGION}:${ACCOUNT_ID}:function:${FUNCTION_NAME}${NC}"
