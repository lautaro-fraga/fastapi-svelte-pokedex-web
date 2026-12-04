import { error } from "@sveltejs/kit";

export async function load() {
    let url = new URL("http://localhost:8000/generaciones")
    const response = await fetch(url);
    if (!response.ok) {
        error(response.status);
    }
    let generaciones = await response.json();

    return {
        generaciones: generaciones
    }
}
