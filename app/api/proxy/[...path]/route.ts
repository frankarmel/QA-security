/**
 * API Proxy Route
 * Proxies requests to the FastAPI backend
 */

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

function getForwardHeaders(request: Request): Record<string, string> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };
  const auth = request.headers.get('authorization');
  if (auth) headers['Authorization'] = auth;
  const cookie = request.headers.get('cookie');
  if (cookie) headers['Cookie'] = cookie;
  return headers;
}

export async function GET(
  request: Request,
  { params }: { params: Promise<{ path: string[] }> }
) {
  const { path: pathSegments } = await params;
  const path = `/${(pathSegments || []).join('/')}`;
  const queryString = new URL(request.url).search;
  try {
    const response = await fetch(`${BACKEND_URL}${path}${queryString}`, {
      method: 'GET',
      headers: getForwardHeaders(request),
    });
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    return Response.json({ error: 'Failed to proxy request', details: String(error) }, { status: 500 });
  }
}

export async function POST(
  request: Request,
  { params }: { params: Promise<{ path: string[] }> }
) {
  const { path: pathSegments } = await params;
  const path = `/${(pathSegments || []).join('/')}`;
  const queryString = new URL(request.url).search;
  try {
    const body = await request.json();
    const response = await fetch(`${BACKEND_URL}${path}${queryString}`, {
      method: 'POST',
      headers: getForwardHeaders(request),
      body: JSON.stringify(body),
    });
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    return Response.json({ error: 'Failed to proxy request', details: String(error) }, { status: 500 });
  }
}

export async function PUT(
  request: Request,
  { params }: { params: Promise<{ path: string[] }> }
) {
  const { path: pathSegments } = await params;
  const path = `/${(pathSegments || []).join('/')}`;
  const queryString = new URL(request.url).search;
  try {
    const body = await request.json();
    const response = await fetch(`${BACKEND_URL}${path}${queryString}`, {
      method: 'PUT',
      headers: getForwardHeaders(request),
      body: JSON.stringify(body),
    });
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    return Response.json({ error: 'Failed to proxy request', details: String(error) }, { status: 500 });
  }
}

export async function DELETE(
  request: Request,
  { params }: { params: Promise<{ path: string[] }> }
) {
  const { path: pathSegments } = await params;
  const path = `/${(pathSegments || []).join('/')}`;
  const queryString = new URL(request.url).search;
  try {
    const response = await fetch(`${BACKEND_URL}${path}${queryString}`, {
      method: 'DELETE',
      headers: getForwardHeaders(request),
    });
    if (response.status === 204) return new Response(null, { status: 204 });
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    return Response.json({ error: 'Failed to proxy request', details: String(error) }, { status: 500 });
  }
}
