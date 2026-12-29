# EduTrack – Student Management Dashboard

## Project Overview

EduTrack is a Flask-based Student Management Dashboard that uses MongoDB for data storage.

This project demonstrates an automated Continuous Integration and Continuous Deployment (CI/CD) pipeline using **GitHub Actions, Docker, AWS Elastic Container Registry (ECR), and Amazon EC2**.

Whenever code is pushed to the `main` branch, GitHub Actions automatically:

1. Checks out the source code.
2. Installs application dependencies.
3. Runs automated tests using Pytest.
4. Builds a Docker image tagged with the Git commit SHA.
5. Pushes the image to Amazon ECR.
6. Deploys the image to an EC2 instance through SSH.
7. Verifies the application using a health check.
8. Sends a success or failure email notification.

## Technology Stack

- Python
- Flask
- MongoDB
- PyMongo
- Docker
- Git and GitHub
- GitHub Actions
- AWS EC2
- AWS Elastic Container Registry (ECR)
- AWS IAM
- Pytest
- SMTP email notifications

## Project Architecture

```text
Developer
   |
   v
GitHub Repository
   |
   v
GitHub Actions Workflow
   |
   v
Install Dependencies
   |
   v
Run Pytest
   |
   v
Build Docker Image
   |
   v
Push Image to Amazon ECR
   |
   v
Connect to EC2 through SSH
   |
   v
Pull New Docker Image
   |
   v
Replace Application Container
   |
   v
Health Check
   |
   v
Email Notification
```

If a required stage fails, subsequent deployment stages are skipped.

## CI/CD Pipeline Stages

| Stage                           | Description                                |
| ------------------------------- | ------------------------------------------ |
| Checkout                        | Retrieves the source code                  |
| Install Dependencies            | Installs Python packages                   |
| Run Tests                       | Executes automated Pytest tests            |
| Configure AWS                   | Authenticates using GitHub OIDC            |
| ECR Login                       | Authenticates Docker with Amazon ECR       |
| Build and Push Image            | Builds and pushes the SHA-tagged image     |
| Allow SSH Access                | Configures temporary SSH access            |
| Prepare SSH                     | Prepares the deployment connection         |
| Prepare Application Environment | Prepares the EC2 environment               |
| Deploy to EC2                   | Replaces the running application container |
| SSH Cleanup                     | Removes temporary SSH access               |

**Workflow file:** `.github/workflows/ci-cd.yml`

**Trigger:** Push to the `main` branch.

## Docker Image Tagging

Each Docker image is tagged using the Git commit SHA.

Example:

```text
027224426067.dkr.ecr.ap-southeast-2.amazonaws.com/student-management-dashboard:COMMIT_SHA
```

Using commit SHA tags provides traceability between the application source code and its deployed Docker image.

## AWS Infrastructure

The project uses the following AWS resources:

- **Amazon EC2:** Hosts the deployed Flask application.
- **Amazon ECR:** Stores Docker images.
- **AWS IAM:** Controls permissions for GitHub Actions and EC2.
- **Security Groups:** Control network access.
- **GitHub OIDC:** Allows GitHub Actions to assume an AWS IAM role without storing long-term AWS access keys.

### AWS Configuration

| Configuration        | Value                            |
| -------------------- | -------------------------------- |
| AWS Region           | `ap-southeast-2`                 |
| ECR Repository       | `student-management-dashboard`   |
| EC2 Public IP        | `16.176.145.5`                   |
| EC2 Username         | `ec2-user`                       |
| Application Port     | `8000`                           |
| Flask Container Port | `5000`                           |
| MongoDB Port         | `27017` (internal communication) |

## GitHub Secrets

Sensitive configuration is stored under:

**GitHub Repository → Settings → Secrets and variables → Actions → Secrets**

| Secret                  | Purpose                       |
| ----------------------- | ----------------------------- |
| `EC2_HOST`              | EC2 public IP address         |
| `EC2_SECURITY_GROUP_ID` | EC2 security group identifier |
| `EC2_USER`              | EC2 SSH username              |
| `EC2_SSH_KEY`           | Private SSH key               |
| `MONGO_URI`             | MongoDB connection string     |
| `SECRET_KEY`            | Flask application secret      |
| `SMTP_USERNAME`         | SMTP email username           |
| `SMTP_PASSWORD`         | SMTP email password           |
| `SMTP_TO`               | Notification recipient        |

Never commit private keys, passwords, or application secrets to the repository.

## GitHub Repository Variables

Non-sensitive configuration is stored under:

**GitHub Repository → Settings → Secrets and variables → Actions → Variables**

| Variable         | Value / Purpose                |
| ---------------- | ------------------------------ |
| `AWS_REGION`     | `ap-southeast-2`               |
| `ECR_REPOSITORY` | `student-management-dashboard` |
| `SMTP_SERVER`    | SMTP server hostname           |
| `SMTP_PORT`      | SMTP server port               |

## Deployment Method

This project uses **SSH-based deployment**.

GitHub Actions connects to the EC2 instance using the configured SSH key. The deployment process pulls the new Docker image from Amazon ECR and replaces the existing application container.

SSH was selected because it allows the workflow to execute Docker deployment commands directly on the EC2 instance.

AWS IAM roles provide the required permissions for AWS authentication and ECR access.

## Application Health Check

The Flask application provides a health endpoint:

```text
http://16.176.145.5:8000/health
```

The endpoint checks application availability and MongoDB connectivity.

Expected successful response:

```json
{
  "status": "healthy",
  "database": "connected"
}
```

After deployment, the workflow checks the health endpoint. Deployment is considered successful only when the health check passes.

## Email Notifications

The CI/CD pipeline sends customized email notifications through SMTP.

### Success Notification

The success email includes:

- Pipeline status: `SUCCESS`
- Branch name
- Commit SHA
- Docker image tag
- EC2 deployment target
- Application URL
- Pipeline run link
- Individual pipeline stage results

### Failure Notification

The failure email includes:

- Pipeline status: `FAILURE`
- Failed pipeline stage
- Branch name
- Commit SHA
- Docker image tag
- EC2 deployment target
- Pipeline run link
- Individual pipeline stage results

SMTP credentials are stored securely in GitHub Secrets.

## Running the Project Locally

### 1. Clone the Repository

```bash
git clone https://github.com/Ali329726/student-management-dashboard.git
cd student-management-dashboard
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Configure the application environment variables:

```text
SECRET_KEY=your-development-secret
MONGO_URI=your-mongodb-connection-string
```

Use your own development values. Do not commit your `.env` file.

### 5. Start the Application

Start the Flask application using the project's configured application entry point and environment.

### 6. Run Automated Tests

```bash
pytest -v
```

## Manual Deployment to EC2

The following outlines the manual deployment process. Use the same environment settings, Docker network, port mapping, and container configuration defined in the active GitHub Actions workflow.

### 1. Authenticate with AWS

Use an IAM identity with the required ECR permissions.

```bash
aws configure
```

### 2. Authenticate Docker with ECR

```bash
aws ecr get-login-password --region ap-southeast-2 | docker login --username AWS --password-stdin 027224426067.dkr.ecr.ap-southeast-2.amazonaws.com
```

### 3. Build and Push the Docker Image

Get the current commit SHA:

```bash
git rev-parse HEAD
```

Build the image:

```bash
docker build -t student-management-dashboard:COMMIT_SHA .
```

Tag the image:

```bash
docker tag student-management-dashboard:COMMIT_SHA 027224426067.dkr.ecr.ap-southeast-2.amazonaws.com/student-management-dashboard:COMMIT_SHA
```

Push the image:

```bash
docker push 027224426067.dkr.ecr.ap-southeast-2.amazonaws.com/student-management-dashboard:COMMIT_SHA
```

Replace `COMMIT_SHA` with the actual commit SHA.

### 4. Connect to EC2

```bash
ssh -i task-01-key.pem ec2-user@16.176.145.5
```

### 5. Pull and Deploy the Image

On EC2, authenticate Docker with ECR using the EC2 instance IAM role.

```bash
aws ecr get-login-password --region ap-southeast-2 | docker login --username AWS --password-stdin 027224426067.dkr.ecr.ap-southeast-2.amazonaws.com
```

Pull the new image:

```bash
docker pull 027224426067.dkr.ecr.ap-southeast-2.amazonaws.com/student-management-dashboard:COMMIT_SHA
```

Replace the existing application container and start the new container using the exact deployment commands and environment configuration in:

```text
.github/workflows/ci-cd.yml
```

Do not remove the MongoDB container or its persistent data when replacing the application container.

### 6. Verify Deployment

```bash
curl http://127.0.0.1:8000/health
```

The expected response should indicate a healthy application and a connected database.

## Project Screenshots

The `screenshots/` directory contains visual evidence of the project implementation, including CI/CD workflow execution and notification screenshots.

[View Project Screenshots](screenshots/)

The screenshots demonstrate:

- Successful CI/CD pipeline execution.
- Failed pipeline execution.
- Successful deployment notification.
- Failure notification.

## Security Practices

- Sensitive credentials are stored in GitHub Secrets.
- GitHub OIDC is used for AWS authentication.
- IAM roles control AWS permissions.
- SSH is used for EC2 deployment.
- Docker images use commit SHA tags.
- Application secrets are not hardcoded in source code.
- MongoDB is accessed through the configured application/database network.
- Private keys and student data are excluded from public source control.


