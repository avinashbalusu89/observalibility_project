This repository contains an AWS-based automation that provisions and maintains New Relic alert policies derived from EC2 instance metadata

## Purpose

The goal is to ensure that every EC2 instance tagged with an "application" key has a corresponding alert policy in New Relic. The policy name is directly mapped from the tag value.

The system operates continuously to handle both new infrastructure events and existing resources.

## How It Operates

There are two execution paths:

1. Event-driven execution
   - Triggered when an EC2 instance enters the 'running' state
   - Extracts the 'application' tag
   - Creates a policy in New Relic if one does not already exist

2. Periodic reconciliation
   - Runs on a fixed interval (5 minutes)
   - Iterates across all EC2 instances
   - Ensures policy coverage is complete

## Infrastructure

The following AWS resources are provisioned:

- Lambda function (Python runtime)
- EventBridge rule for EC2 state transitions
- Scheduled EventBridge rule
- IAM role with read access to EC2

Lambda deployment is handled via an S3-backed artifact referenced in CloudFormation.

## Layout

cloudformation/  
template.yaml  

lambda/  
handler.py  
aws_inventory.py  
nr_service.py  
requirements.txt  

scripts/  
build.sh  
deploy.sh  

## Setup

Ensure the following are available:

- AWS CLI configured with appropriate permissions  
- An S3 bucket for storing deployment artifacts  
- New Relic API credentials  

## Deploy

bash
export NEW_RELIC_API_KEY=<api-key>
export NEW_RELIC_ACCOUNT_ID=<account-id>

./scripts/deploy.sh