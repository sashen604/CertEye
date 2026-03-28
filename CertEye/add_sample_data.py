"""
Sample data initialization script for CertEye.
Populates the database with test certificates for demonstration.
"""
from datetime import datetime, timedelta
from app import create_app
from models import db, Certificate


def add_sample_data():
    """Add sample certificates to the database."""
    
    app = create_app()
    
    with app.app_context():
        # Clear existing data
        Certificate.query.delete()
        db.session.commit()
        
        print("Creating sample certificates...")
        
        # Sample certificates with various expiry dates
        sample_certs = [
            {
                'server_name': 'SERVER01',
                'subject': 'CN=server01.corp.local',
                'issuer': 'CN=Corp Issuing CA',
                'thumbprint': 'ABC123DEF456789012345678901234567890ABCD',
                'expiry_date': datetime.utcnow() + timedelta(days=10),  # CRITICAL
                'certificate_template': 'WebServer'
            },
            {
                'server_name': 'SERVER02',
                'subject': 'CN=server02.corp.local',
                'issuer': 'CN=Corp Issuing CA',
                'thumbprint': 'BCDEF1234567890123456789012345678901234E',
                'expiry_date': datetime.utcnow() + timedelta(days=25),  # HIGH
                'certificate_template': 'WebServer'
            },
            {
                'server_name': 'DC01',
                'subject': 'CN=DC01.corp.local',
                'issuer': 'CN=Corp Root CA',
                'thumbprint': 'CDEF12345678901234567890123456789012345F',
                'expiry_date': datetime.utcnow() + timedelta(days=150),  # NORMAL
                'certificate_template': 'DomainController'
            },
            {
                'server_name': 'EXCHANGE01',
                'subject': 'CN=mail.corp.local',
                'issuer': 'CN=Corp Issuing CA',
                'thumbprint': 'DEF123456789012345678901234567890123450',
                'expiry_date': datetime.utcnow() + timedelta(days=45),  # NORMAL
                'certificate_template': 'WebServer'
            },
            {
                'server_name': 'SERVER03',
                'subject': 'CN=server03.corp.local',
                'issuer': 'CN=Corp Issuing CA',
                'thumbprint': 'EF1234567890123456789012345678901234501',
                'expiry_date': datetime.utcnow() + timedelta(days=5),  # CRITICAL
                'certificate_template': 'WebServer'
            },
            {
                'server_name': 'SERVER04',
                'subject': 'CN=server04.corp.local',
                'issuer': 'CN=Corp Issuing CA',
                'thumbprint': 'F12345678901234567890123456789012345012',
                'expiry_date': datetime.utcnow() - timedelta(days=2),  # EXPIRED
                'certificate_template': 'WebServer'
            },
            {
                'server_name': 'FILESERVER01',
                'subject': 'CN=files.corp.local',
                'issuer': 'CN=Corp Issuing CA',
                'thumbprint': '123456789012345678901234567890123456013',
                'expiry_date': datetime.utcnow() + timedelta(days=365),  # NORMAL
                'certificate_template': 'WebServer'
            },
            {
                'server_name': 'RDS01',
                'subject': 'CN=rds.corp.local',
                'issuer': 'CN=Corp Issuing CA',
                'thumbprint': '234567890123456789012345678901234567024',
                'expiry_date': datetime.utcnow() + timedelta(days=20),  # HIGH
                'certificate_template': 'WebServer'
            },
        ]
        
        for cert_data in sample_certs:
            cert = Certificate(**cert_data)
            db.session.add(cert)
            print(f"  ✓ {cert.server_name}: {cert.subject} (Expires in {cert.days_to_expiry} days - {cert.risk_level})")
        
        db.session.commit()
        print(f"\nSuccessfully added {len(sample_certs)} sample certificates!")
        
        # Print summary
        all_certs = Certificate.query.all()
        critical = len([c for c in all_certs if c.risk_level == 'CRITICAL'])
        high = len([c for c in all_certs if c.risk_level == 'HIGH'])
        normal = len([c for c in all_certs if c.risk_level == 'NORMAL'])
        expired = len([c for c in all_certs if c.is_expired])
        
        print(f"\nSummary:")
        print(f"  Total: {len(all_certs)}")
        print(f"  Critical: {critical}")
        print(f"  High: {high}")
        print(f"  Normal: {normal}")
        print(f"  Expired: {expired}")


if __name__ == '__main__':
    add_sample_data()
