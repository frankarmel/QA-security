'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { useAuth } from '@/lib/auth-context';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import Link from 'next/link';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

interface Project {
  id: string;
  name: string;
  description: string;
  target_url: string;
  status: string;
  created_at: string;
}

interface Credential {
  id: string;
  credential_name: string;
  credential_type: string;
  created_at: string;
}

interface Scan {
  id: string;
  scan_type: string;
  scan_name: string;
  status: string;
  scan_date: string;
  vulnerability_count?: number;
  critical_count?: number;
  high_count?: number;
}

export default function ProjectDetailPage() {
  const params = useParams();
  const { token } = useAuth();
  const projectId = params.id as string;
  const [project, setProject] = useState<Project | null>(null);
  const [credentials, setCredentials] = useState<Credential[]>([]);
  const [scans, setScans] = useState<Scan[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (token) {
      Promise.all([
        fetchProject(),
        fetchCredentials(),
        fetchScans(),
      ]).finally(() => setIsLoading(false));
    }
  }, [token]);

  const fetchProject = async () => {
    try {
      const response = await fetch(
        `/api/proxy/api/projects/${projectId}`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );
      if (response.ok) {
        setProject(await response.json());
      }
    } catch (err) {
      setError('Failed to load project');
    }
  };

  const fetchCredentials = async () => {
    try {
      const response = await fetch(
        `/api/proxy/api/credentials/${projectId}`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );
      if (response.ok) {
        setCredentials(await response.json());
      }
    } catch (err) {
      console.error('Failed to load credentials');
    }
  };

  const fetchScans = async () => {
    try {
      const response = await fetch(
        `/api/proxy/api/projects/${projectId}/scans`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );
      if (response.ok) {
        setScans(await response.json());
      }
    } catch (err) {
      console.error('Failed to load scans');
    }
  };

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-600">Loading...</p>
      </div>
    );
  }

  if (!project) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-600">Project not found</p>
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
            <h1 className="mt-2 text-3xl font-bold text-gray-900">{project.name}</h1>
            <p className="text-gray-600">{project.target_url}</p>
          </div>

          {error && (
            <div className="rounded-md bg-red-50 p-4 text-sm text-red-700">
              {error}
            </div>
          )}

          {/* Main Content Tabs */}
          <Tabs defaultValue="overview" className="space-y-4">
            <TabsList>
              <TabsTrigger value="overview">Overview</TabsTrigger>
              <TabsTrigger value="credentials">Credentials</TabsTrigger>
              <TabsTrigger value="scans">Scans</TabsTrigger>
            </TabsList>

            <TabsContent value="overview" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle>Project Information</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <label className="text-sm font-medium text-gray-700">
                      Target URL
                    </label>
                    <p className="mt-1 text-gray-900">{project.target_url}</p>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-gray-700">
                      Status
                    </label>
                    <p className="mt-1">
                      <span className="inline-flex items-center rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-800">
                        {project.status}
                      </span>
                    </p>
                  </div>
                  {project.description && (
                    <div>
                      <label className="text-sm font-medium text-gray-700">
                        Description
                      </label>
                      <p className="mt-1 text-gray-900">{project.description}</p>
                    </div>
                  )}
                  <div>
                    <label className="text-sm font-medium text-gray-700">
                      Created
                    </label>
                    <p className="mt-1 text-gray-900">
                      {new Date(project.created_at).toLocaleString()}
                    </p>
                  </div>
                </CardContent>
              </Card>

              {/* Quick Actions */}
              <Card>
                <CardHeader>
                  <CardTitle>Actions</CardTitle>
                </CardHeader>
                <CardContent className="flex gap-4">
                  <Link
                    href={`/dashboard/scans/new?project=${projectId}&type=zap`}
                  >
                    <Button>Start ZAP Scan</Button>
                  </Link>
                  <Link
                    href={`/dashboard/scans/new?project=${projectId}&type=locust`}
                  >
                    <Button variant="outline">Start Load Test</Button>
                  </Link>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="credentials" className="space-y-4">
              <Card>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle>Credentials</CardTitle>
                    <Button size="sm">Add Credential</Button>
                  </div>
                </CardHeader>
                <CardContent>
                  {credentials.length === 0 ? (
                    <p className="text-gray-600">No credentials added yet</p>
                  ) : (
                    <div className="space-y-2">
                      {credentials.map((cred) => (
                        <div
                          key={cred.id}
                          className="flex items-center justify-between rounded-lg border border-gray-200 p-3"
                        >
                          <div>
                            <p className="font-medium text-gray-900">
                              {cred.credential_name}
                            </p>
                            <p className="text-xs text-gray-500">
                              {cred.credential_type}
                            </p>
                          </div>
                          <Button size="sm" variant="outline">
                            Delete
                          </Button>
                        </div>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="scans" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle>Recent Scans</CardTitle>
                  <CardDescription>
                    All scans for this project
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {scans.length === 0 ? (
                    <p className="text-gray-600">No scans performed yet</p>
                  ) : (
                    <div className="space-y-2">
                      {scans.map((scan) => (
                        <Link
                          key={scan.id}
                          href={`/dashboard/scans/${scan.id}`}
                        >
                          <div className="rounded-lg border border-gray-200 p-3 hover:bg-gray-50">
                            <div className="flex items-center justify-between">
                              <div>
                                <p className="font-medium text-gray-900">
                                  {scan.scan_name}
                                </p>
                                <p className="text-xs text-gray-500">
                                  {scan.scan_type} • {new Date(scan.scan_date).toLocaleString()}
                                </p>
                              </div>
                              <div className="text-right">
                                <span className={`inline-flex items-center rounded-full px-3 py-1 text-xs font-medium ${
                                  scan.status === 'completed' ? 'bg-green-100 text-green-800' :
                                  scan.status === 'failed' ? 'bg-red-100 text-red-800' :
                                  'bg-yellow-100 text-yellow-800'
                                }`}>
                                  {scan.status}
                                </span>
                              </div>
                            </div>
                            {scan.vulnerability_count !== undefined && (
                              <div className="mt-2 flex gap-4 text-xs">
                                <span>Total: {scan.vulnerability_count}</span>
                                <span className="text-red-600">
                                  Critical: {scan.critical_count}
                                </span>
                                <span className="text-orange-600">
                                  High: {scan.high_count}
                                </span>
                              </div>
                            )}
                          </div>
                        </Link>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  );
}
