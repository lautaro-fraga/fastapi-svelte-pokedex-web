import { error } from "@sveltejs/kit";

export async function load() {
    let url = new URL("http://localhost:8000/tipos")
    const response = await fetch(url);
    if (!response.ok) {
        error(response.status);
    }
    let tipos = await response.json();

    return {
        tipos: tipos
    }
}
