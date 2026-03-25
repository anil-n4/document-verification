"""
Audit Logging Module
Maintains logs for verification results and audit purposes
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import csv
import logging

logger = logging.getLogger(__name__)

class AuditLogger:
    """Handles logging and audit trail for document verification"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        self.ensure_log_directory()
        
        # Log file paths
        self.verification_log = os.path.join(log_dir, "verification_log.json")
        self.error_log = os.path.join(log_dir, "error_log.json")
        self.audit_csv = os.path.join(log_dir, "audit_trail.csv")
        
        # Initialize CSV headers if file doesn't exist
        self.initialize_csv_log()

    def ensure_log_directory(self):
        """Create log directory if it doesn't exist"""
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
            logger.info(f"Created log directory: {self.log_dir}")

    def initialize_csv_log(self):
        """Initialize CSV audit trail with headers"""
        if not os.path.exists(self.audit_csv):
            headers = [
                'timestamp', 'session_id', 'status', 'confidence', 'risk_percentage',
                'extracted_name', 'extracted_id', 'ocr_confidence', 'ela_confidence',
                'db_confidence', 'processing_time_ms', 'requires_review', 'explanations'
            ]
            
            with open(self.audit_csv, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)

    def log_verification_result(self, result: Dict, session_id: str, 
                              extracted_data: Dict, processing_time: float):
        """
        Log verification result to multiple formats
        """
        try:
            # Prepare log entry
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'session_id': session_id,
                'result': result,
                'extracted_data': extracted_data,
                'processing_time_ms': processing_time * 1000,
                'log_type': 'verification'
            }
            
            # Write to JSON log
            self.write_json_log(self.verification_log, log_entry)
            
            # Write to CSV audit trail
            self.write_csv_log(log_entry, result, extracted_data, processing_time)
            
            logger.info(f"Verification result logged for session {session_id}")
            
        except Exception as e:
            logger.error(f"Failed to log verification result: {e}")

    def log_error(self, error_type: str, error_message: str, session_id: str, 
                  context: Dict = None):
        """
        Log error events
        """
        try:
            error_entry = {
                'timestamp': datetime.now().isoformat(),
                'session_id': session_id,
                'error_type': error_type,
                'error_message': error_message,
                'context': context or {},
                'log_type': 'error'
            }
            
            self.write_json_log(self.error_log, error_entry)
            logger.error(f"Error logged for session {session_id}: {error_type}")
            
        except Exception as e:
            logger.error(f"Failed to log error: {e}")

    def write_json_log(self, file_path: str, entry: Dict):
        """Write entry to JSON log file"""
        try:
            # Read existing log entries
            entries = []
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    try:
                        entries = json.load(f)
                    except json.JSONDecodeError:
                        entries = []
            
            # Append new entry
            entries.append(entry)
            
            # Write back to file
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(entries, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            logger.error(f"Failed to write JSON log to {file_path}: {e}")

    def write_csv_log(self, log_entry: Dict, result: Dict, extracted_data: Dict, processing_time: float):
        """Write entry to CSV audit trail"""
        try:
            row = [
                log_entry['timestamp'],
                log_entry['session_id'],
                result.get('status', 'Unknown'),
                result.get('confidence', 0),
                result.get('risk_percentage', 0),
                extracted_data.get('Name', 'Not found'),
                extracted_data.get('ID Number', 'Not found'),
                result.get('module_scores', {}).get('ocr', 0),
                result.get('module_scores', {}).get('ela', 0),
                result.get('module_scores', {}).get('database', 0),
                processing_time * 1000,
                result.get('requires_manual_review', False),
                '; '.join(result.get('explanations', [])[:3])  # First 3 explanations
            ]
            
            with open(self.audit_csv, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
                
        except Exception as e:
            logger.error(f"Failed to write CSV log: {e}")

    def get_verification_history(self, limit: int = 100) -> List[Dict]:
        """
        Get recent verification history
        """
        try:
            if not os.path.exists(self.verification_log):
                return []
            
            with open(self.verification_log, 'r', encoding='utf-8') as f:
                entries = json.load(f)
            
            # Sort by timestamp (most recent first) and limit
            entries.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            return entries[:limit]
            
        except Exception as e:
            logger.error(f"Failed to read verification history: {e}")
            return []

    def get_session_summary(self, session_id: str) -> Dict:
        """
        Get summary for a specific session
        """
        try:
            history = self.get_verification_history()
            session_entries = [e for e in history if e.get('session_id') == session_id]
            
            if not session_entries:
                return {'session_id': session_id, 'found': False}
            
            # Calculate statistics
            total = len(session_entries)
            genuine = len([e for e in session_entries if e.get('result', {}).get('status') == 'Genuine'])
            suspicious = len([e for e in session_entries if e.get('result', {}).get('status') == 'Suspicious'])
            forged = len([e for e in session_entries if e.get('result', {}).get('status') == 'Forged'])
            inconclusive = len([e for e in session_entries if e.get('result', {}).get('status') == 'Inconclusive'])
            
            avg_confidence = sum(e.get('result', {}).get('confidence', 0) for e in session_entries) / total
            
            return {
                'session_id': session_id,
                'found': True,
                'total_verifications': total,
                'genuine_count': genuine,
                'suspicious_count': suspicious,
                'forged_count': forged,
                'inconclusive_count': inconclusive,
                'average_confidence': avg_confidence,
                'success_rate': (genuine / total) * 100 if total > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get session summary: {e}")
            return {'session_id': session_id, 'found': False, 'error': str(e)}

    def get_error_statistics(self, days: int = 7) -> Dict:
        """
        Get error statistics for recent days
        """
        try:
            if not os.path.exists(self.error_log):
                return {}
            
            with open(self.error_log, 'r', encoding='utf-8') as f:
                entries = json.load(f)
            
            # Filter by date range
            cutoff_date = datetime.now().timestamp() - (days * 24 * 3600)
            recent_entries = []
            
            for entry in entries:
                try:
                    entry_time = datetime.fromisoformat(entry.get('timestamp', '')).timestamp()
                    if entry_time >= cutoff_date:
                        recent_entries.append(entry)
                except:
                    continue
            
            # Count error types
            error_counts = {}
            for entry in recent_entries:
                error_type = entry.get('error_type', 'Unknown')
                error_counts[error_type] = error_counts.get(error_type, 0) + 1
            
            return {
                'period_days': days,
                'total_errors': len(recent_entries),
                'error_types': error_counts,
                'most_common': max(error_counts.items(), key=lambda x: x[1])[0] if error_counts else None
            }
            
        except Exception as e:
            logger.error(f"Failed to get error statistics: {e}")
            return {}

    def cleanup_old_logs(self, days_to_keep: int = 30):
        """
        Clean up old log entries to manage disk space
        """
        try:
            cutoff_time = datetime.now().timestamp() - (days_to_keep * 24 * 3600)
            
            for log_file in [self.verification_log, self.error_log]:
                if not os.path.exists(log_file):
                    continue
                
                with open(log_file, 'r', encoding='utf-8') as f:
                    entries = json.load(f)
                
                # Filter old entries
                filtered_entries = []
                for entry in entries:
                    try:
                        entry_time = datetime.fromisoformat(entry.get('timestamp', '')).timestamp()
                        if entry_time >= cutoff_time:
                            filtered_entries.append(entry)
                    except:
                        continue
                
                # Write back filtered entries
                with open(log_file, 'w', encoding='utf-8') as f:
                    json.dump(filtered_entries, f, indent=2, ensure_ascii=False)
                
                logger.info(f"Cleaned up {len(entries) - len(filtered_entries)} old entries from {log_file}")
            
        except Exception as e:
            logger.error(f"Failed to cleanup old logs: {e}")

    def export_audit_report(self, output_path: str, format: str = 'csv'):
        """
        Export audit trail for external review
        """
        try:
            if format.lower() == 'csv':
                # Simply copy the CSV audit trail
                import shutil
                shutil.copy2(self.audit_csv, output_path)
            elif format.lower() == 'json':
                # Export verification log as JSON
                import shutil
                shutil.copy2(self.verification_log, output_path)
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            logger.info(f"Audit report exported to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export audit report: {e}")
            return False
