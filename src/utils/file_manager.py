"""
File Manager
Handles file operations, uploads, and file system management
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from datetime import datetime, timedelta
from loguru import logger
import hashlib
import mimetypes


class FileManager:
    """File management utilities for BOB-Narsum"""
    
    def __init__(self, upload_folder: str = "./uploads"):
        self.upload_folder = Path(upload_folder)
        self.upload_folder.mkdir(parents=True, exist_ok=True)
        
        # File size limits (in bytes)
        self.max_file_size = 50 * 1024 * 1024  # 50MB
        
        # Allowed file extensions
        self.allowed_extensions = {'.xlsx', '.xls', '.csv', '.pdf', '.txt'}
        
        # Supported Excel extensions
        self.excel_extensions = {'.xlsx', '.xls', '.csv'}
        
        logger.info(f"FileManager initialized with upload folder: {self.upload_folder}")
    
    def save_uploaded_file(self, file_data: bytes, filename: str, 
                          contact: str = None) -> Dict[str, Any]:
        """
        Save uploaded file with validation and organization
        
        Args:
            file_data: File content as bytes
            filename: Original filename
            contact: Contact who uploaded the file
            
        Returns:
            Dict containing file info and save result
        """
        try:
            # Validate file
            validation_result = self.validate_file_data(file_data, filename)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': validation_result['error'],
                    'file_info': None
                }
            
            # Generate safe filename
            safe_filename = self._generate_safe_filename(filename, contact)
            
            # Create contact directory if specified
            if contact:
                contact_dir = self.upload_folder / self._sanitize_contact_name(contact)
                contact_dir.mkdir(parents=True, exist_ok=True)
                file_path = contact_dir / safe_filename
            else:
                file_path = self.upload_folder / safe_filename
            
            # Save file
            with open(file_path, 'wb') as f:
                f.write(file_data)
            
            # Generate file info
            file_info = self._generate_file_info(file_path, filename, contact)
            
            logger.info(f"File saved successfully: {file_path}")
            
            return {
                'success': True,
                'file_info': file_info,
                'file_path': str(file_path)
            }
            
        except Exception as e:
            logger.error(f"Error saving uploaded file: {e}")
            return {
                'success': False,
                'error': str(e),
                'file_info': None
            }
    
    def validate_file_data(self, file_data: bytes, filename: str) -> Dict[str, Any]:
        """Validate file data and filename"""
        try:
            # Check file size
            if len(file_data) > self.max_file_size:
                return {
                    'valid': False,
                    'error': f'File size ({len(file_data)} bytes) exceeds maximum allowed size ({self.max_file_size} bytes)'
                }
            
            # Check file extension
            file_ext = Path(filename).suffix.lower()
            if file_ext not in self.allowed_extensions:
                return {
                    'valid': False,
                    'error': f'File extension {file_ext} not allowed. Allowed: {", ".join(self.allowed_extensions)}'
                }
            
            # Check if file is empty
            if len(file_data) == 0:
                return {
                    'valid': False,
                    'error': 'File is empty'
                }
            
            # Basic file content validation for Excel files
            if file_ext in self.excel_extensions:
                content_validation = self._validate_excel_content(file_data, file_ext)
                if not content_validation['valid']:
                    return content_validation
            
            return {'valid': True, 'error': None}
            
        except Exception as e:
            return {
                'valid': False,
                'error': f'File validation error: {str(e)}'
            }
    
    def _validate_excel_content(self, file_data: bytes, file_ext: str) -> Dict[str, Any]:
        """Validate Excel file content"""
        try:
            # Basic magic number check
            if file_ext == '.xlsx':
                # XLSX files start with PK (ZIP format)
                if not file_data.startswith(b'PK'):
                    return {
                        'valid': False,
                        'error': 'Invalid XLSX file format'
                    }
            elif file_ext == '.xls':
                # XLS files have specific signature
                if not (file_data.startswith(b'\xd0\xcf\x11\xe0') or  # OLE2 signature
                       file_data.startswith(b'\x09\x08') or           # BIFF signature
                       file_data.startswith(b'\x50\x4b')):          # ZIP signature (sometimes)
                    return {
                        'valid': False,
                        'error': 'Invalid XLS file format'
                    }
            
            return {'valid': True, 'error': None}
            
        except Exception as e:
            return {
                'valid': False,
                'error': f'Excel content validation error: {str(e)}'
            }
    
    def _generate_safe_filename(self, original_filename: str, contact: str = None) -> str:
        """Generate safe filename with timestamp and hash"""
        # Get file extension
        file_path = Path(original_filename)
        name_part = file_path.stem
        extension = file_path.suffix
        
        # Sanitize filename
        safe_name = "".join(c for c in name_part if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_name = safe_name.replace(' ', '_')
        
        # Add timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Add contact prefix if provided
        if contact:
            contact_prefix = self._sanitize_contact_name(contact)[:10]
            safe_filename = f"{contact_prefix}_{timestamp}_{safe_name}{extension}"
        else:
            safe_filename = f"{timestamp}_{safe_name}{extension}"
        
        # Ensure uniqueness
        counter = 1
        final_filename = safe_filename
        while (self.upload_folder / final_filename).exists():
            name_without_ext = safe_filename.rsplit('.', 1)[0]
            final_filename = f"{name_without_ext}_{counter}{extension}"
            counter += 1
        
        return final_filename
    
    def _sanitize_contact_name(self, contact: str) -> str:
        """Sanitize contact name for use in filenames"""
        # Remove special characters and keep only alphanumeric
        sanitized = "".join(c for c in contact if c.isalnum())
        return sanitized[:20]  # Limit length
    
    def _generate_file_info(self, file_path: Path, original_filename: str, 
                          contact: str = None) -> Dict[str, Any]:
        """Generate comprehensive file information"""
        try:
            stat = file_path.stat()
            
            # Calculate file hash
            file_hash = self._calculate_file_hash(file_path)
            
            # Detect MIME type
            mime_type, _ = mimetypes.guess_type(str(file_path))
            
            file_info = {
                'original_filename': original_filename,
                'saved_filename': file_path.name,
                'saved_path': str(file_path),
                'file_size': stat.st_size,
                'file_size_human': self._format_file_size(stat.st_size),
                'file_extension': file_path.suffix.lower(),
                'mime_type': mime_type,
                'upload_timestamp': datetime.now().isoformat(),
                'file_hash': file_hash,
                'uploaded_by': contact,
                'is_excel_file': file_path.suffix.lower() in self.excel_extensions
            }
            
            return file_info
            
        except Exception as e:
            logger.error(f"Error generating file info: {e}")
            return {}
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of file"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            logger.error(f"Error calculating file hash: {e}")
            return ""
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB"]
        import math
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        return f"{s} {size_names[i]}"
    
    def list_files(self, contact: str = None, extension: str = None, 
                  days_back: int = None) -> List[Dict[str, Any]]:
        """List files with optional filtering"""
        try:
            files_info = []
            
            # Determine search path
            if contact:
                search_path = self.upload_folder / self._sanitize_contact_name(contact)
                if not search_path.exists():
                    return []
            else:
                search_path = self.upload_folder
            
            # Get cutoff date if specified
            cutoff_date = None
            if days_back:
                cutoff_date = datetime.now() - timedelta(days=days_back)
            
            # Scan files
            for file_path in search_path.rglob('*'):
                if file_path.is_file():
                    # Filter by extension
                    if extension and not file_path.suffix.lower().endswith(extension.lower()):
                        continue
                    
                    # Filter by date
                    if cutoff_date:
                        file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if file_mtime < cutoff_date:
                            continue
                    
                    # Generate file info
                    file_info = {
                        'filename': file_path.name,
                        'path': str(file_path),
                        'size': file_path.stat().st_size,
                        'size_human': self._format_file_size(file_path.stat().st_size),
                        'modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
                        'extension': file_path.suffix.lower(),
                        'is_excel': file_path.suffix.lower() in self.excel_extensions
                    }
                    
                    files_info.append(file_info)
            
            # Sort by modification time (newest first)
            files_info.sort(key=lambda x: x['modified'], reverse=True)
            
            return files_info
            
        except Exception as e:
            logger.error(f"Error listing files: {e}")
            return []
    
    def delete_file(self, file_path: Union[str, Path]) -> bool:
        """Delete a file"""
        try:
            path = Path(file_path)
            if path.exists() and path.is_file():
                path.unlink()
                logger.info(f"File deleted: {path}")
                return True
            else:
                logger.warning(f"File not found for deletion: {path}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            return False
    
    def cleanup_old_files(self, days_old: int = 30) -> Dict[str, Any]:
        """Clean up files older than specified days"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days_old)
            deleted_count = 0
            deleted_size = 0
            errors = []
            
            for file_path in self.upload_folder.rglob('*'):
                if file_path.is_file():
                    file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    
                    if file_mtime < cutoff_date:
                        try:
                            file_size = file_path.stat().st_size
                            file_path.unlink()
                            deleted_count += 1
                            deleted_size += file_size
                            logger.info(f"Cleaned up old file: {file_path}")
                        except Exception as e:
                            errors.append(f"Error deleting {file_path}: {e}")
            
            return {
                'deleted_count': deleted_count,
                'deleted_size': deleted_size,
                'deleted_size_human': self._format_file_size(deleted_size),
                'errors': errors
            }
            
        except Exception as e:
            logger.error(f"Error in cleanup: {e}")
            return {
                'deleted_count': 0,
                'deleted_size': 0,
                'deleted_size_human': '0 B',
                'errors': [str(e)]
            }
    
    def get_storage_info(self) -> Dict[str, Any]:
        """Get storage information"""
        try:
            total_size = 0
            file_count = 0
            file_types = {}
            
            for file_path in self.upload_folder.rglob('*'):
                if file_path.is_file():
                    file_size = file_path.stat().st_size
                    total_size += file_size
                    file_count += 1
                    
                    # Count by extension
                    ext = file_path.suffix.lower()
                    if ext in file_types:
                        file_types[ext]['count'] += 1
                        file_types[ext]['size'] += file_size
                    else:
                        file_types[ext] = {'count': 1, 'size': file_size}
            
            # Format file types info
            for ext, info in file_types.items():
                info['size_human'] = self._format_file_size(info['size'])
            
            return {
                'total_files': file_count,
                'total_size': total_size,
                'total_size_human': self._format_file_size(total_size),
                'file_types': file_types,
                'upload_folder': str(self.upload_folder)
            }
            
        except Exception as e:
            logger.error(f"Error getting storage info: {e}")
            return {
                'total_files': 0,
                'total_size': 0,
                'total_size_human': '0 B',
                'file_types': {},
                'upload_folder': str(self.upload_folder)
            }


# Test function
def test_file_manager():
    """Test file manager functionality"""
    fm = FileManager("./test_uploads")
    
    print("=== File Manager Test ===")
    
    # Test file validation
    test_data = b"Test file content for validation"
    validation = fm.validate_file_data(test_data, "test.xlsx")
    print(f"Validation result: {validation}")
    
    # Test storage info
    storage_info = fm.get_storage_info()
    print(f"Storage info: {storage_info}")
    
    # Test file listing
    files = fm.list_files()
    print(f"Found {len(files)} files")
    
    # Clean up test directory
    import shutil
    if Path("./test_uploads").exists():
        shutil.rmtree("./test_uploads")
        print("Test directory cleaned up")


if __name__ == "__main__":
    test_file_manager()
