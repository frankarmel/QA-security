'use client';

import { useState, useEffect } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import Link from 'next/link';
import { useAuth } from '@/lib/auth-context';

interface Project {
  id: string;
  name: string;
  target_url: string;
}

export default function NewScanPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { token } = useAuth();

  const type = (searchParams.get('type') || 'zap') as 'zap' | 'locust' | 'k6';
  const projectIdFromUrl = searchParams.get('project');

  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState(projectIdFromUrl || '');
  const [scanName, setScanName] = useState('');
  const [targetUrl, setTargetUrl] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [loadTool, setLoadTool] = useState<'locust' | 'k6'>('k6');

  // Load test config
  const [numUsers, setNumUsers] = useState('10');
  const [spawnRate, setSpawnRate] = useState('1');
  const [duration, setDuration] = useState('60');
  const [loginEmail, setLoginEmail] = useState('');
  const [loginPassword, setLoginPassword] = useState('');

  const isLoadTest = type === 'locust' || type === 'k6';

  useEffect(() => {
    if (token) fetchProjects();
  }, [token]);

  useEffect(() => {
    const project = projects.find(p => p.id === selectedProjectId);
    if (project) setTargetUrl(project.target_url);
  }, [selectedProjectId, projects]);

  const fetchProjects = async () => {
    try {
      const res = await fetch('/api/proxy/api/projects', {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) setProjects(await res.json());
    } catch {}
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProjectId) { setError('Please select a project'); return; }
    setIsLoading(true);
    setError('');

    try {
      const tool = isLoadTest ? loadTool : type;
      let endpoint = '';
      if (tool === 'zap') endpoint = `/api/proxy/api/scans/zap/start?project_id=${selectedProjectId}`;
      else if (tool === 'k6') endpoint = `/api/proxy/api/scans/k6/start?project_id=${selectedProjectId}`;
      else endpoint = `/api/proxy/api/scans/locust/start?project_id=${selectedProjectId}`;

      let body: any = { scan_name: scanName, target_url: targetUrl };
      if (tool === 'zap') {
        body.scan_type = 'zap';
      } else if (tool === 'k6') {
        body = { ...body, scan_type: 'k6', load_test_users: parseInt(numUsers), load_test_duration: parseInt(duration), login_email: loginEmail || null, login_password: loginPassword || null };
      } else {
        body = { ...body, scan_type: 'locust', load_test_users: parseInt(numUsers), load_test_spawn_rate: parseInt(spawnRate), load_test_duration: parseInt(duration), login_email: loginEmail || null, login_password: loginPassword || null };
      }

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify(body),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(JSON.stringify(data.detail) || 'Failed to start scan');
      }

      const scan = await response.json();
      router.push(`/dashboard/scans/${scan.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error starting scan');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-2xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="space-y-6">
          <div>
            <Link href="/dashboard" className="text-sm text-blue-600 hover:underline">
              &larr; Back to Dashboard
            </Link>
            <h1 className="mt-2 text-3xl font-bold text-gray-900">
              {type === 'zap' ? 'New Security Scan' : 'New Load Test'}
            </h1>
          </div>

          <Card>
            <CardContent className="pt-6">
              <form onSubmit={handleSubmit} className="space-y-6">
                {error && <div className="rounded-md bg-red-50 p-4 text-sm text-red-700">{error}</div>}

                {/* Project selector */}
                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">Project</label>
                  <select
                    className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm"
                    value={selectedProjectId}
                    onChange={(e) => setSelectedProjectId(e.target.value)}
                    required
                    disabled={isLoading}
                  >
                    <option value="">Select a project...</option>
                    {projects.map((p) => (
                      <option key={p.id} value={p.id}>{p.name}</option>
                    ))}
                  </select>
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">Scan Name</label>
                  <Input
                    type="text"
                    placeholder={type === 'zap' ? 'e.g., Full Security Scan' : 'e.g., Peak Load Test'}
                    value={scanName}
                    onChange={(e) => setScanName(e.target.value)}
                    required
                    disabled={isLoading}
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">Target URL</label>
                  <Input
                    type="url"
                    placeholder="https://example.com"
                    value={targetUrl}
                    onChange={(e) => setTargetUrl(e.target.value)}
                    required
                    disabled={isLoading}
                  />
                  <p className="text-xs text-gray-500">Auto-filled from the selected project</p>
                </div>

                {/* Load test tool selector */}
                {isLoadTest && (
                  <div className="space-y-3 rounded-lg border border-gray-200 p-4">
                    <label className="text-sm font-medium text-gray-700">Load Test Tool</label>
                    <div className="flex gap-6">
                      <label className="flex items-center gap-2 cursor-pointer">
                        <input
                          type="radio"
                          value="k6"
                          checked={loadTool === 'k6'}
                          onChange={() => setLoadTool('k6')}
                        />
                        <div>
                          <span className="text-sm font-medium">K6</span>
                          <span className="ml-2 text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full">Recommandé</span>
                          <p className="text-xs text-gray-500">Rapide, précis, basé sur Docker</p>
                        </div>
                      </label>
                      <label className="flex items-center gap-2 cursor-pointer">
                        <input
                          type="radio"
                          value="locust"
                          checked={loadTool === 'locust'}
                          onChange={() => setLoadTool('locust')}
                        />
                        <div>
                          <span className="text-sm font-medium">Locust</span>
                          <p className="text-xs text-gray-500">Python, scriptable</p>
                        </div>
                      </label>
                    </div>
                  </div>
                )}

                {/* Load test config */}
                {isLoadTest && (
                  <div className="space-y-4 rounded-lg bg-gray-50 p-4">
                    <h3 className="font-medium text-gray-900">Configuration</h3>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-700">Virtual Users</label>
                        <Input type="number" min="1" max="10000" value={numUsers} onChange={(e) => setNumUsers(e.target.value)} disabled={isLoading} />
                      </div>
                      <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-700">Duration (seconds)</label>
                        <Input type="number" min="10" max="3600" value={duration} onChange={(e) => setDuration(e.target.value)} disabled={isLoading} />
                      </div>
                    </div>
                    {loadTool === 'locust' && (
                      <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-700">Spawn Rate (users/second)</label>
                        <Input type="number" min="1" max="1000" value={spawnRate} onChange={(e) => setSpawnRate(e.target.value)} disabled={isLoading} />
                      </div>
                    )}
                    <div className="border-t pt-4 space-y-4">
                      <h4 className="text-sm font-medium text-gray-700">Login Credentials <span className="text-gray-400 font-normal">(optional)</span></h4>
                      <div className="grid grid-cols-2 gap-4">
                        <div className="space-y-2">
                          <label className="text-sm font-medium text-gray-700">Email / Username</label>
                          <Input type="text" placeholder="user@example.com" value={loginEmail} onChange={(e) => setLoginEmail(e.target.value)} disabled={isLoading} />
                        </div>
                        <div className="space-y-2">
                          <label className="text-sm font-medium text-gray-700">Password</label>
                          <Input type="password" placeholder="••••••••" value={loginPassword} onChange={(e) => setLoginPassword(e.target.value)} disabled={isLoading} />
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {type === 'zap' && (
                  <div className="rounded-lg bg-blue-50 p-4 text-sm text-blue-700">
                    This scan will test for common web vulnerabilities including SQL Injection, XSS, and other OWASP Top 10 issues.
                  </div>
                )}

                <div className="flex gap-4">
                  <Button type="submit" disabled={isLoading}>
                    {isLoading ? 'Starting...' : 'Start Scan'}
                  </Button>
                  <Link href="/dashboard">
                    <Button type="button" variant="outline">Cancel</Button>
                  </Link>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
