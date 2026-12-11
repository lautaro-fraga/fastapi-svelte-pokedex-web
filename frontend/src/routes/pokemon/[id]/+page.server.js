import { API_BASE_URL } from "$lib/api.js";

export async function load({ params }) {
    const { id } = params;
    const response = await fetch(`${API_BASE_URL}/pokemon/${id}`);

    let errorType = null;
    const pokemon = await response.json();
    if (!response.ok) {
        errorType = response.status;
    }

    return { pokemon, errorType };
}
