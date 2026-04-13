#!/usr/bin/env python3
"""
Health check script for QA Security Platform
Verifies all services are running and responsive
"""

import subprocess
import requests
import time
import sys
from urllib.parse import urljoin


class HealthChecker:
    """Checks the health of all services"""
    
    def __init__(self):
        self.services = {
            'PostgreSQL': {
                'command': 'docker exec qa_security_db pg_isready -U postgres',
                'timeout': 5
            },
            'ZAP': {
                'url': 'http://localhost:8080/json/core/action/version',
                'timeout': 5
            },
            'Backend API': {
                'url': 'http://localhost:8000/health',
                'timeout': 5
            },
            'Frontend': {
                'url': 'http://localhost:3000',
                'timeout': 5
            }
        }
        self.results = {}
    
    def check_command(self, name, command, timeout):
        """Check service using command"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                timeout=timeout,
                capture_output=True
            )
            if result.returncode == 0:
                self.results[name] = ('✓', 'Healthy')
                return True
            else:
                self.results[name] = ('✗', 'Failed')
                return False
        except subprocess.TimeoutExpired:
            self.results[name] = ('✗', 'Timeout')
            return False
        except Exception as e:
            self.results[name] = ('✗', str(e))
            return False
    
    def check_url(self, name, url, timeout):
        """Check service using HTTP URL"""
        try:
            response = requests.get(url, timeout=timeout)
            if response.status_code == 200:
                self.results[name] = ('✓', 'Healthy')
                return True
            else:
                self.results[name] = ('✗', f'Status {response.status_code}')
                return False
        except requests.ConnectionError:
            self.results[name] = ('✗', 'Connection refused')
            return False
        except requests.Timeout:
            self.results[name] = ('✗', 'Timeout')
            return False
        except Exception as e:
            self.results[name] = ('✗', str(e))
            return False
    
    def run(self):
        """Run all health checks"""
        print("=" * 60)
        print("QA Security Platform - Health Check")
        print("=" * 60)
        print()
        
        healthy_count = 0
        total_count = len(self.services)
        
        for service_name, config in self.services.items():
            print(f"Checking {service_name}...", end=' ', flush=True)
            
            if 'command' in config:
                is_healthy = self.check_command(
                    service_name,
                    config['command'],
                    config['timeout']
                )
            elif 'url' in config:
                is_healthy = self.check_url(
                    service_name,
                    config['url'],
                    config['timeout']
                )
            
            status, message = self.results[service_name]
            print(f"{status} {message}")
            
            if is_healthy:
                healthy_count += 1
        
        print()
        print("=" * 60)
        print(f"Results: {healthy_count}/{total_count} services healthy")
        print("=" * 60)
        print()
        
        # Print access information
        if healthy_count == total_count:
            print("All services are running! Access at:")
            print("  • Frontend: http://localhost:3000")
            print("  • Backend API: http://localhost:8000")
            print("  • API Docs: http://localhost:8000/docs")
            print("  • ZAP: http://localhost:8080")
            print()
            return 0
        else:
            print("Some services are not healthy. Run 'docker-compose logs' for details.")
            return 1


if __name__ == '__main__':
    checker = HealthChecker()
    sys.exit(checker.run())
