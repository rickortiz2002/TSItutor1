#!/bin/bash

# FERPA Practice Exam Platform Deployment Script
# This script handles deployment of the application in various environments

set -e  # Exit on any error

# Configuration
APP_NAME="ferpa-exam-platform"
DOCKER_COMPOSE_FILE="docker-compose.yml"
ENV_FILE=".env"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_dependencies() {
    log_info "Checking dependencies..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed"
        exit 1
    fi
    
    log_success "Dependencies check passed"
}

check_environment() {
    log_info "Checking environment configuration..."
    
    if [ ! -f "$ENV_FILE" ]; then
        log_warning ".env file not found, creating from .env.example"
        if [ -f ".env.example" ]; then
            cp .env.example .env
            log_warning "Please edit .env file with your configuration before continuing"
            exit 1
        else
            log_error ".env.example file not found"
            exit 1
        fi
    fi
    
    # Check required environment variables
    required_vars=("SECRET_KEY" "JWT_SECRET_KEY" "MASTER_KEY" "POSTGRES_PASSWORD" "REDIS_PASSWORD")
    
    source .env
    
    for var in "${required_vars[@]}"; do
        if [ -z "${!var}" ]; then
            log_error "Required environment variable $var is not set in .env"
            exit 1
        fi
    done
    
    log_success "Environment configuration check passed"
}

generate_ssl_certificates() {
    log_info "Checking SSL certificates..."
    
    if [ ! -d "nginx/ssl" ]; then
        mkdir -p nginx/ssl
    fi
    
    if [ ! -f "nginx/ssl/cert.pem" ] || [ ! -f "nginx/ssl/key.pem" ]; then
        log_warning "SSL certificates not found, generating self-signed certificates"
        
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout nginx/ssl/key.pem \
            -out nginx/ssl/cert.pem \
            -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
        
        log_warning "Self-signed certificates generated. Replace with proper certificates in production."
    fi
    
    log_success "SSL certificates are available"
}

build_application() {
    log_info "Building application..."
    
    docker-compose -f $DOCKER_COMPOSE_FILE build --no-cache
    
    log_success "Application built successfully"
}

deploy_development() {
    log_info "Deploying in development mode..."
    
    docker-compose -f $DOCKER_COMPOSE_FILE up -d
    
    log_info "Waiting for services to be ready..."
    sleep 30
    
    # Run database migrations
    docker-compose -f $DOCKER_COMPOSE_FILE exec web flask db upgrade
    
    log_success "Development deployment completed"
    log_info "Application available at: https://localhost"
    log_info "Grafana dashboard: http://localhost:3000 (admin/admin)"
    log_info "Prometheus: http://localhost:9090"
}

deploy_production() {
    log_info "Deploying in production mode..."
    
    if [ ! -f "docker-compose.prod.yml" ]; then
        log_error "Production compose file not found"
        exit 1
    fi
    
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
    
    log_info "Waiting for services to be ready..."
    sleep 60
    
    # Run database migrations
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec web flask db upgrade
    
    # Create initial admin user if needed
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec web python -c "
from app import create_app, db
from app.models import User, Tenant
import os

app = create_app()
with app.app_context():
    # Check if admin exists
    admin = User.query.filter_by(role='admin').first()
    if not admin:
        print('Creating initial admin user...')
        # This would be implemented in the actual application
    else:
        print('Admin user already exists')
"
    
    log_success "Production deployment completed"
}

stop_application() {
    log_info "Stopping application..."
    
    docker-compose -f $DOCKER_COMPOSE_FILE down
    
    log_success "Application stopped"
}

cleanup() {
    log_info "Cleaning up..."
    
    docker-compose -f $DOCKER_COMPOSE_FILE down -v --remove-orphans
    docker system prune -f
    
    log_success "Cleanup completed"
}

backup_database() {
    log_info "Creating database backup..."
    
    if [ ! -d "backups" ]; then
        mkdir -p backups
    fi
    
    BACKUP_FILE="backups/backup_$(date +%Y%m%d_%H%M%S).sql"
    
    docker-compose -f $DOCKER_COMPOSE_FILE exec postgres pg_dump -U examuser exam_platform > $BACKUP_FILE
    
    log_success "Database backup created: $BACKUP_FILE"
}

show_logs() {
    local service=${1:-""}
    
    if [ -n "$service" ]; then
        docker-compose -f $DOCKER_COMPOSE_FILE logs -f $service
    else
        docker-compose -f $DOCKER_COMPOSE_FILE logs -f
    fi
}

show_status() {
    log_info "Application status:"
    docker-compose -f $DOCKER_COMPOSE_FILE ps
    
    log_info "System resources:"
    docker stats --no-stream
}

run_tests() {
    log_info "Running tests..."
    
    # Build test environment
    docker-compose -f $DOCKER_COMPOSE_FILE -f docker-compose.test.yml build test
    
    # Run tests
    docker-compose -f $DOCKER_COMPOSE_FILE -f docker-compose.test.yml run --rm test
    
    log_success "Tests completed"
}

show_help() {
    echo "FERPA Practice Exam Platform Deployment Script"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  dev         Deploy in development mode"
    echo "  prod        Deploy in production mode"
    echo "  build       Build application images"
    echo "  stop        Stop all services"
    echo "  restart     Restart all services"
    echo "  cleanup     Stop and remove all containers and volumes"
    echo "  backup      Create database backup"
    echo "  logs [svc]  Show logs (optionally for specific service)"
    echo "  status      Show application status"
    echo "  test        Run tests"
    echo "  help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 dev              # Deploy in development mode"
    echo "  $0 prod             # Deploy in production mode"
    echo "  $0 logs web         # Show logs for web service"
    echo "  $0 backup           # Create database backup"
}

# Main script logic
case "${1:-help}" in
    "dev"|"development")
        check_dependencies
        check_environment
        generate_ssl_certificates
        build_application
        deploy_development
        ;;
    "prod"|"production")
        check_dependencies
        check_environment
        generate_ssl_certificates
        build_application
        deploy_production
        ;;
    "build")
        check_dependencies
        build_application
        ;;
    "stop")
        stop_application
        ;;
    "restart")
        stop_application
        sleep 5
        deploy_development
        ;;
    "cleanup")
        cleanup
        ;;
    "backup")
        backup_database
        ;;
    "logs")
        show_logs $2
        ;;
    "status")
        show_status
        ;;
    "test")
        run_tests
        ;;
    "help"|*)
        show_help
        ;;
esac