"""
API routes for certificate management.
Handles REST endpoints for certificate ingestion, retrieval, and alerts.
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
from models import db, Certificate

# Create API blueprint
api = Blueprint('api', __name__, url_prefix='/api')


@api.route('/internal-certificates', methods=['POST'])
def receive_certificate():
    """
    Receive certificate data from PowerShell agent.
    
    Expected JSON payload:
    {
        "server_name": "SERVER01",
        "subject": "CN=server01.example.com",
        "issuer": "CN=Internal CA",
        "thumbprint": "ABC123DEF456...",
        "expiry_date": "2025-12-31T23:59:59Z",
        "certificate_template": "WebServer"
    }
    
    Returns:
        201 Created: Certificate stored successfully
        400 Bad Request: Missing or invalid fields
        409 Conflict: Certificate thumbprint already exists
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['server_name', 'subject', 'issuer', 'thumbprint', 'expiry_date']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Parse expiry_date
        try:
            expiry_date = datetime.fromisoformat(data['expiry_date'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'Invalid expiry_date format. Use ISO 8601 format (e.g., 2025-12-31T23:59:59Z)'
            }), 400
        
        # Check if certificate already exists (by thumbprint)
        existing = Certificate.query.filter_by(thumbprint=data['thumbprint']).first()
        if existing:
            # Update existing certificate
            existing.server_name = data['server_name']
            existing.subject = data['subject']
            existing.issuer = data['issuer']
            existing.expiry_date = expiry_date
            existing.certificate_template = data.get('certificate_template')
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Certificate updated successfully',
                'certificate': existing.to_dict()
            }), 200
        
        # Create new certificate
        cert = Certificate(
            server_name=data['server_name'],
            subject=data['subject'],
            issuer=data['issuer'],
            thumbprint=data['thumbprint'],
            expiry_date=expiry_date,
            certificate_template=data.get('certificate_template')
        )
        
        db.session.add(cert)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Certificate stored successfully',
            'certificate': cert.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/certificates', methods=['GET'])
def get_certificates():
    """
    Retrieve all stored certificates.
    
    Query parameters:
        - risk_level: Filter by risk level (NORMAL, HIGH, CRITICAL, EXPIRED)
        - sort_by: Sort by field (expiry_date, server_name, risk_level)
        - order: Sort order (asc, desc) - default: asc
    
    Returns:
        200 OK: List of certificates
    """
    try:
        # Start with all certificates
        query = Certificate.query
        
        # Filter by risk level if specified
        risk_level = request.args.get('risk_level')
        if risk_level:
            # Filter in Python after fetching (since risk_level is a property)
            certs = query.all()
            certs = [c for c in certs if c.risk_level == risk_level]
        else:
            certs = query.all()
        
        # Sort certificates
        sort_by = request.args.get('sort_by', 'expiry_date')
        order = request.args.get('order', 'asc').lower()
        
        if sort_by == 'expiry_date':
            certs = sorted(certs, key=lambda c: c.expiry_date, reverse=(order == 'desc'))
        elif sort_by == 'server_name':
            certs = sorted(certs, key=lambda c: c.server_name, reverse=(order == 'desc'))
        elif sort_by == 'risk_level':
            # Sort by risk level priority: EXPIRED > CRITICAL > HIGH > NORMAL
            risk_priority = {'EXPIRED': 0, 'CRITICAL': 1, 'HIGH': 2, 'NORMAL': 3}
            certs = sorted(certs, key=lambda c: risk_priority.get(c.risk_level, 999), reverse=(order == 'desc'))
        elif sort_by == 'days_to_expiry':
            certs = sorted(certs, key=lambda c: c.days_to_expiry, reverse=(order == 'desc'))
        
        return jsonify({
            'success': True,
            'count': len(certs),
            'certificates': [c.to_dict() for c in certs]
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/alerts', methods=['GET'])
def get_alerts():
    """
    Retrieve certificates expiring within 30 days (HIGH and CRITICAL risk levels).
    
    Query parameters:
        - days: Number of days to check (default: 30)
        - sort_by: Sort by field (expiry_date, server_name) - default: expiry_date
    
    Returns:
        200 OK: List of certificates expiring soon
    """
    try:
        days_threshold = request.args.get('days', default=30, type=int)
        sort_by = request.args.get('sort_by', 'expiry_date')
        
        # Get all certificates
        certs = Certificate.query.all()
        
        # Filter to only those expiring within threshold
        alerts = [c for c in certs if 0 <= c.days_to_expiry <= days_threshold]
        
        # Also include expired certificates
        expired = [c for c in certs if c.is_expired]
        alerts.extend(expired)
        
        # Sort by expiry date (soonest first) or server name
        if sort_by == 'server_name':
            alerts = sorted(alerts, key=lambda c: c.server_name)
        else:
            alerts = sorted(alerts, key=lambda c: c.days_to_expiry)
        
        return jsonify({
            'success': True,
            'count': len(alerts),
            'threshold_days': days_threshold,
            'certificates': [c.to_dict() for c in alerts]
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/certificate/<int:cert_id>', methods=['GET'])
def get_certificate(cert_id):
    """
    Retrieve a specific certificate by ID.
    
    Returns:
        200 OK: Certificate details
        404 Not Found: Certificate not found
    """
    try:
        cert = Certificate.query.get(cert_id)
        if not cert:
            return jsonify({
                'success': False,
                'error': 'Certificate not found'
            }), 404
        
        return jsonify({
            'success': True,
            'certificate': cert.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/certificate/<int:cert_id>', methods=['DELETE'])
def delete_certificate(cert_id):
    """
    Delete a certificate by ID.
    
    Returns:
        200 OK: Certificate deleted
        404 Not Found: Certificate not found
    """
    try:
        cert = Certificate.query.get(cert_id)
        if not cert:
            return jsonify({
                'success': False,
                'error': 'Certificate not found'
            }), 404
        
        db.session.delete(cert)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Certificate deleted successfully'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for monitoring.
    
    Returns:
        200 OK: API is running
    """
    return jsonify({
        'success': True,
        'message': 'CertEye API is running',
        'timestamp': datetime.utcnow().isoformat()
    }), 200
