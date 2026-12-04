import { error } from '@sveltejs/kit';
import { fail } from '@sveltejs/kit';

export async function load() {
    let url = new URL(`http://localhost:8000/equipos/`)
    const response = await fetch(url);
    if (!response.ok) {
        error(response.status, `Response status: ${response.status}`);
    }
 
    let equipos = await response.json();
 
    return {
        equipos: equipos
    };
}

export const actions = {
    create: async ({ request }) => {
        const data = await request.formData();

        const nombre = data.get('nombre');
        const id_generacion = data.get('id_generacion');
        const integrantes = JSON.parse(data.get('integrantes') || '[]');
        
        const payload = { nombre, id_generacion };

        let url = new URL(`http://localhost:8000/equipos/`)
        const response = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (!response.ok) {
            error(response.status, `Response status: ${response.status}`);
        }
        let response_body = await response.json();
        const id_equipo = response_body.id; // <-- Get the new team ID

        // 2. Add each integrante
        for (const integrante of integrantes) {
            // Make sure you have the correct property names
            const apodo = integrante.apodo;
            // If integrante.pokemon is an object, use its id; otherwise, use the value directly
            const id_pokemon = typeof integrante.pokemon === 'object' ? integrante.pokemon.id : integrante.pokemon;

            const integranteResponse = await fetch(
                `http://localhost:8000/equipos/${id_equipo}/integrantes/`,
                {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ apodo, id_pokemon: Number(id_pokemon) })
                }
            );
            if (integranteResponse.status === 400) {
                console.log('adsada', integranteResponse)
                return { success: false, error: true, detail: 'La generación de integrantes es inválida' };                
            }
            if (!integranteResponse.ok) {
                console.log(integranteResponse)
                return { success: false, error: true, detail: 'Integrantes inválidos' };                
                // return fail(integranteResponse.status, { error: true, detail: 'No se pudo agregar el integrante' });
            }
        }   
        return { success: true, error: false, detail: '' };
    },

    delete: async ({ request }) => {
        const data = await request.formData();
        const id = data.get('id');

        let url = new URL(`http://localhost:8000/equipos/${id}`);
        const response = await fetch(url, {
            method: 'DELETE'
        });

        if (!response.ok) {
            error(response.status, `No se pudo eliminar el equipo`);
        }
    }
}
