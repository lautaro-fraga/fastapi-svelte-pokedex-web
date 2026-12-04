import { error } from '@sveltejs/kit';

export async function load({ params }) {
    if (params.id == 0) {
        return {id:0};
    }
    let url = new URL(`http://localhost:8000/movimientos/${params.id}`)
    const response = await fetch(url);
    if (!response.ok) {
        error(response.status, "No se pudo cargar el movimiento")
    }

    let movimiento = await response.json();

    return movimiento;
}
