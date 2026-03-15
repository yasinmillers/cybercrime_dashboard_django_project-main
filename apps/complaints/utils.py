import uuid
import hashlib
import mimetypes
import os
from django.core.exceptions import ValidationError

def generate_case_id():
    return "CCC-"+str(uuid.uuid4())[:8].upper()

def calculate_hash(file):
    """Calculate MD5 and SHA256 hashes for a file"""
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    for chunk in file.chunks():
        md5.update(chunk)
        sha256.update(chunk)
    return md5.hexdigest(), sha256.hexdigest()

def get_file_info(file):
    """Get file information including size and MIME type"""
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)

    # Get MIME type
    mime_type, _ = mimetypes.guess_type(file.name)
    if mime_type is None:
        mime_type = 'application/octet-stream'

    return size, mime_type

def validate_evidence_file(file):
    """Validate evidence file for security and type"""
    # Maximum file size (100MB)
    max_size = 100 * 1024 * 1024  # 100MB in bytes

    if file.size > max_size:
        raise ValidationError(f"File size ({file.size} bytes) exceeds maximum allowed size ({max_size} bytes)")

    # Get file extension
    filename = file.name.lower()
    allowed_extensions = [
        # Images
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp',
        # Videos
        '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv',
        # Logs and text
        '.txt', '.log', '.csv', '.json', '.xml',
        # Archives (for disk images)
        '.zip', '.rar', '.7z', '.tar', '.gz',
        # Network captures
        '.pcap', '.pcapng', '.cap',
        # Documents
        '.pdf', '.doc', '.docx', '.xls', '.xlsx',
        # Other forensic files
        '.dd', '.img', '.iso', '.bin'
    ]

    if not any(filename.endswith(ext) for ext in allowed_extensions):
        raise ValidationError("File type not allowed. Supported types: images, videos, logs, archives, network captures, documents.")

    return True

def verify_file_integrity(file_path, expected_md5=None, expected_sha256=None):
    """Verify file integrity using stored hash values"""
    if not os.path.exists(file_path):
        return False, "File not found"

    with open(file_path, 'rb') as f:
        actual_md5, actual_sha256 = calculate_hash(type('MockFile', (), {
            'chunks': lambda self: [f.read()],
            'read': f.read
        })())

    verification_results = []

    if expected_md5:
        if actual_md5 == expected_md5:
            verification_results.append(("MD5", True, "Hash matches"))
        else:
            verification_results.append(("MD5", False, f"Hash mismatch: expected {expected_md5}, got {actual_md5}"))

    if expected_sha256:
        if actual_sha256 == expected_sha256:
            verification_results.append(("SHA256", True, "Hash matches"))
        else:
            verification_results.append(("SHA256", False, f"Hash mismatch: expected {expected_sha256}, got {actual_sha256}"))

    all_verified = all(result[1] for result in verification_results)
    return all_verified, verification_results

def get_evidence_type_from_mime(mime_type):
    """Map MIME type to evidence type"""
    mime_mapping = {
        'image/': 'image',
        'video/': 'video',
        'text/': 'log',
        'application/pdf': 'document',
        'application/zip': 'disk_image',
        'application/x-7z-compressed': 'disk_image',
        'application/x-tar': 'disk_image',
        'application/gzip': 'disk_image',
    }

    for prefix, evidence_type in mime_mapping.items():
        if mime_type.startswith(prefix):
            return evidence_type

    return 'other'