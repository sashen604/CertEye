"""
Certificate model for storing and managing internal PKI certificate data.
Provides fields, relationships, and risk calculation logic.
"""
from datetime import datetime, timedelta
from models import db


class Certificate(db.Model):
    """
    Certificate model representing an internal PKI certificate.
    
    Attributes:
        id: Primary key
        server_name: Name of the server hosting the certificate
        subject: Certificate subject (CN name)
        issuer: Certificate issuer name
        thumbprint: Unique certificate thumbprint
        expiry_date: When the certificate expires
        certificate_template: Type/template of certificate (e.g., WebServer, DomainController)
        created_at: When this record was created in the system
        updated_at: When this record was last updated
    """
    
    __tablename__ = 'certificates'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Certificate details
    server_name = db.Column(db.String(255), nullable=False, index=True)
    subject = db.Column(db.String(255), nullable=False)
    issuer = db.Column(db.String(255), nullable=False)
    thumbprint = db.Column(db.String(40), unique=True, nullable=False, index=True)
    expiry_date = db.Column(db.DateTime, nullable=False, index=True)
    certificate_template = db.Column(db.String(100), nullable=True)
    
    # Audit fields
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        """String representation of Certificate."""
        return f"<Certificate {self.server_name}:{self.subject}>"
    
    @property
    def days_to_expiry(self):
        """
        Calculate the number of days until certificate expiration.
        Returns negative value if already expired.
        """
        today = datetime.utcnow().date()
        expiry = self.expiry_date.date()
        delta = (expiry - today).days
        return delta
    
    @property
    def risk_level(self):
        """
        Determine the risk level based on days to expiry.
        
        Risk levels:
        - CRITICAL: <= 15 days (immediate action needed)
        - HIGH: <= 30 days (plan remediation)
        - NORMAL: > 30 days (routine management)
        - EXPIRED: < 0 days (certificate has already expired)
        """
        days = self.days_to_expiry
        
        if days < 0:
            return "EXPIRED"
        elif days <= 15:
            return "CRITICAL"
        elif days <= 30:
            return "HIGH"
        else:
            return "NORMAL"
    
    @property
    def is_expired(self):
        """Check if certificate has already expired."""
        return self.days_to_expiry < 0
    
    @property
    def expiry_status(self):
        """Return human-readable expiry status."""
        days = self.days_to_expiry
        if days < 0:
            return f"Expired {abs(days)} days ago"
        elif days == 0:
            return "Expires today"
        elif days == 1:
            return "Expires tomorrow"
        else:
            return f"Expires in {days} days"
    
    def to_dict(self):
        """Convert Certificate to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'server_name': self.server_name,
            'subject': self.subject,
            'issuer': self.issuer,
            'thumbprint': self.thumbprint,
            'expiry_date': self.expiry_date.isoformat(),
            'certificate_template': self.certificate_template,
            'days_to_expiry': self.days_to_expiry,
            'risk_level': self.risk_level,
            'is_expired': self.is_expired,
            'expiry_status': self.expiry_status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
