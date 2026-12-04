import { error } from '@sveltejs/kit';

export async function load({ url }) {
    const page = parseInt(url.searchParams.get('page') || '0');
    const pageSize = 20;
    const offset = page * pageSize;

    let apiUrl = new URL("http://localhost:8000/movimientos/")
    apiUrl.searchParams.set('limit', pageSize.toString());
    apiUrl.searchParams.set('offset', offset.toString());
    const response = await fetch(apiUrl);
    if (!response.ok) {
        error(response.status);
    }
 
    const movimientos = await response.json();
    
    const hasMore = movimientos.length === pageSize;
 
    return {
        movimientos: movimientos,
        currentPage: page,
        pageSize: pageSize,
        hasMore: hasMore
    };
}
