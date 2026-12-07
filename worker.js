
const UPSTREAM = 'https://rbond.co.za';

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const origin = request.headers.get('Origin') || '*';

    const headers = {
      'Access-Control-Allow-Origin': origin,
      'Access-Control-Allow-Methods': 'GET, OPTIONS',
      'Access-Control-Allow-Headers': 'Accept, Content-Type',
      'Vary': 'Origin'
    };

    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers });
    }

    if (request.method !== 'GET') {
      return new Response('Method not allowed', {
        status: 405, headers
      });
    }

    if (!url.pathname.startsWith('/api/v1/')) {
      return new Response('Not found', { status: 404, headers });
    }

    try {
      const upstream = await fetch(
        UPSTREAM + url.pathname + url.search,
        { headers: { Accept: 'application/json' } }
      );

      const resultHeaders = new Headers(headers);
      resultHeaders.set('Content-Type', 'application/json');
      resultHeaders.set('Cache-Control', 'no-store');

      return new Response(await upstream.text(), {
        status: upstream.status,
        headers: resultHeaders
      });
    } catch (error) {
      return new Response(JSON.stringify({
        error: String(error)
      }), {
        status: 502,
        headers: resultHeadersForError(headers)
      });
    }
  }
};

function resultHeadersForError(headers) {
  return {
    ...headers,
    'Content-Type': 'application/json'
  };
}
