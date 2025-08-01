"""
Enhanced security and FERPA compliance module
Implements encryption, data protection, and compliance monitoring
"""

from flask import current_app, request
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from datetime import datetime, timedelta
import hashlib
import secrets
import base64
import json
import os
from typing import Optional, Dict, Any, List
from app import db, redis_client
from app.models import AuditLog, ConsentRecord, DataRetention, User, Tenant

class FERPAComplianceManager:
    """Manages FERPA compliance including consent, retention, and data rights"""
    
    def __init__(self, tenant_id: int):
        self.tenant_id = tenant_id
        self.tenant = Tenant.query.get(tenant_id)
        
    def check_data_access_consent(self, user_id: int, access_type: str) -> tuple[bool, str]:
        """Check if user has given proper consent for data access"""
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        if not user.consent_given:
            return False, "User consent required for data access"
        
        # Check if consent is still valid (not expired)
        if user.consent_date:
            consent_age = datetime.utcnow() - user.consent_date
            max_consent_age = timedelta(days=365)  # Annual consent renewal
            
            if consent_age > max_consent_age:
                return False, "User consent has expired and needs renewal"
        
        # Log the consent check
        self._log_compliance_event('consent_verified', user_id, {
            'access_type': access_type,
            'consent_age_days': consent_age.days if user.consent_date else None
        })
        
        return True, "Consent verified"
    
    def record_data_access(self, user_id: int, data_type: str, purpose: str, accessed_by: int):
        """Record data access for audit purposes"""
        audit_data = {
            'data_type': data_type,
            'purpose': purpose,
            'accessed_by': accessed_by,
            'ip_address': request.remote_addr if request else None,
            'user_agent': request.headers.get('User-Agent') if request else None,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        audit_log = AuditLog(
            tenant_id=self.tenant_id,
            user_id=user_id,
            action=f'ferpa_data_access_{data_type}',
            resource_type='ferpa_data',
            resource_id=user_id,
            ip_address=audit_data['ip_address'],
            user_agent=audit_data['user_agent'],
            details=audit_data
        )
        
        db.session.add(audit_log)
        db.session.commit()
    
    def check_retention_policy(self, user_id: int) -> Dict[str, Any]:
        """Check if user data is within retention policy limits"""
        user = User.query.get(user_id)
        if not user:
            return {'compliant': False, 'reason': 'User not found'}
        
        retention_days = current_app.config.get('FERPA_RETENTION_DAYS', 2555)  # ~7 years
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        if user.created_at < cutoff_date:
            return {
                'compliant': False,
                'reason': 'Data exceeds retention period',
                'created_at': user.created_at.isoformat(),
                'cutoff_date': cutoff_date.isoformat(),
                'days_over_limit': (cutoff_date - user.created_at).days,
                'action_required': 'schedule_deletion'
            }
        
        days_until_expiry = retention_days - (datetime.utcnow() - user.created_at).days
        
        return {
            'compliant': True,
            'days_until_expiry': days_until_expiry,
            'warning': days_until_expiry < 90,  # 90-day warning
            'created_at': user.created_at.isoformat()
        }
    
    def schedule_data_deletion(self, user_id: int, deletion_date: datetime, reason: str):
        """Schedule user data for deletion in compliance with retention policy"""
        data_types = ['user_profile', 'exam_results', 'item_results', 'audit_logs']
        
        for data_type in data_types:
            retention_record = DataRetention(
                tenant_id=self.tenant_id,
                user_id=user_id,
                data_type=data_type,
                retention_date=deletion_date,
                deletion_scheduled=True
            )
            db.session.add(retention_record)
        
        db.session.commit()
        
        self._log_compliance_event('data_deletion_scheduled', user_id, {
            'deletion_date': deletion_date.isoformat(),
            'reason': reason,
            'data_types': data_types
        })
    
    def get_user_data_summary(self, user_id: int) -> Dict[str, Any]:
        """Get summary of all data stored for a user"""
        user = User.query.get(user_id)
        if not user:
            return {}
        
        from app.models import ExamResult, ItemResult
        
        summary = {
            'user_profile': {
                'exists': True,
                'created_at': user.created_at.isoformat(),
                'last_updated': user.updated_at.isoformat() if user.updated_at else None,
                'encrypted_fields': ['profile_data'] if user.encrypted_profile else []
            },
            'exam_results': {
                'count': user.exam_results.count(),
                'date_range': self._get_date_range(user.exam_results.all(), 'completed_at')
            },
            'item_results': {
                'count': ItemResult.query.join(ExamResult).filter(ExamResult.user_id == user_id).count()
            },
            'audit_logs': {
                'count': AuditLog.query.filter_by(user_id=user_id).count(),
                'date_range': self._get_date_range(
                    AuditLog.query.filter_by(user_id=user_id).all(), 
                    'timestamp'
                )
            },
            'consent_records': {
                'count': ConsentRecord.query.filter_by(user_id=user_id).count(),
                'latest_consent': user.consent_date.isoformat() if user.consent_date else None
            }
        }
        
        return summary
    
    def _get_date_range(self, records: List, date_field: str) -> Optional[Dict[str, str]]:
        """Get date range for a list of records"""
        if not records:
            return None
        
        dates = [getattr(record, date_field) for record in records if hasattr(record, date_field)]
        dates = [d for d in dates if d is not None]
        
        if not dates:
            return None
        
        return {
            'earliest': min(dates).isoformat(),
            'latest': max(dates).isoformat()
        }
    
    def _log_compliance_event(self, event_type: str, user_id: int, details: Dict[str, Any]):
        """Log compliance-related events"""
        audit_log = AuditLog(
            tenant_id=self.tenant_id,
            user_id=user_id,
            action=f'ferpa_compliance_{event_type}',
            resource_type='ferpa_compliance',
            resource_id=user_id,
            ip_address=request.remote_addr if request else None,
            user_agent=request.headers.get('User-Agent') if request else None,
            details=details
        )
        
        db.session.add(audit_log)
        db.session.commit()

class DataEncryptionManager:
    """Manages encryption of sensitive data"""
    
    def __init__(self, tenant: Tenant):
        self.tenant = tenant
        self.cipher = self._get_cipher()
    
    def _get_cipher(self) -> Fernet:
        """Get encryption cipher for tenant"""
        if not self.tenant.encryption_key:
            raise ValueError("Tenant encryption key not found")
        
        return Fernet(self.tenant.encryption_key)
    
    def encrypt_pii(self, data: Dict[str, Any]) -> bytes:
        """Encrypt personally identifiable information"""
        try:
            json_data = json.dumps(data, sort_keys=True)
            return self.cipher.encrypt(json_data.encode())
        except Exception as e:
            current_app.logger.error(f"PII encryption failed: {e}")
            raise
    
    def decrypt_pii(self, encrypted_data: bytes) -> Dict[str, Any]:
        """Decrypt personally identifiable information"""
        try:
            json_data = self.cipher.decrypt(encrypted_data).decode()
            return json.loads(json_data)
        except Exception as e:
            current_app.logger.error(f"PII decryption failed: {e}")
            raise
    
    def hash_sensitive_data(self, data: str, salt: Optional[str] = None) -> str:
        """Hash sensitive data with salt"""
        if salt is None:
            salt = current_app.config.get('SALT', 'default-salt')
        
        combined = f"{data}{salt}"
        return hashlib.sha256(combined.encode()).hexdigest()
    
    def generate_secure_token(self, length: int = 32) -> str:
        """Generate cryptographically secure token"""
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def rotate_tenant_key(tenant_id: int) -> str:
        """Rotate encryption key for tenant (requires re-encryption of all data)"""
        tenant = Tenant.query.get(tenant_id)
        if not tenant:
            raise ValueError("Tenant not found")
        
        # Generate new key
        new_key = Fernet.generate_key()
        old_cipher = Fernet(tenant.encryption_key) if tenant.encryption_key else None
        new_cipher = Fernet(new_key)
        
        # Re-encrypt all user profile data
        users = User.query.filter_by(tenant_id=tenant_id).all()
        for user in users:
            if user.encrypted_profile and old_cipher:
                try:
                    # Decrypt with old key
                    decrypted_data = old_cipher.decrypt(user.encrypted_profile)
                    # Re-encrypt with new key
                    user.encrypted_profile = new_cipher.encrypt(decrypted_data)
                except Exception as e:
                    current_app.logger.error(f"Key rotation failed for user {user.id}: {e}")
                    raise
        
        # Update tenant key
        tenant.encryption_key = new_key
        db.session.commit()
        
        return base64.b64encode(new_key).decode()

class SecurityMonitor:
    """Monitors security events and potential threats"""
    
    def __init__(self, tenant_id: int):
        self.tenant_id = tenant_id
    
    def check_unusual_activity(self, user_id: int, timeframe_hours: int = 24) -> Dict[str, Any]:
        """Check for unusual user activity patterns"""
        start_time = datetime.utcnow() - timedelta(hours=timeframe_hours)
        
        # Get user's audit logs in timeframe
        logs = AuditLog.query.filter(
            AuditLog.user_id == user_id,
            AuditLog.tenant_id == self.tenant_id,
            AuditLog.timestamp >= start_time
        ).all()
        
        if not logs:
            return {'unusual_activity': False, 'reason': 'No activity in timeframe'}
        
        # Check for multiple IP addresses
        ip_addresses = set(log.ip_address for log in logs if log.ip_address)
        
        # Check for unusual access patterns
        actions = [log.action for log in logs]
        failed_logins = len([a for a in actions if 'login_failed' in a])
        data_access_events = len([a for a in actions if 'data_access' in a])
        
        # Define thresholds
        unusual_indicators = []
        
        if len(ip_addresses) > 3:
            unusual_indicators.append(f"Multiple IP addresses: {len(ip_addresses)}")
        
        if failed_logins > 5:
            unusual_indicators.append(f"Multiple failed logins: {failed_logins}")
        
        if data_access_events > 50:
            unusual_indicators.append(f"High data access volume: {data_access_events}")
        
        return {
            'unusual_activity': len(unusual_indicators) > 0,
            'indicators': unusual_indicators,
            'activity_summary': {
                'total_events': len(logs),
                'unique_ips': len(ip_addresses),
                'failed_logins': failed_logins,
                'data_access_events': data_access_events
            },
            'timeframe_hours': timeframe_hours
        }
    
    def get_security_metrics(self, days_back: int = 7) -> Dict[str, Any]:
        """Get comprehensive security metrics for tenant"""
        start_date = datetime.utcnow() - timedelta(days=days_back)
        
        # Query audit logs
        logs = AuditLog.query.filter(
            AuditLog.tenant_id == self.tenant_id,
            AuditLog.timestamp >= start_date
        ).all()
        
        # Calculate metrics
        metrics = {
            'total_events': len(logs),
            'login_events': {
                'successful': len([l for l in logs if 'login_success' in l.action]),
                'failed': len([l for l in logs if 'login_failed' in l.action]),
                'oauth': len([l for l in logs if 'oauth_login' in l.action]),
                'saml': len([l for l in logs if 'saml_login' in l.action])
            },
            'data_access_events': len([l for l in logs if 'data_access' in l.action]),
            'admin_events': len([l for l in logs if 'admin_' in l.action]),
            'ferpa_events': len([l for l in logs if 'ferpa_' in l.action]),
            'unique_users': len(set(l.user_id for l in logs if l.user_id)),
            'unique_ips': len(set(l.ip_address for l in logs if l.ip_address)),
            'timeframe_days': days_back
        }
        
        # Calculate risk indicators
        total_logins = metrics['login_events']['successful'] + metrics['login_events']['failed']
        if total_logins > 0:
            metrics['failed_login_rate'] = metrics['login_events']['failed'] / total_logins
        else:
            metrics['failed_login_rate'] = 0
        
        return metrics
    
    def detect_brute_force_attempts(self, timeframe_minutes: int = 60) -> List[Dict[str, Any]]:
        """Detect potential brute force login attempts"""
        start_time = datetime.utcnow() - timedelta(minutes=timeframe_minutes)
        
        # Get failed login attempts
        failed_logins = AuditLog.query.filter(
            AuditLog.tenant_id == self.tenant_id,
            AuditLog.action == 'login_failed',
            AuditLog.timestamp >= start_time
        ).all()
        
        # Group by IP address
        ip_attempts = {}
        for log in failed_logins:
            if log.ip_address:
                if log.ip_address not in ip_attempts:
                    ip_attempts[log.ip_address] = []
                ip_attempts[log.ip_address].append(log)
        
        # Identify potential brute force (5+ attempts from same IP)
        brute_force_attempts = []
        for ip, attempts in ip_attempts.items():
            if len(attempts) >= 5:
                brute_force_attempts.append({
                    'ip_address': ip,
                    'attempt_count': len(attempts),
                    'timeframe_minutes': timeframe_minutes,
                    'first_attempt': min(a.timestamp for a in attempts).isoformat(),
                    'last_attempt': max(a.timestamp for a in attempts).isoformat(),
                    'targeted_users': list(set(a.user_id for a in attempts if a.user_id))
                })
        
        return brute_force_attempts

def create_tenant_encryption_key() -> bytes:
    """Create new encryption key for tenant"""
    return Fernet.generate_key()

def validate_data_access_request(user_id: int, tenant_id: int, data_type: str, purpose: str) -> tuple[bool, str]:
    """Validate if a data access request is compliant with FERPA"""
    compliance_manager = FERPAComplianceManager(tenant_id)
    
    # Check consent
    consent_valid, consent_message = compliance_manager.check_data_access_consent(user_id, data_type)
    if not consent_valid:
        return False, consent_message
    
    # Check retention policy
    retention_status = compliance_manager.check_retention_policy(user_id)
    if not retention_status['compliant']:
        return False, f"Data access denied: {retention_status['reason']}"
    
    # Log the access request
    compliance_manager.record_data_access(user_id, data_type, purpose, user_id)
    
    return True, "Data access approved"

def cleanup_expired_data():
    """Cleanup expired data based on retention policies (run as scheduled task)"""
    current_app.logger.info("Starting expired data cleanup")
    
    # Find all scheduled deletions that are due
    due_deletions = DataRetention.query.filter(
        DataRetention.deletion_scheduled == True,
        DataRetention.retention_date <= datetime.utcnow()
    ).all()
    
    for deletion in due_deletions:
        try:
            if deletion.data_type == 'user_profile':
                user = User.query.get(deletion.user_id)
                if user:
                    # Anonymize instead of delete to maintain referential integrity
                    user.email_hash = f"deleted_{deletion.user_id}_{int(datetime.utcnow().timestamp())}"
                    user.encrypted_profile = None
                    user.is_active = False
            
            elif deletion.data_type == 'exam_results':
                from app.models import ExamResult
                ExamResult.query.filter_by(user_id=deletion.user_id).delete()
            
            elif deletion.data_type == 'item_results':
                from app.models import ItemResult, ExamResult
                ItemResult.query.join(ExamResult).filter(
                    ExamResult.user_id == deletion.user_id
                ).delete()
            
            elif deletion.data_type == 'audit_logs':
                # Keep audit logs but anonymize user references
                AuditLog.query.filter_by(user_id=deletion.user_id).update({
                    'user_id': None,
                    'details': {'anonymized': True, 'original_user_id': deletion.user_id}
                })
            
            # Mark deletion as completed
            deletion.deletion_scheduled = False
            
            current_app.logger.info(f"Deleted {deletion.data_type} for user {deletion.user_id}")
            
        except Exception as e:
            current_app.logger.error(f"Failed to delete {deletion.data_type} for user {deletion.user_id}: {e}")
    
    db.session.commit()
    current_app.logger.info(f"Completed cleanup of {len(due_deletions)} data retention records")