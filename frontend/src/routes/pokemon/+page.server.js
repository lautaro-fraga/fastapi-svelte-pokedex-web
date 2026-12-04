import { error } from '@sveltejs/kit';

export async function load({ url }) {
    const page = parseInt(url.searchParams.get('page') || '0');
    const pageSize = 30;
    const offset = page * pageSize;

    let apiUrl = new URL("http://127.0.0.1:8000/pokemon");
    apiUrl.searchParams.set('limit', pageSize.toString());
    apiUrl.searchParams.set('offset', offset.toString());
    
    const partial_name = url.searchParams.get('nombre_parcial');
    const type = url.searchParams.get('tipo');
    if (partial_name && partial_name != null) {
        apiUrl.searchParams.set('nombre_parcial', partial_name);
    }
    if (type) {
        apiUrl.searchParams.set('tipo', type);
    }   
    const response = await fetch(apiUrl);

    if (!response.ok) {
        throw error(response.status);
    }
 
    const pokemons = await response.json();
    
    const hasMore = pokemons.length === pageSize;
 
    return {
        pokemons: pokemons,
        currentPage: page,
        pageSize: pageSize,
        hasMore: hasMore,
    };
}