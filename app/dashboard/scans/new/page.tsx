'use client';

import { useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import Link from 'next/link';
import { useAuth } from '@/lib/auth-context';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

export default function NewScanPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { token } = useAuth();
  
  const type = (searchParams.get('type') || 'zap') as 'zap' | 'locust';
  const projectId = searchParams.get('project');
  
  const [scanName, setScanName] = useState('');
  const [targetUrl, setTargetUrl] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  
  // Locust specific
  const [numUsers, setNumUsers] = useState('10');
  const [spawnRate, setSpawnRate] = useState('1');
  const [duration, setDuration] = useState('60');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    try {
      const endpoint = type === 'zap' 
        ? `/api/proxy/api/scans/zap/start?project_id=${projectId}` 
        : `/api/proxy/api/scans/locust/start?project_id=${projectId}`;

      const body = type === 'zap'
        ? {
            scan_name: scanName,
            target_url: targetUrl,
          }
        : {
            scan_name: scanName,
            target_url: targetUrl,
            load_test_users: parseInt(numUsers),
            load_test_spawn_rate: parseInt(spawnRate),
            load_test_duration: parseInt(duration),
          };

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(body),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Failed to start scan');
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
                {error && (
                  <div className="rounded-md bg-red-50 p-4 text-sm text-red-700">
                    {error}
                  </div>
                )}

                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">
                    Scan Name
                  </label>
                  <Input
                    type="text"
                    placeholder={type === 'zap' ? 'e.g., Authentication Bypass Test' : 'e.g., Peak Load Test'}
                    value={scanName}
                    onChange={(e) => setScanName(e.target.value)}
                    required
                    disabled={isLoading}
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">
                    Target URL
                  </label>
                  <Input
                    type="url"
                    placeholder="http://localhost:3000"
                    value={targetUrl}
                    onChange={(e) => setTargetUrl(e.target.value)}
                    required
                    disabled={isLoading}
                  />
                </div>

                {type === 'locust' && (
                  <div className="space-y-4 rounded-lg bg-gray-50 p-4">
                    <h3 className="font-medium text-gray-900">Load Test Configuration</h3>
                    
                    <div className="space-y-2">
                      <label className="text-sm font-medium text-gray-700">
                        Number of Users
                      </label>
                      <Input
                        type="number"
                        min="1"
                        max="10000"
                        value={numUsers}
                        onChange={(e) => setNumUsers(e.target.value)}
                        disabled={isLoading}
                      />
                    </div>

                    <div className="space-y-2">
                      <label className="text-sm font-medium text-gray-700">
                        Spawn Rate (users/second)
                      </label>
                      <Input
                        type="number"
                        min="1"
                        max="1000"
                        value={spawnRate}
                        onChange={(e) => setSpawnRate(e.target.value)}
                        disabled={isLoading}
                      />
                    </div>

                    <div className="space-y-2">
                      <label className="text-sm font-medium text-gray-700">
                        Duration (seconds)
                      </label>
                      <Input
                        type="number"
                        min="10"
                        max="3600"
                        value={duration}
                        onChange={(e) => setDuration(e.target.value)}
                        disabled={isLoading}
                      />
                    </div>
                  </div>
                )}

                {type === 'zap' && (
                  <div className="rounded-lg bg-blue-50 p-4 text-sm text-blue-700">
                    This scan will test for common web vulnerabilities including SQL Injection, XSS, 
                    and other OWASP Top 10 issues.
                  </div>
                )}

                <div className="flex gap-4">
                  <Button type="submit" disabled={isLoading}>
                    {isLoading ? 'Starting scan...' : 'Start Scan'}
                  </Button>
                  <Link href="/dashboard">
                    <Button type="button" variant="outline">
                      Cancel
                    </Button>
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
