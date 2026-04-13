"""
Service pour l'intégration OWASP ZAP (Security Scanner)
Gère la communication avec ZAP daemon et le parsing des résultats
"""

import json
import asyncio
from typing import Optional, List, Dict, Any
from urllib.parse import urljoin

import requests
from app.core.config import get_settings

settings = get_settings()


class ZAPService:
    """Classe pour intégrer OWASP ZAP"""
    
    def __init__(self):
        self.base_url = settings.zap_url
        self.api_key = settings.zap_api_key
        self.timeout = 300  # 5 minutes
    
    def _make_request(
        self,
        endpoint: str,
        method: str = "GET",
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        json: Optional[Dict] = None
    ) -> requests.Response:
        """Helper pour faire des requêtes à ZAP"""
        url = urljoin(self.base_url, endpoint)
        
        # Ajouter la clé API si nécessaire
        if params is None:
            params = {}
        if self.api_key:
            params['apikey'] = self.api_key
        
        try:
            response = requests.request(
                method=method,
                url=url,
                params=params,
                data=data,
                json=json,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            raise Exception(f"ZAP API Error: {str(e)}")
    
    async def is_healthy(self) -> bool:
        """Vérifie que ZAP est accessible"""
        try:
            response = self._make_request("/JSON/core/view/version/")
            return response.status_code == 200
        except Exception:
            return False
    
    async def start_scan(
        self,
        target_url: str,
        credential: Optional[str] = None
    ) -> str:
        """
        Démarre un scan ZAP sur la cible
        """
        try:
            # Étape 1 : Spider la cible d'abord
            spider_params = {'url': target_url, 'recurse': 'true'}
            spider_response = self._make_request(
                "/JSON/spider/action/scan",
                params=spider_params
            )
            spider_id = spider_response.json().get('scan', '0')
            
            # Attendre que le spider finisse (max 60s)
            for _ in range(12):
                await asyncio.sleep(5)
                status_resp = self._make_request(
                    "/JSON/spider/view/status",
                    params={'scanId': spider_id}
                )
                if int(status_resp.json().get('status', 0)) >= 100:
                    break

            # Étape 2 : Lancer le scan actif
            params = {'url': target_url, 'recurse': 'true'}
            response = self._make_request(
                "/JSON/ascan/action/scan",
                params=params
            )
            data = response.json()
            if 'scan' in data:
                return str(data['scan'])
            else:
                raise Exception(f"Unexpected ZAP response: {data}")
        except Exception as e:
            raise Exception(f"Failed to start ZAP scan: {str(e)}")
    
    async def get_scan_status(self, scan_id: str) -> int:
        """
        Récupère le pourcentage d'avancement du scan
        
        Args:
            scan_id: ID du scan
        
        Returns:
            progress: Pourcentage d'avancement (0-100)
        """
        try:
            params = {'scanId': scan_id}
            response = self._make_request(
                "/JSON/ascan/view/status",
                params=params
            )
            
            data = response.json()
            return int(data.get('status', 0))
        except Exception as e:
            print(f"Error getting scan status: {str(e)}")
            return 0
    
    async def get_scan_results(self, scan_id: str) -> Dict[str, Any]:
        """
        Récupère les résultats complets du scan
        
        Args:
            scan_id: ID du scan
        
        Returns:
            results: Dictionnaire avec vulnerabilités et statistiques
        """
        try:
            # Obtenir les alertes (vulnérabilités)
            params = {'scanId': scan_id}
            response = self._make_request(
                "/JSON/core/view/alerts",
                params=params
            )
            
            data = response.json()
            alerts = data.get('alerts', [])
            
            # Parser et classifier les vulnérabilités
            vulnerabilities = []
            severity_counts = {
                'CRITICAL': 0,
                'HIGH': 0,
                'MEDIUM': 0,
                'LOW': 0
            }
            
            for alert in alerts:
                vuln = self._parse_alert(alert)
                vulnerabilities.append(vuln)
                
                # Compter par sévérité
                severity = vuln.get('severity', 'LOW')
                if severity in severity_counts:
                    severity_counts[severity] += 1
            
            return {
                'scan_id': scan_id,
                'total_vulnerabilities': len(vulnerabilities),
                'severity_counts': severity_counts,
                'vulnerabilities': vulnerabilities
            }
        except Exception as e:
            raise Exception(f"Failed to get scan results: {str(e)}")
    
    def _parse_alert(self, alert: Dict) -> Dict[str, Any]:
        """Parse une alerte ZAP en format standardisé"""
        # Mapper les niveaux ZAP aux nôtres
        risk_map = {
            '3': 'CRITICAL',
            '2': 'HIGH',
            '1': 'MEDIUM',
            '0': 'LOW'
        }
        
        return {
            'id': alert.get('id'),
            'name': alert.get('name'),
            'description': alert.get('description'),
            'severity': risk_map.get(str(alert.get('riskcode')), 'LOW'),
            'confidence': alert.get('confidence'),
            'url': alert.get('url'),
            'evidence': alert.get('evidence'),
            'cwe': alert.get('cwe'),
            'cve': alert.get('cve'),
            'param': alert.get('param')
        }
    
    async def stop_scan(self, scan_id: str) -> bool:
        """Arrête un scan en cours"""
        try:
            params = {'scanId': scan_id}
            self._make_request(
                "/JSON/ascan/action/stop",
                params=params
            )
            return True
        except Exception:
            return False
    
    async def wait_for_scan_completion(
        self,
        scan_id: str,
        timeout_seconds: int = 3600,
        poll_interval: int = 10
    ) -> bool:
        """
        Attend que le scan se termine
        
        Args:
            scan_id: ID du scan
            timeout_seconds: Timeout maximum
            poll_interval: Intervalle de polling en secondes
        
        Returns:
            True si complété, False si timeout
        """
        elapsed = 0
        
        while elapsed < timeout_seconds:
            status = await self.get_scan_status(scan_id)
            
            if status == 100:
                return True
            
            await asyncio.sleep(poll_interval)
            elapsed += poll_interval
        
        return False


# Singleton
_zap_service = None


def get_zap_service() -> ZAPService:
    """Retourne une instance du service ZAP"""
    global _zap_service
    if _zap_service is None:
        _zap_service = ZAPService()
    return _zap_service
