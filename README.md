# Cloud-Native Human Genetics Platform API

A comprehensive, cloud-native platform for human genetics research that provides scalable pipelines for GWAS, fine-mapping, colocalization, and polygenic risk score (PRS) analysis, along with a modern web interface and REST API.

## 🧬 Overview

This platform combines robust bioinformatics pipelines with cloud-native infrastructure to enable reproducible, scalable genetic research. It's designed to handle large-scale genomic datasets while providing an intuitive interface for researchers to run analyses, monitor progress, and explore results.

## 🏗️ Architecture

### Core Components

1. **Genomic Pipelines**
   - **Data Ingestion & QC**: Sample/variant quality control, imputation, harmonization
   - **GWAS Analysis**: Mixed models (REGENIE, SAIGE), linear/logistic regression
   - **Fine-mapping**: SuSIE, FINEMAP for causal variant identification
   - **Colocalization**: Integration with GTEx/eQTL data
   - **PRS Calculation**: Multiple methods (LDpred2, PRS-CS, clumping+thresholding)

2. **Web Application**
   - **React Frontend**: Modern UI for job management and results exploration
   - **Dash Components**: Interactive visualizations and QC monitoring
   - **Locus Explorer**: Interactive exploration of genetic loci

3. **REST API**
   - **FastAPI Backend**: High-performance API with automatic documentation
   - **Job Management**: Run submission, status monitoring, result retrieval
   - **Data Access**: Standardized endpoints for genomic data and reports

4. **Cloud Infrastructure**
   - **AWS Batch/EKS**: Scalable compute execution
   - **S3**: Data storage and versioning
   - **Step Functions**: Workflow orchestration
   - **Secrets Manager**: Secure credential management

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- Docker
- AWS CLI configured
- Node.js 18+ (for frontend)

### Quick Start

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd Cloud-Native-Human_Genetics_Platform_API
   ```

2. **Install dependencies**:
   ```bash
   # Backend
   pip install -r requirements.txt
   
   # Frontend
   cd frontend
   npm install
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your AWS credentials and configuration
   ```

4. **Run locally**:
   ```bash
   # Backend
   uvicorn app.main:app --reload
   
   # Frontend
   cd frontend
   npm run dev
   ```

## 📁 Project Structure

```
├── app/                    # FastAPI backend
│   ├── api/               # API endpoints
│   ├── core/              # Core configuration
│   ├── models/            # Data models
│   ├── services/          # Business logic
│   └── utils/             # Utility functions
├── pipelines/             # Genomic analysis pipelines
│   ├── wdl/               # WDL workflow definitions
│   ├── nextflow/          # Nextflow pipeline definitions
│   └── docker/            # Docker images
├── frontend/              # React frontend application
├── infrastructure/        # Infrastructure as code
│   ├── terraform/         # Terraform configurations
│   └── docker-compose/    # Local development setup
├── tests/                 # Test suite
└── docs/                  # Documentation
```

## 🔧 Configuration

### Environment Variables

- `AWS_ACCESS_KEY_ID`: AWS access key
- `AWS_SECRET_ACCESS_KEY`: AWS secret key
- `AWS_REGION`: AWS region
- `DATABASE_URL`: Database connection string
- `SECRET_KEY`: Application secret key

### Pipeline Configuration

Each pipeline can be configured through YAML files in the `pipelines/config/` directory, allowing customization of:
- Quality control thresholds
- Analysis parameters
- Resource requirements
- Output formats

## 📊 API Endpoints

- `POST /runs` - Submit new analysis job
- `GET /runs/{run_id}` - Get job details
- `GET /runs/{run_id}/status` - Get job status
- `GET /runs/{run_id}/qc` - Get quality control results
- `GET /locus/{locus_id}` - Get locus information
- `GET /coloc/{run_id}` - Get colocalization results
- `GET /report/{run_id}` - Get analysis report (presigned URL)

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/unit/
pytest tests/integration/
pytest tests/e2e/

# Run with coverage
pytest --cov=app --cov-report=html
```

## 🚀 Deployment

### AWS Deployment

1. **Infrastructure Setup**:
   ```bash
   cd infrastructure/terraform
   terraform init
   terraform plan
   terraform apply
   ```

2. **Application Deployment**:
   ```bash
   # Deploy backend
   aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <ecr-repo>
   docker build -t <ecr-repo>:latest .
   docker push <ecr-repo>:latest
   
   # Deploy frontend
   aws s3 sync frontend/build/ s3://<frontend-bucket>/
   ```

## 📈 Monitoring & Observability

- **Metrics**: CloudWatch metrics for pipeline performance
- **Logging**: Structured logging with CloudWatch Logs
- **Alerts**: SNS notifications for pipeline failures
- **Dashboards**: Grafana dashboards for operational insights

## 💰 Cost Optimization

- **Spot Instances**: Use spot fleets for cost-effective compute
- **Auto-scaling**: Scale resources based on demand
- **Data Formats**: Optimize for Parquet outputs
- **Caching**: Implement call-caching and checkpoints

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the [documentation](docs/)
- Review the [FAQ](docs/FAQ.md)

## 🔬 Research Applications

This platform is designed for:
- **Population Genetics**: Large-scale GWAS studies
- **Precision Medicine**: PRS development and validation
- **Drug Discovery**: Target identification through fine-mapping
- **Functional Genomics**: Integration with expression and regulatory data
