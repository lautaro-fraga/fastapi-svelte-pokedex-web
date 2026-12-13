import { error } from "@sveltejs/kit";
import { API_BASE_URL } from "$lib/api.js";

export async function load({ params }) {
    const { id } = params;
    const response = await fetch(`${API_BASE_URL}/pokemon/${id}`);

    if (response.status === 404 || response.status === 422) {
        return { pokemon: null, errorType: response.status };
    }
    if (!response.ok) {
        error(response.status);
    }

    const pokemon = await response.json();
    return { pokemon, errorType: null };
}
