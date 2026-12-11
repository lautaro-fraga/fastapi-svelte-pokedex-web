import { error } from "@sveltejs/kit";
import { API_BASE_URL } from "$lib/api.js";

export async function load({ url }) {
    const page = parseInt(url.searchParams.get("page") || "0");
    const pageSize = 30;
    const offset = page * pageSize;

    const apiUrl = new URL(`${API_BASE_URL}/pokemon`);
    apiUrl.searchParams.set("limit", pageSize.toString());
    apiUrl.searchParams.set("offset", offset.toString());

    const partialName = url.searchParams.get("partial_name");
    const typeId = url.searchParams.get("type_id");
    if (partialName && partialName !== null) {
        apiUrl.searchParams.set("partial_name", partialName);
    }
    if (typeId) {
        apiUrl.searchParams.set("type_id", typeId);
    }
    const response = await fetch(apiUrl);

    if (!response.ok) {
        throw error(response.status);
    }

    const pokemon = await response.json();
    const hasMore = pokemon.length === pageSize;

    return {
        pokemon,
        currentPage: page,
        pageSize,
        hasMore,
    };
}
