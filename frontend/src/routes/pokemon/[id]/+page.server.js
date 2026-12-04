import { error } from '@sveltejs/kit';

export async function load({ params }) {
    const { id } = params;
    const response = await fetch(`http://127.0.0.1:8000/pokemon/${id}`);
    
    let errorType = null;
    const pokemon = await response.json();
    if (!response.ok) {
        errorType = response.status;
    }

    return { pokemon, errorType }; 
}