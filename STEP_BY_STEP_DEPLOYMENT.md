# Smart Farming Advisor - Step-by-Step Deployment Guide

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [AWS Account Setup](#aws-account-setup)
3. [Local Environment Setup](#local-environment-setup)
4. [Deploy Backend to AWS](#deploy-backend-to-aws)
5. [Test the API](#test-the-api)
6. [Run Streamlit UI Locally](#run-streamlit-ui-locally)
7. [Deploy Streamlit UI to AWS (Optional)](#deploy-streamlit-ui-to-aws)
8. [Monitoring and Maintenance](#monitoring-and-maintenance)
9. [Troubleshooting](#troubleshooting)

---

## 1. Prerequisites

### Required Accounts
- ✅ AWS Account (with billing enabled)
- ✅ Credit card for AWS (you have $200 credit)
- ✅ Email for AWS notifications

### Required Software
- ✅ Python 3.11 or higher
- ✅ Git
- ✅ Terminal/Command Prompt
- ✅ Text editor (VS Code recommended)

### Estimated Time
- **Backend deployment**: 15-20 minutes
- **Testing**: 5 minutes
- **UI setup**: 10 minutes
- **Total**: ~35-45 minutes

---

## 2. AWS Account Setup

### Step 2.1: Create AWS Account (if you don't have one)

1. Go to https://aws.amazon.com/
2. Click "Create an AWS Account"
3. Follow the registration process
4. Add payment method (credit card)
5. Verify your identity (phone verification)
6. Choose "Basic Support" (free tier)

### Step 2.2: Request AWS Bedrock Access

**IMPORTANT**: This is required before deployment!

1. **Log in to AWS Console**
   - Go to https://console.aws.amazon.com/
   - Sign in with your credentials

2. **Navigate to Bedrock**
   - In the search bar, type "Bedrock"
   - Click on "Amazon Bedrock"
   - **Make sure you're in ap-south-1 (Mumbai) region** (top-right corner)

3. **Request Model Access**
   - In the left sidebar, click "Model access"
   - Click "Manage model access" button
   - Find and enable these models:
     - ✅ **Anthropic → Claude 3 Haiku**
     - ✅ **Amazon → Titan Embeddings G1 - Text**
   - Click "Request model access"
   - Wait for approval (usually instant, max 5 minutes)

4. **Verify Access**
   - Refresh the page
   - Both models should show "Access granted" ✅

### Step 2.3: Create IAM User (for CLI access)

1. **Go to IAM Console**
   - Search for "IAM" in AWS Console
   - Click "Users" in left sidebar
   - Click "Create user"

2. **User Details**
   - User name: `farming-advisor-deployer`
   - Check "Provide user access to AWS Management Console" (optional)
   - Click "Next"

3. **Set Permissions**
   - Select "Attach policies directly"
   - Add these policies:
     - ✅ `AdministratorAccess` (for deployment)
     - Note: In production, use more restrictive policies
   - Click "Next"

4. **Create User**
   - Review and click "Create user"
   - **IMPORTANT**: Download or copy the credentials:
     - Access Key ID
     - Secret Access Key
   - Save these securely!

---

## 3. Local Environment Setup

### Step 3.1: Install Python 3.11

**Windows:**
```bash
# Download from python.org
# https://www.python.org/downloads/
# Make sure to check "Add Python to PATH"
```

**macOS:**
```bash
brew install python@3.11
```

**Linux:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

**Verify Installation:**
```bash
python3.11 --version
# Should show: Python 3.11.x
```

### Step 3.2: Install AWS CLI

**Windows:**
```bash
# Download MSI installer from:
# https://awscli.amazonaws.com/AWSCLIV2.msi
# Run the installer
```

**macOS:**
```bash
brew install awscli
```

**Linux:**
```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```

**Verify Installation:**
```bash
aws --version
# Should show: aws-cli/2.x.x
```

### Step 3.3: Configure AWS CLI

```bash
aws configure
```

**Enter the following when prompted:**
```
AWS Access Key ID: [Your Access Key from Step 2.3]
AWS Secret Access Key: [Your Secret Key from Step 2.3]
Default region name: ap-south-1
Default output format: json
```

**Verify Configuration:**
```bash
aws sts get-caller-identity
# Should show your AWS account details
```

### Step 3.4: Install SAM CLI

**Windows:**
```bash
# Download MSI installer from:
# https://github.com/aws/aws-sam-cli/releases/latest/download/AWS_SAM_CLI_64_PY3.msi
# Run the installer
```

**macOS:**
```bash
brew install aws-sam-cli
```

**Linux:**
```bash
# Download the installer
wget https://github.com/aws/aws-sam-cli/releases/latest/download/aws-sam-cli-linux-x86_64.zip
unzip aws-sam-cli-linux-x86_64.zip -d sam-installation
sudo ./sam-installation/install
```

**Verify Installation:**
```bash
sam --version
# Should show: SAM CLI, version 1.x.x
```

### Step 3.5: Install Docker (Optional, for UI deployment)

**Windows/macOS:**
- Download Docker Desktop from https://www.docker.com/products/docker-desktop
- Install and start Docker Desktop

**Linux:**
```bash
sudo apt update
sudo apt install docker.io
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker $USER
# Log out and log back in
```

**Verify Installation:**
```bash
docker --version
# Should show: Docker version 20.x.x
```

### Step 3.6: Clone the Project

```bash
# Create a directory for the project
mkdir ~/projects
cd ~/projects

# If you have the code in a Git repository:
git clone <your-repository-url>
cd smart-farming-advisor

# If you have the code locally, navigate to it:
cd /path/to/smart-farming-advisor
```

### Step 3.7: Install Python Dependencies

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## 4. Deploy Backend to AWS

### Step 4.1: Review the SAM Template

```bash
# Open template.yaml to review
cat template.yaml
```

**What will be created:**
- ✅ S3 bucket for data storage
- ✅ DynamoDB table for caching
- ✅ Lambda function (Orchestrator)
- ✅ API Gateway REST API
- ✅ CloudWatch log groups
- ✅ CloudWatch alarms (budget, errors)
- ✅ IAM roles and policies

### Step 4.2: Build the SAM Application

```bash
# Build the application
sam build

# This will:
# - Package Python code
# - Install dependencies
# - Prepare for deployment
```

**Expected Output:**
```
Build Succeeded

Built Artifacts  : .aws-sam/build
Built Template   : .aws-sam/build/template.yaml
```

### Step 4.3: Deploy to AWS

```bash
# Deploy with guided mode (first time)
sam deploy --guided
```

**Answer the prompts:**

```
Stack Name [sam-app]: farming-advisor-dev
AWS Region [ap-south-1]: ap-south-1
Parameter Environment [dev]: dev
Confirm changes before deploy [Y/n]: Y
Allow SAM CLI IAM role creation [Y/n]: Y
Disable rollback [y/N]: N
OrchestratorFunction may not have authorization defined, Is this okay? [y/N]: y
Save arguments to configuration file [Y/n]: Y
SAM configuration file [samconfig.toml]: samconfig.toml
SAM configuration environment [default]: default
```

**Deployment Process:**
```
Creating CloudFormation stack...
├── Creating S3 bucket
├── Creating DynamoDB table
├── Creating Lambda function
├── Creating API Gateway
├── Creating CloudWatch alarms
└── Setting up IAM roles

Estimated time: 5-10 minutes
```

**Wait for completion:**
```
Successfully created/updated stack - farming-advisor-dev in ap-south-1
```

### Step 4.4: Get Deployment Outputs

```bash
# Get the API endpoint
aws cloudformation describe-stacks \
    --stack-name farming-advisor-dev \
    --region ap-south-1 \
    --query 'Stacks[0].Outputs[?OutputKey==`ApiEndpoint`].OutputValue' \
    --output text
```

**Save this URL!** You'll need it for testing.

Example output:
```
https://abc123xyz.execute-api.ap-south-1.amazonaws.com/dev/analyze
```

### Step 4.5: Verify Deployment

```bash
# Check Lambda function
aws lambda get-function \
    --function-name farming-advisor-orchestrator-dev \
    --region ap-south-1

# Check DynamoDB table
aws dynamodb describe-table \
    --table-name farming-advisor-cache-dev \
    --region ap-south-1

# Check S3 bucket
aws s3 ls | grep farming-advisor
```

---

## 5. Test the API

### Step 5.1: Test with Sample Request

```bash
# Set your API endpoint
export API_ENDPOINT="<your-api-endpoint-from-step-4.4>"

# Test with sample request
curl -X POST $API_ENDPOINT \
    -H "Content-Type: application/json" \
    -d @sample_request.json
```

### Step 5.2: Expected Response

You should see a JSON response with:
```json
{
  "report_text": "Namaste Farmer! 🙏\n\n...",
  "visual_indicators": {
    "soil": "🟢",
    "weather": "🟡",
    "price_volatility": "🟢",
    "overall": "🟡"
  },
  "soil_analysis": {...},
  "weather_prediction": {...},
  "yield_prediction": {...},
  "price_forecast": {...},
  "recommendations": [...],
  "disclaimers": [...],
  "cached": false
}
```

### Step 5.3: Test Caching

```bash
# Run the same request again
curl -X POST $API_ENDPOINT \
    -H "Content-Type: application/json" \
    -d @sample_request.json
```

**Second response should:**
- Return much faster (< 1 second)
- Have `"cached": true`
- Be identical to first response

### Step 5.4: Check CloudWatch Logs

```bash
# View Lambda logs
aws logs tail /aws/lambda/farming-advisor-orchestrator-dev \
    --follow \
    --region ap-south-1
```

---

## 6. Run Streamlit UI Locally

### Step 6.1: Set API Endpoint

```bash
# Set environment variable
export API_ENDPOINT="<your-api-endpoint>"

# On Windows:
set API_ENDPOINT=<your-api-endpoint>
```

### Step 6.2: Run Streamlit

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run Streamlit
streamlit run src/ui/streamlit_app.py
```

**Expected Output:**
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.1.x:8501
```

### Step 6.3: Test the UI

1. **Open browser** to http://localhost:8501

2. **Step 1: Location**
   - Select State: Maharashtra
   - Enter District: Pune
   - Click "Next"

3. **Step 2: Crop**
   - Select Crop: Rice
   - Select Planting Date: (any future date)
   - Enter Land Area: 2.5 hectares
   - Click "Next"

4. **Step 3: Soil**
   - Select "Yes" for soil test
   - Enter values (or use defaults)
   - Click "Next"

5. **Step 4: Crop History**
   - Add previous crops (optional)
   - Click "Analyze"

6. **Step 5: Analysis**
   - Watch progress bar
   - Wait for API response (~30-45 seconds first time)

7. **Step 6: Results**
   - View comprehensive report
   - Check all tabs (Overview, Soil, Weather, Yield, Prices)
   - Review recommendations

---

## 7. Deploy Streamlit UI to AWS (Optional)

### Step 7.1: Build Docker Image

```bash
cd src/ui

# Build Docker image
docker build -t farming-advisor-ui .
```

### Step 7.2: Create ECR Repository

```bash
# Create repository
aws ecr create-repository \
    --repository-name farming-advisor-ui \
    --region ap-south-1

# Get repository URI
aws ecr describe-repositories \
    --repository-names farming-advisor-ui \
    --region ap-south-1 \
    --query 'repositories[0].repositoryUri' \
    --output text
```

Save the URI (e.g., `123456789.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui`)

### Step 7.3: Push to ECR

```bash
# Get your AWS account ID
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Login to ECR
aws ecr get-login-password --region ap-south-1 | \
    docker login --username AWS --password-stdin \
    $AWS_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com

# Tag image
docker tag farming-advisor-ui:latest \
    $AWS_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui:latest

# Push image
docker push $AWS_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui:latest
```

### Step 7.4: Create ECS Cluster (via AWS Console)

1. **Go to ECS Console**
   - Search for "ECS" in AWS Console
   - Click "Create cluster"

2. **Cluster Configuration**
   - Cluster name: `farming-advisor-cluster`
   - Infrastructure: AWS Fargate
   - Click "Create"

3. **Create Task Definition**
   - Click "Task definitions" → "Create new task definition"
   - Family: `farming-advisor-ui-task`
   - Launch type: Fargate
   - CPU: 0.25 vCPU
   - Memory: 0.5 GB
   - Container:
     - Name: `farming-advisor-ui`
     - Image URI: `<your-ecr-uri>:latest`
     - Port: 8501
     - Environment variables:
       - `API_ENDPOINT`: `<your-api-endpoint>`
   - Click "Create"

4. **Create Service**
   - Go to cluster → "Create service"
   - Launch type: Fargate
   - Task definition: `farming-advisor-ui-task`
   - Service name: `farming-advisor-ui-service`
   - Number of tasks: 1
   - Load balancer: Application Load Balancer
   - Create new ALB
   - Target group: Create new
   - Health check path: `/_stcore/health`
   - Click "Create"

5. **Get ALB DNS**
   - Go to EC2 → Load Balancers
   - Find your ALB
   - Copy DNS name
   - Access UI at: `http://<alb-dns-name>`

---

## 8. Monitoring and Maintenance

### Step 8.1: View CloudWatch Dashboard

1. **Go to CloudWatch Console**
   - Search for "CloudWatch" in AWS Console

2. **View Metrics**
   - Lambda: Invocations, Duration, Errors
   - DynamoDB: Read/Write capacity, Throttles
   - API Gateway: Requests, Latency

3. **View Logs**
   - Log groups → `/aws/lambda/farming-advisor-orchestrator-dev`
   - Filter by error: `?ERROR ?Error ?error`

### Step 8.2: Check Costs

```bash
# View current month costs
aws ce get-cost-and-usage \
    --time-period Start=2024-01-01,End=2024-01-31 \
    --granularity MONTHLY \
    --metrics BlendedCost \
    --region us-east-1
```

**Or use AWS Console:**
- Go to "Billing Dashboard"
- View "Cost Explorer"
- Check "Bills" for detailed breakdown

### Step 8.3: Set Up Budget Alerts

1. **Go to AWS Budgets**
   - Search for "Budgets" in AWS Console

2. **Create Budget**
   - Budget type: Cost budget
   - Name: `farming-advisor-monthly-budget`
   - Amount: $180
   - Alert threshold: 80% ($144)
   - Email: your-email@example.com

---

## 9. Troubleshooting

### Issue 1: Bedrock Access Denied

**Error:**
```
AccessDeniedException: Could not access model
```

**Solution:**
1. Go to Bedrock console
2. Check "Model access"
3. Ensure Claude 3 Haiku and Titan Embeddings are "Access granted"
4. Wait 5 minutes and try again

### Issue 2: Lambda Timeout

**Error:**
```
Task timed out after 60.00 seconds
```

**Solution:**
```bash
# Increase timeout in template.yaml
Timeout: 120  # Change from 60 to 120

# Redeploy
sam build && sam deploy
```

### Issue 3: ChromaDB Not Loading

**Error:**
```
No ChromaDB data found in S3
```

**Solution:**
- This is expected on first deployment
- ChromaDB will initialize empty
- Upload data later or system will work with empty knowledge base

### Issue 4: High Costs

**Check:**
```bash
# View Bedrock usage
aws cloudwatch get-metric-statistics \
    --namespace AWS/Bedrock \
    --metric-name InvocationCount \
    --start-time 2024-01-01T00:00:00Z \
    --end-time 2024-01-31T23:59:59Z \
    --period 86400 \
    --statistics Sum \
    --region ap-south-1
```

**Solutions:**
- Verify caching is working (check DynamoDB)
- Reduce Lambda memory if possible
- Check for unexpected traffic

### Issue 5: API Gateway 502 Error

**Error:**
```
{"message": "Internal server error"}
```

**Solution:**
1. Check Lambda logs in CloudWatch
2. Look for Python errors
3. Verify all dependencies are installed
4. Check Lambda has correct IAM permissions

---

## 🎉 Congratulations!

You've successfully deployed the Smart Farming Advisor!

### What You've Accomplished:
✅ Deployed complete AI system to AWS
✅ Set up API Gateway endpoint
✅ Configured caching for cost optimization
✅ Tested the system end-to-end
✅ Set up monitoring and alerts

### Next Steps:
1. Upload real Indian agricultural data to S3
2. Test with different crops and locations
3. Share with farmers for feedback
4. Monitor costs and optimize
5. Add more features as needed

### Support:
- Check DEPLOYMENT_GUIDE.md for more details
- Review SYSTEM_FLOW_EXPLAINED.md for architecture
- See TROUBLESHOOTING section above

**Happy Farming! 🌾🇮🇳**
