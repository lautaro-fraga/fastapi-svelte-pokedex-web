import { error } from "@sveltejs/kit";
import { API_BASE_URL } from "$lib/api.js";

export async function load({ url }) {
    const page = parseInt(url.searchParams.get("page") || "0");
    const pageSize = 20;
    const offset = page * pageSize;

    const apiUrl = new URL(`${API_BASE_URL}/moves`);
    apiUrl.searchParams.set("limit", pageSize.toString());
    apiUrl.searchParams.set("offset", offset.toString());
    const response = await fetch(apiUrl);
    if (!response.ok) {
        error(response.status);
    }

    const moves = await response.json();
    const hasMore = moves.length === pageSize;

    return {
        moves,
        currentPage: page,
        pageSize,
        hasMore,
    };
}
