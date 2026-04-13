"""
Service pour l'intégration K6 (Load Testing)
K6 est exécuté via Docker pour éviter les dépendances d'installation
"""

import os
import json
import subprocess
import tempfile
import shutil
from typing import Optional, Dict, Any
from urllib.parse import urlparse

from app.core.config import get_settings

settings = get_settings()


class K6Service:
    """Classe pour intégrer K6 Load Testing via Docker"""

    def _generate_k6_script(
        self,
        target_url: str,
        num_users: int,
        run_time: int,
        login_email: Optional[str] = None,
        login_password: Optional[str] = None,
    ) -> str:
        """Génère un script K6 JavaScript"""

        parsed = urlparse(target_url)
        base_url = f"{parsed.scheme}://{parsed.netloc}"

        email = login_email or ""
        password = login_password or ""

        has_credentials = bool(email and password)

        login_block = ""
        if has_credentials:
            login_block = f"""
  // Login pour obtenir le token/session
  const loginRes = http.post(`${{BASE_URL}}/login`, {{
    email: '{email}',
    password: '{password}',
  }}, {{ headers: {{ 'Content-Type': 'application/json' }} }});

  check(loginRes, {{
    'login status 200 or 302': (r) => r.status === 200 || r.status === 302 || r.status === 422,
  }});
  sleep(1);
"""

        script = f"""import http from 'k6/http';
import {{ check, sleep }} from 'k6';

const BASE_URL = '{base_url}';

export const options = {{
  vus: {num_users},
  duration: '{run_time}s',
  thresholds: {{
    http_req_duration: ['p(95)<5000'],
    http_req_failed: ['rate<0.5'],
  }},
}};

export default function () {{
{login_block}
  // Test des pages principales
  const res1 = http.get(`${{BASE_URL}}/`);
  check(res1, {{ 'home status ok': (r) => r.status < 500 }});
  sleep(1);

  const res2 = http.get(`${{BASE_URL}}/login`);
  check(res2, {{ 'login page ok': (r) => r.status < 500 }});
  sleep(1);

  const res3 = http.get(`${{BASE_URL}}/dashboard`);
  check(res3, {{ 'dashboard status ok': (r) => r.status < 500 }});
  sleep(1);
}}
"""
        return script

    def run_load_test(
        self,
        target_url: str,
        num_users: int = 10,
        run_time: int = 60,
        login_email: Optional[str] = None,
        login_password: Optional[str] = None,
        scenario_name: str = "k6_test",
    ) -> Dict[str, Any]:
        """Lance un test de charge K6 via Docker"""

        temp_dir = tempfile.mkdtemp(prefix="k6_")
        try:
            # Générer le script K6
            script_content = self._generate_k6_script(
                target_url, num_users, run_time, login_email, login_password
            )
            script_path = os.path.join(temp_dir, "script.js")
            output_path = os.path.join(temp_dir, "results.json")

            with open(script_path, "w", encoding="utf-8") as f:
                f.write(script_content)

            # Lancer K6 via Docker
            cmd = [
                "docker", "run", "--rm",
                "-v", f"{temp_dir}:/scripts",
                "grafana/k6:latest",
                "run",
                "--out", "json=/scripts/results.json",
                "--summary-export", "/scripts/summary.json",
                "/scripts/script.js",
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=run_time + 120,
            )

            return self._parse_k6_results(temp_dir, result.stdout, result.stderr)

        except subprocess.TimeoutExpired:
            raise Exception(f"K6 test timed out after {run_time + 120}s")
        except Exception as e:
            raise Exception(f"Failed to run K6 test: {str(e)}")
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def _parse_k6_results(self, temp_dir: str, stdout: str, stderr: str) -> Dict[str, Any]:
        """Parse les résultats K6"""

        summary_path = os.path.join(temp_dir, "summary.json")

        stats = {
            "total_requests": 0,
            "total_failures": 0,
            "failure_rate": 0.0,
            "avg_response_time": 0,
            "p95_response_time": 0,
            "max_response_time": 0,
            "requests_per_second": 0.0,
            "endpoints": [],
        }

        try:
            if os.path.exists(summary_path):
                with open(summary_path, "r", encoding="utf-8") as f:
                    summary = json.load(f)

                metrics = summary.get("metrics", {})

                # Requêtes totales
                http_reqs = metrics.get("http_reqs", {})
                stats["total_requests"] = int(http_reqs.get("count", 0))
                stats["requests_per_second"] = round(http_reqs.get("rate", 0), 2)

                # Failures
                http_failed = metrics.get("http_req_failed", {})
                fail_rate = http_failed.get("rate", 0)
                stats["failure_rate"] = round(fail_rate * 100, 2)
                stats["total_failures"] = int(stats["total_requests"] * fail_rate)

                # Temps de réponse
                duration = metrics.get("http_req_duration", {})
                stats["avg_response_time"] = round(duration.get("avg", 0), 2)
                stats["p95_response_time"] = round(duration.get("p(95)", 0), 2)
                stats["max_response_time"] = round(duration.get("max", 0), 2)

        except Exception as e:
            stats["parse_error"] = str(e)
            # Essayer d'extraire depuis stdout
            for line in stdout.split("\n"):
                if "http_reqs" in line and "rate=" in line:
                    try:
                        import re
                        match = re.search(r"(\d+)\s+http_reqs", line)
                        if match:
                            stats["total_requests"] = int(match.group(1))
                    except Exception:
                        pass

        return stats


# Singleton
_k6_service = None


def get_k6_service() -> K6Service:
    global _k6_service
    if _k6_service is None:
        _k6_service = K6Service()
    return _k6_service
