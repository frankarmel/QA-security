/**
 * API Proxy Route
 * Proxies requests to the FastAPI backend
 */

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

export async function GET(
  request: Request,
  { params }: { params: { path: string[] } }
) {
  const pathSegments = params.path || [];
  const path = `/${pathSegments.join('/')}`;
  
  try {
    const url = new URL(request.url);
    const queryString = url.search;
    
    const response = await fetch(
      `${BACKEND_URL}${path}${queryString}`,
      {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          // Passer les cookies d'authentification
          Cookie: request.headers.get('cookie') || '',
        },
      }
    );
    
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    return Response.json(
      { error: 'Failed to proxy request', details: String(error) },
      { status: 500 }
    );
  }
}

export async function POST(
  request: Request,
  { params }: { params: { path: string[] } }
) {
  const pathSegments = params.path || [];
  const path = `/${pathSegments.join('/')}`;
  
  try {
    const body = await request.json();
    
    const response = await fetch(
      `${BACKEND_URL}${path}`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Cookie: request.headers.get('cookie') || '',
        },
        body: JSON.stringify(body),
      }
    );
    
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    return Response.json(
      { error: 'Failed to proxy request', details: String(error) },
      { status: 500 }
    );
  }
}

export async function PUT(
  request: Request,
  { params }: { params: { path: string[] } }
) {
  const pathSegments = params.path || [];
  const path = `/${pathSegments.join('/')}`;
  
  try {
    const body = await request.json();
    
    const response = await fetch(
      `${BACKEND_URL}${path}`,
      {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Cookie: request.headers.get('cookie') || '',
        },
        body: JSON.stringify(body),
      }
    );
    
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    return Response.json(
      { error: 'Failed to proxy request', details: String(error) },
      { status: 500 }
    );
  }
}

export async function DELETE(
  request: Request,
  { params }: { params: { path: string[] } }
) {
  const pathSegments = params.path || [];
  const path = `/${pathSegments.join('/')}`;
  
  try {
    const response = await fetch(
      `${BACKEND_URL}${path}`,
      {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
          Cookie: request.headers.get('cookie') || '',
        },
      }
    );
    
    if (response.status === 204) {
      return new Response(null, { status: 204 });
    }
    
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    return Response.json(
      { error: 'Failed to proxy request', details: String(error) },
      { status: 500 }
    );
  }
}
