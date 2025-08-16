#!/bin/bash

# Claude Code Ecosystem Hub - Database Backup Script
# Automated backup solution with retention and compression

set -e

# Configuration
BACKUP_DIR="/opt/claude-ecosystem/backups"
DEPLOY_DIR="/opt/claude-ecosystem"
LOG_FILE="/var/log/claude-ecosystem/backup.log"
RETENTION_DAYS=30
COMPRESS_BACKUPS=true
REMOTE_BACKUP_ENABLED=false

# Remote backup configuration (configure as needed)
REMOTE_HOST=""
REMOTE_USER=""
REMOTE_PATH=""
S3_BUCKET=""
S3_REGION=""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Function to log with timestamp
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a $LOG_FILE
}

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
    log_message "INFO: $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
    log_message "SUCCESS: $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
    log_message "WARNING: $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    log_message "ERROR: $1"
}

# Function to check prerequisites
check_prerequisites() {
    print_status "Checking backup prerequisites..."
    
    # Check if backup directory exists
    if [ ! -d "$BACKUP_DIR" ]; then
        print_status "Creating backup directory: $BACKUP_DIR"
        mkdir -p "$BACKUP_DIR"
        chmod 700 "$BACKUP_DIR"
    fi
    
    # Check if log directory exists
    mkdir -p "$(dirname $LOG_FILE)"
    
    # Check if Docker is running
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running"
        exit 1
    fi
    
    # Check if PostgreSQL container is running
    if ! docker ps | grep -q "ecosystem-postgres"; then
        print_error "PostgreSQL container is not running"
        exit 1
    fi
    
    # Check available disk space
    local available_space=$(df "$BACKUP_DIR" | awk 'NR==2 {print $4}')
    local available_gb=$((available_space / 1024 / 1024))
    
    if [ $available_gb -lt 5 ]; then
        print_warning "Low disk space: ${available_gb}GB available"
    fi
    
    print_success "Prerequisites check completed"
}

# Function to backup PostgreSQL database
backup_database() {
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local backup_name="ecosystem_db_backup_$timestamp"
    local backup_file="$BACKUP_DIR/$backup_name.sql"
    
    print_status "Starting database backup: $backup_name"
    
    # Create database dump
    if docker exec ecosystem-postgres pg_dump -U ecosystem -d ecosystem_hub --verbose > "$backup_file" 2>/dev/null; then
        print_success "Database dump created: $backup_file"
        
        # Get file size
        local file_size=$(du -h "$backup_file" | cut -f1)
        print_status "Backup size: $file_size"
        
        # Compress if enabled
        if [ "$COMPRESS_BACKUPS" = true ]; then
            print_status "Compressing backup..."
            if gzip "$backup_file"; then
                backup_file="${backup_file}.gz"
                local compressed_size=$(du -h "$backup_file" | cut -f1)
                print_success "Backup compressed: $compressed_size"
            else
                print_warning "Compression failed, keeping uncompressed backup"
            fi
        fi
        
        # Verify backup integrity
        if verify_backup "$backup_file"; then
            print_success "Backup verification passed"
        else
            print_warning "Backup verification failed"
        fi
        
        echo "$backup_file"
        return 0
    else
        print_error "Database backup failed"
        return 1
    fi
}

# Function to backup configuration files
backup_configuration() {
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local config_backup="$BACKUP_DIR/ecosystem_config_$timestamp.tar.gz"
    
    print_status "Backing up configuration files..."
    
    # Create list of files to backup
    local files_to_backup=(
        "$DEPLOY_DIR/.env"
        "$DEPLOY_DIR/docker-compose.yml"
        "$DEPLOY_DIR/docker-compose.prod.yml"
        "$DEPLOY_DIR/config"
        "$DEPLOY_DIR/deployment"
        "$DEPLOY_DIR/scripts"
    )
    
    # Create tar archive
    local tar_files=""
    for file in "${files_to_backup[@]}"; do
        if [ -e "$file" ]; then
            tar_files="$tar_files $file"
        fi
    done
    
    if [ ! -z "$tar_files" ]; then
        if tar -czf "$config_backup" $tar_files 2>/dev/null; then
            local config_size=$(du -h "$config_backup" | cut -f1)
            print_success "Configuration backup created: $config_backup ($config_size)"
            echo "$config_backup"
            return 0
        else
            print_error "Configuration backup failed"
            return 1
        fi
    else
        print_warning "No configuration files found to backup"
        return 1
    fi
}

# Function to backup persistent data volumes
backup_volumes() {
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local volumes_backup="$BACKUP_DIR/ecosystem_volumes_$timestamp.tar.gz"
    
    print_status "Backing up persistent volumes..."
    
    # Get volume mount points
    local volume_paths=(
        "$DEPLOY_DIR/data/postgres"
        "$DEPLOY_DIR/data/redis"
        "$DEPLOY_DIR/data/grafana"
        "$DEPLOY_DIR/data/prometheus"
        "$DEPLOY_DIR/logs"
    )
    
    # Create volume backup
    local existing_paths=""
    for path in "${volume_paths[@]}"; do
        if [ -d "$path" ]; then
            existing_paths="$existing_paths $path"
        fi
    done
    
    if [ ! -z "$existing_paths" ]; then
        if tar -czf "$volumes_backup" $existing_paths 2>/dev/null; then
            local volumes_size=$(du -h "$volumes_backup" | cut -f1)
            print_success "Volumes backup created: $volumes_backup ($volumes_size)"
            echo "$volumes_backup"
            return 0
        else
            print_error "Volumes backup failed"
            return 1
        fi
    else
        print_warning "No volume data found to backup"
        return 1
    fi
}

# Function to verify backup integrity
verify_backup() {
    local backup_file=$1
    
    if [[ "$backup_file" == *.gz ]]; then
        # Test gzip integrity
        if gzip -t "$backup_file" 2>/dev/null; then
            return 0
        else
            return 1
        fi
    else
        # For SQL files, check if they contain expected content
        if grep -q "PostgreSQL database dump" "$backup_file" 2>/dev/null; then
            return 0
        else
            return 1
        fi
    fi
}

# Function to clean old backups
cleanup_old_backups() {
    print_status "Cleaning up old backups (retention: $RETENTION_DAYS days)..."
    
    local deleted_count=0
    
    # Find and delete old backup files
    while IFS= read -r -d '' file; do
        rm "$file"
        deleted_count=$((deleted_count + 1))
        print_status "Deleted old backup: $(basename "$file")"
    done < <(find "$BACKUP_DIR" -name "ecosystem_*_backup_*.sql*" -mtime +$RETENTION_DAYS -print0 2>/dev/null)
    
    # Clean old config backups
    while IFS= read -r -d '' file; do
        rm "$file"
        deleted_count=$((deleted_count + 1))
        print_status "Deleted old config backup: $(basename "$file")"
    done < <(find "$BACKUP_DIR" -name "ecosystem_config_*.tar.gz" -mtime +$RETENTION_DAYS -print0 2>/dev/null)
    
    # Clean old volume backups
    while IFS= read -r -d '' file; do
        rm "$file"
        deleted_count=$((deleted_count + 1))
        print_status "Deleted old volume backup: $(basename "$file")"
    done < <(find "$BACKUP_DIR" -name "ecosystem_volumes_*.tar.gz" -mtime +$RETENTION_DAYS -print0 2>/dev/null)
    
    if [ $deleted_count -eq 0 ]; then
        print_status "No old backups to clean"
    else
        print_success "Cleaned up $deleted_count old backup files"
    fi
}

# Function to upload backup to remote location
upload_to_remote() {
    local backup_files=("$@")
    
    if [ "$REMOTE_BACKUP_ENABLED" != true ]; then
        return 0
    fi
    
    print_status "Uploading backups to remote location..."
    
    for backup_file in "${backup_files[@]}"; do
        local filename=$(basename "$backup_file")
        
        # Upload via SCP if configured
        if [ ! -z "$REMOTE_HOST" ] && [ ! -z "$REMOTE_USER" ] && [ ! -z "$REMOTE_PATH" ]; then
            if scp "$backup_file" "$REMOTE_USER@$REMOTE_HOST:$REMOTE_PATH/" 2>/dev/null; then
                print_success "Uploaded to remote server: $filename"
            else
                print_warning "Failed to upload to remote server: $filename"
            fi
        fi
        
        # Upload to S3 if configured
        if [ ! -z "$S3_BUCKET" ] && command -v aws &> /dev/null; then
            local s3_path="s3://$S3_BUCKET/ecosystem-backups/$filename"
            if aws s3 cp "$backup_file" "$s3_path" --region "$S3_REGION" 2>/dev/null; then
                print_success "Uploaded to S3: $s3_path"
            else
                print_warning "Failed to upload to S3: $filename"
            fi
        fi
    done
}

# Function to create backup summary
create_backup_summary() {
    local backup_files=("$@")
    local summary_file="$BACKUP_DIR/backup_summary_$(date +%Y%m%d_%H%M%S).txt"
    
    {
        echo "Claude Code Ecosystem Hub - Backup Summary"
        echo "=========================================="
        echo "Backup Date: $(date)"
        echo "Server: $(hostname)"
        echo ""
        echo "Backup Files Created:"
        
        local total_size=0
        for backup_file in "${backup_files[@]}"; do
            if [ -f "$backup_file" ]; then
                local size=$(du -b "$backup_file" | cut -f1)
                local size_human=$(du -h "$backup_file" | cut -f1)
                echo "• $(basename "$backup_file") - $size_human"
                total_size=$((total_size + size))
            fi
        done
        
        echo ""
        echo "Total Backup Size: $(echo $total_size | awk '{print $1/1024/1024/1024 " GB"}')"
        echo ""
        echo "Backup Location: $BACKUP_DIR"
        echo "Retention Period: $RETENTION_DAYS days"
        echo "Compression: $COMPRESS_BACKUPS"
        echo "Remote Backup: $REMOTE_BACKUP_ENABLED"
        
    } > "$summary_file"
    
    print_success "Backup summary created: $summary_file"
    
    # Display summary
    cat "$summary_file"
}

# Function to test backup restoration
test_restore() {
    local backup_file=$1
    
    if [ -z "$backup_file" ] || [ ! -f "$backup_file" ]; then
        print_warning "No backup file provided for restore test"
        return 1
    fi
    
    print_status "Testing backup restoration..."
    
    # Create temporary test database
    local test_db="ecosystem_test_$(date +%s)"
    
    if docker exec ecosystem-postgres createdb -U ecosystem "$test_db" 2>/dev/null; then
        # Restore backup to test database
        if [[ "$backup_file" == *.gz ]]; then
            if gunzip -c "$backup_file" | docker exec -i ecosystem-postgres psql -U ecosystem -d "$test_db" > /dev/null 2>&1; then
                print_success "Backup restoration test passed"
                
                # Cleanup test database
                docker exec ecosystem-postgres dropdb -U ecosystem "$test_db" 2>/dev/null || true
                return 0
            else
                print_error "Backup restoration test failed"
                docker exec ecosystem-postgres dropdb -U ecosystem "$test_db" 2>/dev/null || true
                return 1
            fi
        else
            if docker exec -i ecosystem-postgres psql -U ecosystem -d "$test_db" < "$backup_file" > /dev/null 2>&1; then
                print_success "Backup restoration test passed"
                docker exec ecosystem-postgres dropdb -U ecosystem "$test_db" 2>/dev/null || true
                return 0
            else
                print_error "Backup restoration test failed"
                docker exec ecosystem-postgres dropdb -U ecosystem "$test_db" 2>/dev/null || true
                return 1
            fi
        fi
    else
        print_error "Failed to create test database"
        return 1
    fi
}

# Main backup function
main() {
    echo "💾 Claude Code Ecosystem Hub - Database Backup"
    echo "=============================================="
    echo "Started: $(date)"
    echo ""
    
    # Check prerequisites
    check_prerequisites
    
    # Array to store created backup files
    local backup_files=()
    
    # Perform database backup
    local db_backup
    if db_backup=$(backup_database); then
        backup_files+=("$db_backup")
    fi
    
    # Perform configuration backup
    local config_backup
    if config_backup=$(backup_configuration); then
        backup_files+=("$config_backup")
    fi
    
    # Perform volumes backup (optional)
    if [ "$1" = "--full" ]; then
        print_status "Performing full backup including volumes..."
        local volumes_backup
        if volumes_backup=$(backup_volumes); then
            backup_files+=("$volumes_backup")
        fi
    fi
    
    # Test restoration of database backup
    if [ ${#backup_files[@]} -gt 0 ] && [[ "${backup_files[0]}" == *"db_backup"* ]]; then
        test_restore "${backup_files[0]}"
    fi
    
    # Upload to remote if enabled
    if [ ${#backup_files[@]} -gt 0 ]; then
        upload_to_remote "${backup_files[@]}"
    fi
    
    # Clean old backups
    cleanup_old_backups
    
    # Create backup summary
    if [ ${#backup_files[@]} -gt 0 ]; then
        create_backup_summary "${backup_files[@]}"
    fi
    
    echo ""
    echo "=============================================="
    
    if [ ${#backup_files[@]} -gt 0 ]; then
        print_success "Backup completed successfully ✓"
    else
        print_error "Backup failed - no files created ✗"
        exit 1
    fi
    
    echo "Completed: $(date)"
}

# Script options
case "$1" in
    --full)
        main --full
        ;;
    --test-restore)
        if [ -z "$2" ]; then
            echo "Usage: $0 --test-restore <backup_file>"
            exit 1
        fi
        test_restore "$2"
        ;;
    --cleanup)
        check_prerequisites
        cleanup_old_backups
        ;;
    --help)
        echo "Usage: $0 [OPTIONS]"
        echo ""
        echo "Options:"
        echo "  --full          Perform full backup including volumes"
        echo "  --test-restore  Test restoration of specific backup file"
        echo "  --cleanup       Clean old backups only"
        echo "  --help          Show this help message"
        echo ""
        echo "Configuration:"
        echo "  BACKUP_DIR: $BACKUP_DIR"
        echo "  RETENTION_DAYS: $RETENTION_DAYS"
        echo "  COMPRESS_BACKUPS: $COMPRESS_BACKUPS"
        ;;
    *)
        main
        ;;
esac