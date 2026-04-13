'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { useAuth } from '@/lib/auth-context';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import Link from 'next/link';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

interface ScanResult {
  id: string;
  scan_type: 'zap' | 'locust';
  scan_name: string;
  target_url: string;
  status: 'in_progress' | 'completed' | 'failed';
  scan_date: string;
  completed_at?: string;
  execution_time_seconds?: number;
  
  // ZAP specific
  vulnerabilities_json?: Array<{
    id: string;
    name: string;
    severity: string;
    description: string;
    url?: string;
    cwe?: string;
    cve?: string;
  }>;
  vulnerability_count?: number;
  critical_count?: number;
  high_count?: number;
  medium_count?: number;
  low_count?: number;
  
  // Locust specific
  metrics_json?: {
    total_requests: number;
    total_failures: number;
    failure_rate: number;
    // K6 specific
    requests_per_second?: number;
    avg_response_time?: number;
    p95_response_time?: number;
    max_response_time?: number;
    endpoints?: Array<{
      name: string;
      requests: number;
      failures: number;
      avg: number;
      max: number;
    }>;
  };
  load_test_users?: number;
  load_test_duration?: number;
}

export default function ScanResultPage() {
  const params = useParams();
  const { token } = useAuth();
  const scanId = params.id as string;
  const [scan, setScan] = useState<ScanResult | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (token) {
      const interval = setInterval(fetchScan, 2000);
      return () => clearInterval(interval);
    }
  }, [token]);

  const fetchScan = async () => {
    try {
      const response = await fetch(
        `/api/proxy/api/scans/${scanId}/results`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );
      if (response.ok) {
        setScan(await response.json());
        setIsLoading(false);
      }
    } catch (err) {
      setError('Failed to load scan results');
      setIsLoading(false);
    }
  };

  const fetchStatus = async () => {
    try {
      const response = await fetch(
        `/api/proxy/api/scans/${scanId}/status`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );
      if (response.ok) {
        const status = await response.json();
        console.log('[v0] Scan status:', status.status, status.progress_percent + '%');
      }
    } catch (err) {
      console.error('[v0] Error fetching status');
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
          <div className="flex items-center justify-center">
            <p className="text-gray-600">Loading scan results...</p>
          </div>
        </div>
      </div>
    );
  }

  if (!scan) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
          <div className="flex items-center justify-center">
            <p className="text-gray-600">Scan not found</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="space-y-6">
          {/* Header */}
          <div>
            <Link href="/dashboard" className="text-sm text-blue-600 hover:underline">
              &larr; Back to Dashboard
            </Link>
            <h1 className="mt-2 text-3xl font-bold text-gray-900">{scan.scan_name}</h1>
            <p className="text-gray-600">{scan.target_url}</p>
          </div>

          {error && (
            <div className="rounded-md bg-red-50 p-4 text-sm text-red-700">
              {error}
            </div>
          )}

          {scan.status === 'in_progress' && (
            <Card className="border-yellow-200 bg-yellow-50">
              <CardContent className="pt-6">
                <div className="space-y-2">
                  <p className="font-medium text-yellow-900">Scan in Progress</p>
                  <div className="h-2 w-full rounded-full bg-yellow-200">
                    <div className="h-2 rounded-full bg-yellow-600 transition-all" style={{ width: '50%' }}></div>
                  </div>
                  <p className="text-xs text-yellow-700">
                    This page will refresh automatically every 2 seconds
                  </p>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Summary Cards */}
          {scan.scan_type === 'zap' && (
            <div className="grid gap-4 md:grid-cols-5">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">
                    Total Vulnerabilities
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-gray-900">
                    {scan.vulnerability_count || 0}
                  </div>
                </CardContent>
              </Card>

              <Card className="border-red-200 bg-red-50">
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-red-600">
                    Critical
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-red-900">
                    {scan.critical_count || 0}
                  </div>
                </CardContent>
              </Card>

              <Card className="border-orange-200 bg-orange-50">
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-orange-600">
                    High
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-orange-900">
                    {scan.high_count || 0}
                  </div>
                </CardContent>
              </Card>

              <Card className="border-yellow-200 bg-yellow-50">
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-yellow-600">
                    Medium
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-yellow-900">
                    {scan.medium_count || 0}
                  </div>
                </CardContent>
              </Card>

              <Card className="border-blue-200 bg-blue-50">
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-blue-600">
                    Low
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-blue-900">
                    {scan.low_count || 0}
                  </div>
                </CardContent>
              </Card>
            </div>
          )}

          {scan.scan_type === 'locust' && scan.metrics_json && (
            <div className="grid gap-4 md:grid-cols-4">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">Total Requests</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-gray-900">{scan.metrics_json?.total_requests ?? 0}</div>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">Failures</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-gray-900">{scan.metrics_json?.total_failures ?? 0}</div>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">Failure Rate</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-gray-900">{scan.metrics_json?.failure_rate?.toFixed(2) ?? '0.00'}%</div>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">Virtual Users</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-gray-900">{scan.load_test_users}</div>
                </CardContent>
              </Card>
            </div>
          )}

          {scan.scan_type === 'k6' && (
            <div className="grid gap-4 md:grid-cols-4">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">Total Requests</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-gray-900">{scan.metrics_json?.total_requests ?? 0}</div>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">Req/s</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-gray-900">{scan.metrics_json?.requests_per_second ?? 0}</div>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">Failure Rate</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className={`text-2xl font-bold ${(scan.metrics_json?.failure_rate ?? 0) > 5 ? 'text-red-600' : 'text-green-600'}`}>
                    {scan.metrics_json?.failure_rate ?? '0.00'}%
                  </div>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-gray-600">Virtual Users</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-gray-900">{scan.load_test_users}</div>
                </CardContent>
              </Card>
            </div>
          )}

          {scan.scan_type === 'k6' && scan.metrics_json?.total_requests > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>K6 Performance Metrics</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid gap-4 md:grid-cols-3">
                  <div className="rounded-lg bg-gray-50 p-4">
                    <p className="text-sm text-gray-500">Avg Response Time</p>
                    <p className="text-2xl font-bold text-gray-900">{scan.metrics_json?.avg_response_time ?? 0} ms</p>
                  </div>
                  <div className="rounded-lg bg-gray-50 p-4">
                    <p className="text-sm text-gray-500">P95 Response Time</p>
                    <p className="text-2xl font-bold text-gray-900">{scan.metrics_json?.p95_response_time ?? 0} ms</p>
                  </div>
                  <div className="rounded-lg bg-gray-50 p-4">
                    <p className="text-sm text-gray-500">Max Response Time</p>
                    <p className="text-2xl font-bold text-gray-900">{scan.metrics_json?.max_response_time ?? 0} ms</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Details */}
          <Card>
            <CardHeader>
              <CardTitle>Scan Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="text-sm font-medium text-gray-700">Status</label>
                  <p className="mt-1">
                    <span className={`inline-flex items-center rounded-full px-3 py-1 text-xs font-medium ${
                      scan.status === 'completed' ? 'bg-green-100 text-green-800' :
                      scan.status === 'failed' ? 'bg-red-100 text-red-800' :
                      'bg-yellow-100 text-yellow-800'
                    }`}>
                      {scan.status}
                    </span>
                  </p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">Type</label>
                  <p className="mt-1 text-gray-900">{scan.scan_type.toUpperCase()}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">Started</label>
                  <p className="mt-1 text-gray-900">
                    {new Date(scan.scan_date).toLocaleString()}
                  </p>
                </div>
                {scan.execution_time_seconds && (
                  <div>
                    <label className="text-sm font-medium text-gray-700">Duration</label>
                    <p className="mt-1 text-gray-900">
                      {scan.execution_time_seconds} seconds
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Vulnerabilities (ZAP) */}
          {scan.scan_type === 'zap' && scan.vulnerabilities_json && scan.vulnerabilities_json.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Vulnerabilities Found</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {scan.vulnerabilities_json.map((vuln) => (
                    <div key={vuln.id} className="border-l-4 border-gray-200 pl-4">
                      <div className="flex items-start justify-between">
                        <div>
                          <h4 className="font-medium text-gray-900">{vuln.name}</h4>
                          <p className="mt-1 text-sm text-gray-600">{vuln.description}</p>
                          {vuln.url && (
                            <p className="mt-1 break-all text-xs text-gray-500">
                              {vuln.url}
                            </p>
                          )}
                          {(vuln.cwe || vuln.cve) && (
                            <div className="mt-2 flex gap-2">
                              {vuln.cwe && <span className="text-xs bg-gray-100 px-2 py-1 rounded">CWE: {vuln.cwe}</span>}
                              {vuln.cve && <span className="text-xs bg-gray-100 px-2 py-1 rounded">CVE: {vuln.cve}</span>}
                            </div>
                          )}
                        </div>
                        <span className={`whitespace-nowrap rounded-full px-3 py-1 text-xs font-medium ${
                          vuln.severity === 'CRITICAL' ? 'bg-red-100 text-red-800' :
                          vuln.severity === 'HIGH' ? 'bg-orange-100 text-orange-800' :
                          vuln.severity === 'MEDIUM' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-blue-100 text-blue-800'
                        }`}>
                          {vuln.severity}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Load Test Results (Locust) */}
          {scan.scan_type === 'locust' && scan.metrics_json?.endpoints && scan.metrics_json.endpoints.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Endpoint Performance</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b">
                        <th className="text-left py-2 px-4 font-medium">Endpoint</th>
                        <th className="text-right py-2 px-4 font-medium">Requests</th>
                        <th className="text-right py-2 px-4 font-medium">Failures</th>
                        <th className="text-right py-2 px-4 font-medium">Avg (ms)</th>
                        <th className="text-right py-2 px-4 font-medium">Max (ms)</th>
                      </tr>
                    </thead>
                    <tbody>
                      {scan.metrics_json.endpoints.map((ep) => (
                        <tr key={ep.name} className="border-b hover:bg-gray-50">
                          <td className="py-2 px-4 text-gray-900">{ep.name}</td>
                          <td className="py-2 px-4 text-right text-gray-900">{ep.requests}</td>
                          <td className="py-2 px-4 text-right font-medium" style={{
                            color: ep.failures > 0 ? '#dc2626' : '#059669'
                          }}>
                            {ep.failures}
                          </td>
                          <td className="py-2 px-4 text-right text-gray-900">{ep.avg.toFixed(2)}</td>
                          <td className="py-2 px-4 text-right text-gray-900">{ep.max.toFixed(2)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Actions */}
          <div className="flex gap-4">
            <Link href="/dashboard">
              <Button variant="outline">Back to Dashboard</Button>
            </Link>
            <Button onClick={() => window.print()}>Export as PDF</Button>
          </div>
        </div>
      </div>
    </div>
  );
}
