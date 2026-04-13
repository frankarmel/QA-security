"""
Service pour l'intégration Locust (Load Testing)
Génère des fichiers Locust dynamiques et exécute les tests de charge
"""

import os
import json
import subprocess
import asyncio
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any

from app.core.config import get_settings

settings = get_settings()


class LocustService:
    """Classe pour intégrer Locust Load Testing"""
    
    def __init__(self):
        self.timeout = settings.locust_timeout_seconds
        self.temp_dir = tempfile.mkdtemp(prefix="locust_")
    
    def _generate_locustfile(
        self,
        target_url: str,
        scenario_name: str = "DefaultScenario"
    ) -> str:
        """
        Génère un fichier Locust (.py) dynamique
        
        Args:
            target_url: URL de l'application à tester
            scenario_name: Nom du scénario de test
        
        Returns:
            path: Chemin du fichier Locust généré
        """
        locustfile_content = f'''
from locust import HttpUser, task, constant_throughput
import random

class ApplicationUser(HttpUser):
    """Simule un utilisateur de l'application"""
    wait_time = constant_throughput(1)  # 1 requête par seconde
    
    def on_start(self):
        """Appelé quand l'utilisateur démarre"""
        pass
    
    @task(3)
    def browse_home(self):
        """Browsing la page d'accueil"""
        self.client.get("/", timeout=10)
    
    @task(2)
    def api_check(self):
        """Appel API de base"""
        self.client.get("/api/health", timeout=10)
    
    @task(1)
    def stress_endpoint(self):
        """Appel répété pour stress test"""
        self.client.get("/api/data", timeout=10)
'''
        
        # Écrire le fichier
        locustfile_path = os.path.join(self.temp_dir, f"{scenario_name}.py")
        with open(locustfile_path, 'w') as f:
            f.write(locustfile_content)
        
        return locustfile_path
    
    async def run_load_test(
        self,
        target_url: str,
        num_users: int = 10,
        spawn_rate: int = 1,
        run_time: int = 60,
        scenario_name: str = "load_test"
    ) -> Dict[str, Any]:
        """
        Lance un test de charge Locust
        
        Args:
            target_url: URL de l'application
            num_users: Nombre d'utilisateurs virtuels
            spawn_rate: Taux de spawn (users/second)
            run_time: Durée du test en secondes
            scenario_name: Nom du scénario
        
        Returns:
            results: Dictionnaire avec les résultats du test
        """
        try:
            # Générer le fichier Locust
            locustfile_path = self._generate_locustfile(target_url, scenario_name)
            
            # Créer un fichier de config
            config_file = os.path.join(
                self.temp_dir,
                f"{scenario_name}_config.json"
            )
            
            # Lancer Locust en mode headless
            cmd = [
                "locust",
                "-f", locustfile_path,
                "-u", str(num_users),
                "-r", str(spawn_rate),
                "-t", f"{run_time}s",
                "--host", target_url,
                "--headless",
                "--csv", os.path.join(self.temp_dir, scenario_name),
                "--stop-timeout", "10"
            ]
            
            print(f"Running Locust: {' '.join(cmd)}")
            
            # Exécuter avec timeout
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout
                )
                
                if process.returncode != 0:
                    error_msg = stderr.decode() if stderr else "Unknown error"
                    raise Exception(f"Locust failed: {error_msg}")
                
                # Parser les résultats CSV
                results = self._parse_locust_results(scenario_name)
                return results
                
            except asyncio.TimeoutError:
                process.kill()
                raise Exception(f"Locust test timed out after {self.timeout}s")
        
        except Exception as e:
            raise Exception(f"Failed to run Locust test: {str(e)}")
    
    def _parse_locust_results(self, scenario_name: str) -> Dict[str, Any]:
        """
        Parse les résultats CSV générés par Locust
        
        Returns:
            results: Dictionnaire avec statistiques
        """
        results_file = os.path.join(self.temp_dir, f"{scenario_name}_stats.csv")
        
        # Lecture basique des résultats
        # Format Locust: Type,Name,# requests,# failures,Median,90%ile,95%ile,99%ile,
        #                Average,Min,Max,Average response time,Standard deviation
        
        try:
            import csv
            
            stats = {
                'total_requests': 0,
                'total_failures': 0,
                'failure_rate': 0.0,
                'median_response_time': 0,
                'average_response_time': 0,
                'min_response_time': 0,
                'max_response_time': 0,
                'endpoints': []
            }
            
            if os.path.exists(results_file):
                with open(results_file, 'r') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('Type') != 'Aggregated':
                            try:
                                requests = int(row.get('# requests', 0))
                                failures = int(row.get('# failures', 0))
                                
                                stats['total_requests'] += requests
                                stats['total_failures'] += failures
                                
                                # Ajouter l'endpoint
                                stats['endpoints'].append({
                                    'name': row.get('Name'),
                                    'method': row.get('Type'),
                                    'requests': requests,
                                    'failures': failures,
                                    'median': int(row.get('Median', 0)),
                                    'avg': int(row.get('Average', 0)),
                                    'min': int(row.get('Min', 0)),
                                    'max': int(row.get('Max', 0))
                                })
                            except (ValueError, KeyError):
                                pass
            
            # Calculer le taux d'erreur
            if stats['total_requests'] > 0:
                stats['failure_rate'] = (
                    stats['total_failures'] / stats['total_requests'] * 100
                )
            
            return stats
        
        except Exception as e:
            print(f"Error parsing Locust results: {str(e)}")
            return {
                'total_requests': 0,
                'total_failures': 0,
                'failure_rate': 0.0,
                'error': str(e)
            }
    
    def cleanup(self):
        """Nettoie les fichiers temporaires"""
        import shutil
        try:
            shutil.rmtree(self.temp_dir)
        except Exception as e:
            print(f"Error cleaning up temp dir: {str(e)}")


# Singleton
_locust_service = None


def get_locust_service() -> LocustService:
    """Retourne une instance du service Locust"""
    global _locust_service
    if _locust_service is None:
        _locust_service = LocustService()
    return _locust_service
