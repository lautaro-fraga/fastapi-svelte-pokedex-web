import { error } from "@sveltejs/kit";
import { API_BASE_URL } from "$lib/api.js";

export async function load() {
    const url = new URL(`${API_BASE_URL}/types/`);
    const response = await fetch(url);
    if (!response.ok) {
        error(response.status);
    }
    const types = await response.json();

    return {
        types,
    };
}
