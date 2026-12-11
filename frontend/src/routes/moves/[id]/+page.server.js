import { error } from "@sveltejs/kit";
import { API_BASE_URL } from "$lib/api.js";

export async function load({ params }) {
    if (params.id == 0) {
        return { id: 0 };
    }
    const url = new URL(`${API_BASE_URL}/moves/${params.id}`);
    const response = await fetch(url);
    if (!response.ok) {
        error(response.status, "Could not load move");
    }

    const move = await response.json();
    return move;
}
