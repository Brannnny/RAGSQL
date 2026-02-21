# Cloud Deployment Guide for RAGSQL

This guide covers deploying RAGSQL to AWS and Azure using Infrastructure-as-Code (Terraform, CDK, Bicep) with secure, scalable multi-cloud architectures.

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [AWS Deployment Options](#aws-deployment-options)
- [Azure Deployment Options](#azure-deployment-options)
- [Infrastructure-as-Code Approaches](#infrastructure-as-code-approaches)
- [Multi-Cloud Architecture](#multi-cloud-architecture)
- [Security Considerations](#security-considerations)
- [Scalability Patterns](#scalability-patterns)
- [Cost Optimization](#cost-optimization)
- [Recommended Architectures](#recommended-architectures)
- [Implementation Strategy](#implementation-strategy)

## Architecture Overview

RAGSQL consists of the following components that need to be deployed:

1. **PostgreSQL with pgvector** - Vector database for schema embeddings
2. **RAGSQL Application** - Python/FastAPI service for SQL generation
3. **LLM Service** - OpenAI API or cloud-native alternatives (Bedrock, Azure OpenAI)
4. **Schema Storage** - YAML files stored in object storage (S3/Blob Storage)
5. **API Gateway** - Entry point for client requests

## AWS Deployment Options

### Option 1: Serverless Architecture (Lambda + Bedrock)

**Components:**
- **API Gateway** → Lambda functions (RAGSQL logic)
- **AWS Bedrock** → Claude/Sonnet models instead of OpenAI
- **RDS PostgreSQL** → With pgvector extension
- **S3** → Schema file storage
- **Lambda** → Embeddings using Bedrock Titan Embeddings

**Pros:**
- Pay-per-use pricing model
- Automatic scaling
- Minimal infrastructure management
- No server maintenance

**Cons:**
- Cold start latency
- Lambda timeout limits (15 minutes max)
- RDS costs for vector database
- Limited control over execution environment

**Use Case:** Low to medium traffic, cost-sensitive deployments

### Option 2: Containerized Architecture (ECS/EKS + Bedrock)

**Components:**
- **ECS Fargate** or **EKS** → RAGSQL containers
- **Application Load Balancer** → Traffic distribution
- **AWS Bedrock** → LLM inference
- **RDS PostgreSQL** → Vector database with pgvector
- **S3** → Schema storage
- **ECR** → Container image registry

**Pros:**
- Better for long-running processes
- More control over environment
- Horizontal scaling capabilities
- Better performance than Lambda

**Cons:**
- More complex setup
- Higher baseline costs
- Container orchestration overhead

**Use Case:** High traffic, production workloads, need for fine-grained control

### Option 3: SageMaker Integration (ML-Focused)

**Components:**
- **SageMaker Endpoints** → Embeddings and LLM inference
- **SageMaker Processing** → Batch schema indexing
- **RDS PostgreSQL** → Vector store
- **Lambda/ECS** → API layer
- **S3** → Model artifacts and schemas

**Pros:**
- Optimized for ML workloads
- Built-in model versioning
- A/B testing capabilities
- Model monitoring

**Cons:**
- Higher costs
- More AWS-specific
- Steeper learning curve

**Use Case:** ML-heavy workloads, model experimentation, enterprise ML requirements

## Azure Deployment Options

### Option 1: Azure Container Apps + Azure OpenAI

**Components:**
- **Azure Container Apps** → RAGSQL application (serverless containers)
- **Azure OpenAI Service** → GPT-4, embeddings (native integration)
- **Azure Database for PostgreSQL** → With pgvector extension
- **Azure Blob Storage** → Schema files
- **Azure Application Gateway** → Load balancing and SSL termination

**Pros:**
- Native Azure OpenAI integration
- Serverless containers with auto-scaling
- Built-in monitoring and logging
- Easy integration with other Azure services

**Cons:**
- Azure-specific (vendor lock-in)
- Requires Azure OpenAI access approval
- Limited to Azure ecosystem

**Use Case:** Azure-native organizations, need for Azure OpenAI

### Option 2: AKS (Kubernetes) + Azure AI Foundry

**Components:**
- **AKS Cluster** → RAGSQL pods
- **Azure AI Foundry** → ML orchestration and workflows
- **Azure OpenAI Service** → LLM inference
- **Azure Database for PostgreSQL** → Vector database
- **Azure ML** → Custom models (optional)
- **Azure Blob Storage** → Schemas

**Pros:**
- Full Kubernetes control
- AI Foundry for ML workflows
- Enterprise-ready
- Hybrid cloud support
- Advanced ML capabilities

**Cons:**
- Complex setup and management
- Higher operational overhead
- Requires Kubernetes expertise
- Higher costs

**Use Case:** Enterprise deployments, complex ML workflows, multi-cloud strategies

### Option 3: Azure Functions + Azure OpenAI

**Components:**
- **Azure Functions** → Serverless API endpoints
- **Azure OpenAI Service** → LLM and embeddings
- **Azure Database for PostgreSQL** → Vector store
- **Azure Blob Storage** → Schema storage
- **Azure API Management** → API gateway, rate limiting

**Pros:**
- True serverless architecture
- Cost-effective for low traffic
- Automatic scaling
- Pay-per-execution

**Cons:**
- Function timeout limits (10 minutes default, 30 minutes max)
- Cold start issues
- Limited execution time
- Less control

**Use Case:** Low traffic, event-driven workloads, cost optimization

## Infrastructure-as-Code Approaches

### Terraform (Multi-Cloud)

**Best for:** Multi-cloud deployments, team collaboration, state management

**Project Structure:**
```
terraform/
├── aws/
│   ├── main.tf              # Core resources
│   ├── rds.tf               # PostgreSQL with pgvector
│   ├── ecs.tf               # ECS cluster and service
│   ├── lambda.tf             # Lambda functions
│   ├── bedrock.tf            # Bedrock configuration
│   ├── networking.tf         # VPC, subnets, security groups
│   ├── iam.tf                # IAM roles and policies
│   ├── outputs.tf            # Output values
│   └── variables.tf         # Input variables
├── azure/
│   ├── main.tf
│   ├── postgres.tf
│   ├── container-apps.tf
│   ├── openai.tf
│   ├── networking.tf
│   └── variables.tf
├── modules/
│   ├── ragsql-app/          # Reusable RAGSQL module
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── outputs.tf
│   └── vector-db/            # Reusable vector DB module
│       ├── main.tf
│       ├── variables.tf
│       └── outputs.tf
└── environments/
    ├── dev/
    │   └── terraform.tfvars
    ├── staging/
    │   └── terraform.tfvars
    └── prod/
        └── terraform.tfvars
```

**Key Features:**
- Multi-cloud support
- Large module ecosystem
- State management (local or remote)
- Plan before apply
- Workspace support for environments

**Example Terraform Snippet:**
```hcl
# AWS RDS with pgvector
resource "aws_db_instance" "ragsql_postgres" {
  identifier     = "ragsql-postgres"
  engine         = "postgres"
  engine_version = "14.9"
  instance_class = "db.t3.medium"
  
  allocated_storage     = 100
  storage_encrypted     = true
  db_name               = "ragsql"
  username              = "postgres"
  password              = var.db_password
  
  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name
  
  backup_retention_period = 7
  skip_final_snapshot     = false
}

# Enable pgvector extension
resource "aws_db_parameter_group" "pgvector" {
  name   = "ragsql-pgvector"
  family = "postgres14"
  
  parameter {
    name  = "shared_preload_libraries"
    value = "pgvector"
  }
}
```

### AWS CDK (TypeScript/Python)

**Best for:** AWS-only deployments, developers familiar with Python/TypeScript

**Project Structure:**
```
cdk/
├── app.py                    # CDK app entry point
├── ragsql_stack.py           # Main stack
├── constructs/
│   ├── bedrock_construct.py   # Bedrock setup
│   ├── rds_construct.py      # RDS with pgvector
│   ├── ecs_construct.py      # ECS cluster/service
│   ├── lambda_construct.py   # Lambda functions
│   └── networking_construct.py
├── tests/
│   └── test_ragsql_stack.py
├── requirements.txt
└── cdk.json
```

**Key Features:**
- Familiar programming languages (Python/TypeScript)
- Type safety
- AWS-native
- Higher-level abstractions
- Unit testing support

**Example CDK Snippet:**
```python
from aws_cdk import (
    Stack,
    aws_ecs as ecs,
    aws_rds as rds,
    aws_bedrock as bedrock
)

class RagsqlStack(Stack):
    def __init__(self, scope, construct_id, **kwargs):
        super().__init__(scope, construct_id, **kwargs)
        
        # RDS with pgvector
        self.db = rds.DatabaseInstance(
            self, "RagsqlPostgres",
            engine=rds.DatabaseInstanceEngine.postgres(
                version=rds.PostgresEngineVersion.VER_14_9
            ),
            instance_type=ec2.InstanceType.of(
                ec2.InstanceClass.T3, ec2.InstanceSize.MEDIUM
            ),
            vpc=self.vpc,
            database_name="ragsql"
        )
        
        # ECS Fargate Service
        self.fargate_service = ecs.FargateService(
            self, "RagsqlService",
            cluster=self.cluster,
            task_definition=self.task_definition,
            desired_count=2
        )
```

### Azure Bicep

**Best for:** Azure-only deployments, cleaner ARM templates

**Project Structure:**
```
bicep/
├── main.bicep                 # Main template
├── modules/
│   ├── ragsql-app.bicep      # RAGSQL application module
│   ├── postgres.bicep         # PostgreSQL module
│   ├── container-apps.bicep   # Container Apps module
│   ├── openai.bicep           # Azure OpenAI module
│   └── networking.bicep       # Network resources
├── parameters/
│   ├── dev.bicepparam
│   ├── staging.bicepparam
│   └── prod.bicepparam
└── README.md
```

**Key Features:**
- Azure-native
- Cleaner syntax than ARM
- Good tooling support
- Module reusability
- Parameter files for environments

**Example Bicep Snippet:**
```bicep
// PostgreSQL with pgvector
resource postgresServer 'Microsoft.DBforPostgreSQL/flexibleServers@2023-06-01-preview' = {
  name: 'ragsql-postgres'
  location: location
  sku: {
    name: 'Standard_D2s_v3'
    tier: 'GeneralPurpose'
  }
  properties: {
    administratorLogin: adminUsername
    administratorLoginPassword: adminPassword
    version: '14'
    storage: {
      storageSizeGB: 128
    }
  }
}

// Enable pgvector extension
resource pgvectorExtension 'Microsoft.DBforPostgreSQL/flexibleServers/databases/extensions@2023-06-01-preview' = {
  parent: postgresServer
  name: 'vector'
}
```

## Multi-Cloud Architecture

### Hybrid Approach

**Primary (AWS):**
- Production workload
- ECS/EKS with Bedrock
- RDS PostgreSQL

**Secondary (Azure):**
- Disaster recovery
- Secondary region
- AKS with Azure OpenAI

**Shared Components:**
- Schema sync via S3/Azure Blob Storage
- Cross-cloud monitoring
- Unified API gateway (optional)

### Cloud-Agnostic Components

1. **Container Images**
   - Build once, deploy anywhere
   - Store in both ECR and Azure Container Registry
   - Use same image tags

2. **Schema Storage**
   - S3 and Azure Blob Storage
   - Sync mechanism (Lambda/Function)
   - Version control

3. **Secrets Management**
   - AWS Secrets Manager
   - Azure Key Vault
   - Sync between clouds

4. **Monitoring**
   - CloudWatch (AWS)
   - Azure Monitor (Azure)
   - Third-party tools (Datadog, New Relic)

## Security Considerations

### 1. Network Security

**AWS:**
- Private subnets for databases
- VPC endpoints for AWS services
- Security groups with least privilege
- Network ACLs for additional layer

**Azure:**
- Private endpoints for databases
- Network Security Groups (NSGs)
- Virtual Network isolation
- Private Link for services

**Best Practices:**
- No public internet access for databases
- Use VPC peering for private connectivity
- Implement network segmentation
- Use VPN/ExpressRoute for on-premises

### 2. Authentication & Authorization

**AWS:**
- IAM roles for services (no keys)
- IAM policies with least privilege
- Cognito for user authentication
- API Gateway authorizers

**Azure:**
- Managed Identity (no secrets)
- Role-Based Access Control (RBAC)
- Azure AD for authentication
- API Management policies

**Best Practices:**
- Never hardcode credentials
- Use service principals/managed identities
- Implement OAuth2 for API access
- Regular credential rotation

### 3. Data Security

**Encryption:**
- At rest: RDS/Azure DB encryption
- In transit: TLS 1.2+
- Application-level encryption for sensitive data

**Database Security:**
- Private subnets only
- SSL/TLS required
- Encrypted backups
- Audit logging enabled

**Secrets Management:**
- AWS Secrets Manager
- Azure Key Vault
- No secrets in code or config files
- Automatic rotation

### 4. Application Security

- Input validation
- SQL injection prevention (already in RAGSQL)
- Rate limiting
- DDoS protection (WAF)
- Security headers
- Regular dependency updates

## Scalability Patterns

### 1. Horizontal Scaling

**ECS/EKS:**
- Auto-scaling based on CPU/memory
- Target tracking policies
- Scheduled scaling for predictable loads

**Azure Container Apps:**
- Built-in auto-scaling
- Scale rules (HTTP, CPU, memory)
- Min/max replica configuration

**Configuration:**
```yaml
# ECS Auto Scaling
MinCapacity: 2
MaxCapacity: 10
TargetTrackingScalingPolicy:
  TargetValue: 70.0  # CPU utilization
```

### 2. Caching Strategy

**Embedding Cache:**
- Redis/ElastiCache for query embeddings
- Reduce API calls to OpenAI/Bedrock
- TTL-based invalidation

**API Response Cache:**
- CloudFront (AWS) / Azure CDN
- API Gateway caching
- Reduce database load

**Database Connection Pooling:**
- PgBouncer for PostgreSQL
- Reduce connection overhead
- Better resource utilization

### 3. Database Scaling

**Read Replicas:**
- RDS read replicas (AWS)
- Azure DB read replicas
- Separate read/write endpoints

**Connection Pooling:**
- PgBouncer sidecar
- RDS Proxy (AWS)
- Azure Database connection pooling

**Partitioning:**
- Schema version partitioning
- Separate databases per version (if needed)

### 4. Async Processing

**Batch Operations:**
- SQS + Lambda for schema indexing
- Azure Service Bus + Functions
- Process large schema updates asynchronously

**Queue Configuration:**
- Dead letter queues
- Retry policies
- Visibility timeout

## Cost Optimization

### 1. Right-Sizing

**Start Small:**
- Begin with minimal resources
- Monitor and scale up
- Use auto-scaling

**Reserved Instances:**
- RDS reserved instances (1-3 years)
- Azure Reserved VM Instances
- Significant savings (30-60%)

**Spot Instances:**
- EKS spot node groups
- Azure Spot VMs
- For non-critical workloads

### 2. Serverless Where Possible

**Lambda/Azure Functions:**
- Pay per execution
- No idle costs
- Good for sporadic traffic

**Fargate/Container Apps:**
- Pay per vCPU/memory used
- No EC2 management
- Automatic scaling

### 3. Managed Services

**RDS vs Self-Managed:**
- RDS: Higher cost, less management
- Self-managed: Lower cost, more work
- Consider managed for production

**Storage Optimization:**
- S3 lifecycle policies
- Azure Blob tiering
- Archive old schemas

### 4. Monitoring Costs

- CloudWatch Cost Explorer (AWS)
- Azure Cost Management
- Set up budgets and alerts
- Regular cost reviews

## Recommended Architectures

### AWS Production Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Internet                              │
└────────────────────┬────────────────────────────────────┘
                     │
            ┌────────▼────────┐
            │  API Gateway     │  (WAF, Rate Limiting)
            │  + CloudFront    │
            └────────┬─────────┘
                     │
        ┌────────────▼────────────┐
        │   ECS Fargate Cluster   │
        │  ┌────────────────────┐  │
        │  │  RAGSQL Container  │  │  (Auto-scaling: 2-10)
        │  │  (FastAPI)         │  │
        │  └─────────┬──────────┘  │
        └────────────┼─────────────┘
                     │
        ┌────────────┼─────────────┐
        │            │             │
   ┌────▼────┐  ┌───▼────┐  ┌────▼─────┐
   │ Bedrock │  │   RDS  │  │    S3    │
   │(Claude) │  │Postgres│  │ (Schemas)│
   │         │  │pgvector│  │          │
   └─────────┘  └────────┘  └──────────┘
        │            │
        │      ┌─────▼─────┐
        │      │ ElastiCache│  (Redis for caching)
        │      └────────────┘
        │
   ┌────▼────┐
   │ Secrets │  (API Keys, DB Passwords)
   │ Manager │
   └─────────┘
```

**Key Components:**
- **VPC**: Private subnets for RDS, public for ALB
- **Security Groups**: Least privilege access
- **CloudWatch**: Monitoring and logging
- **Backup**: Automated RDS backups

### Azure Production Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Internet                              │
└────────────────────┬────────────────────────────────────┘
                     │
            ┌────────▼────────┐
            │ Application      │  (WAF, SSL Termination)
            │ Gateway          │
            └────────┬─────────┘
                     │
        ┌────────────▼────────────┐
        │  Container Apps         │
        │  ┌────────────────────┐ │
        │  │  RAGSQL Container  │ │  (Auto-scaling: 2-10)
        │  │  (FastAPI)         │ │
        │  └─────────┬──────────┘ │
        └────────────┼────────────┘
                     │
        ┌────────────┼─────────────┐
        │            │             │
   ┌────▼────┐  ┌───▼────┐  ┌────▼─────┐
   │ Azure   │  │ Azure  │  │   Blob   │
   │ OpenAI  │  │  DB    │  │ Storage  │
   │ Service │  │Postgres│  │(Schemas) │
   │         │  │pgvector│  │          │
   └─────────┘  └────────┘  └──────────┘
        │            │
        │      ┌─────▼─────┐
        │      │   Azure    │  (Redis Cache)
        │      │   Cache    │
        │      └────────────┘
        │
   ┌────▼────┐
   │  Key    │  (Secrets, API Keys)
   │  Vault  │
   └─────────┘
```

**Key Components:**
- **Virtual Network**: Isolated subnets
- **NSGs**: Network security rules
- **Azure Monitor**: Logging and metrics
- **Backup**: Automated database backups

## Implementation Strategy

### Phase 1: Single Cloud Deployment (Weeks 1-4)

**Week 1-2: Planning & Setup**
- Choose primary cloud (AWS or Azure)
- Set up IaC repository
- Create development environment
- Define security policies

**Week 3: Infrastructure**
- Deploy networking (VPC/VNet)
- Set up database (RDS/Azure DB)
- Configure object storage (S3/Blob)
- Deploy container registry (ECR/ACR)

**Week 4: Application**
- Containerize RAGSQL
- Deploy to ECS/AKS/Container Apps
- Configure LLM service (Bedrock/Azure OpenAI)
- Set up monitoring

### Phase 2: Optimization (Weeks 5-6)

**Performance:**
- Add caching layer
- Optimize database queries
- Implement connection pooling
- Load testing

**Security:**
- Security audit
- Penetration testing
- Compliance review
- Secrets rotation

**Cost:**
- Right-size resources
- Implement auto-scaling
- Set up cost alerts
- Reserved instances (if applicable)

### Phase 3: Multi-Cloud (Weeks 7-8)

**If Needed:**
- Deploy to second cloud
- Implement schema sync
- Set up disaster recovery
- Cross-cloud monitoring

## Next Steps

1. **Choose Primary Cloud**
   - AWS: Better for serverless, Bedrock integration
   - Azure: Better if already using Azure, Azure OpenAI

2. **Select IaC Tool**
   - Terraform: Multi-cloud, large community
   - CDK: AWS-only, developer-friendly
   - Bicep: Azure-only, modern syntax

3. **Design Network Architecture**
   - VPC/VNet design
   - Subnet strategy
   - Security group rules
   - Peering/connectivity

4. **Plan Security Model**
   - IAM/RBAC policies
   - Secrets management
   - Encryption strategy
   - Compliance requirements

5. **Estimate Costs**
   - Use cloud pricing calculators
   - Consider reserved instances
   - Plan for scaling

6. **Create Implementation Plan**
   - Phased approach
   - Timeline
   - Resource allocation
   - Risk mitigation

## Additional Resources

- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [Azure Well-Architected Framework](https://learn.microsoft.com/azure/architecture/framework/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Terraform Azure Provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [AWS CDK Documentation](https://docs.aws.amazon.com/cdk/)
- [Azure Bicep Documentation](https://learn.microsoft.com/azure/azure-resource-manager/bicep/)

## Support

For questions or issues:
- Review [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) for local development
- Check [README.md](README.md) for general documentation
- See [QUICK_START.md](QUICK_START.md) for getting started

