#!/usr/bin/env bash
set -euo pipefail

STACK_NAME="nr-policy-reconciler"
REGION="us-east-1"
S3_BUCKET="<your-bucket-name>"
ARTIFACT="lambda.zip"

# Validate required env vars
: "${NEW_RELIC_API_KEY:?Need to set NEW_RELIC_API_KEY}"
: "${NEW_RELIC_ACCOUNT_ID:?Need to set NEW_RELIC_ACCOUNT_ID}"

echo "Building Lambda package"
./scripts/build.sh

echo "Uploading artifact to S3"
aws s3 cp $ARTIFACT s3://$S3_BUCKET/$ARTIFACT --region $REGION

echo "Deploying CloudFormation stack"
aws cloudformation deploy \
  --region $REGION \
  --template-file cloudformation/template.yaml \
  --stack-name $STACK_NAME \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides \
    NewRelicApiKey=$NEW_RELIC_API_KEY \
    NewRelicAccountId=$NEW_RELIC_ACCOUNT_ID \
    ArtifactBucket=$S3_BUCKET \
    ArtifactKey=$ARTIFACT

echo "Deployment completed"