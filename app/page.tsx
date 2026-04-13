import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Navigation */}
      <nav className="border-b bg-white shadow-sm">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex h-16 items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="h-8 w-8 rounded-lg bg-blue-600"></div>
              <span className="text-xl font-bold text-gray-900">QA Security</span>
            </div>
            <div className="flex gap-4">
              <Link href="/auth/login">
                <Button variant="outline">Login</Button>
              </Link>
              <Link href="/auth/register">
                <Button>Sign Up</Button>
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="space-y-12">
          {/* Header */}
          <div className="space-y-4 text-center">
            <h1 className="text-5xl font-bold text-gray-900">
              Security Testing Platform
            </h1>
            <p className="text-xl text-gray-600">
              Automated security scanning for banking applications
            </p>
          </div>

          {/* Features Grid */}
          <div className="grid gap-6 md:grid-cols-3">
            <Card>
              <CardHeader>
                <CardTitle>ZAP Scanner</CardTitle>
                <CardDescription>
                  OWASP security testing
                </CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-gray-600">
                  Detect SQL injection, XSS, and other vulnerabilities automatically
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Load Testing</CardTitle>
                <CardDescription>
                  Performance validation
                </CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-gray-600">
                  Stress test your applications with Locust load testing
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Reports</CardTitle>
                <CardDescription>
                  Detailed analysis
                </CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-gray-600">
                  Generate HTML and PDF reports for stakeholders
                </p>
              </CardContent>
            </Card>
          </div>

          {/* CTA Section */}
          <div className="flex flex-col items-center gap-4">
            <p className="text-gray-600">
              Get started with automated security testing
            </p>
            <Link href="/auth/register">
              <Button size="lg">Start Testing Now</Button>
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}
