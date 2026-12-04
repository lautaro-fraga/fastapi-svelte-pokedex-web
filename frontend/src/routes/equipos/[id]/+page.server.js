import { error, fail } from "@sveltejs/kit";

export async function load({ params, fetch }) {
    const id = params.id;

    const response = await fetch(`http://localhost:8000/equipos/${id}`);
    if (!response.ok) {
        error(response.status, `No se encontró el equipo`);
    }

    const equipo = await response.json();

    return { equipo };
}

export const actions = {
    add_mov: async ({ request }) => {
      const data = await request.formData();
      const idEquipo = data.get('id_equipo');
      const idIntegrante = data.get('id_integrante');
      const movimiento = data.get('movimiento');
      if (!movimiento) {
        return fail(400, {
            errorMovimiento: 'Por favor, seleccioná un movimiento antes de confirmar.',
            idIntegrante
        });
      }
      const url = new URL(`http://localhost:8000/equipos/${idEquipo}/integrantes/${idIntegrante}/movimientos`);
      const response = await fetch(url, {
          method: 'POST',
          headers: {
              'Content-Type': 'application/json',
          },
          body: JSON.stringify({
              id_movimiento: movimiento,
          }), 
      });
      
      if (!response.ok) {
        const body = await response.json();
        return fail(response.status, {
            errorMovimiento: body.detail || 'No se pudo agregar el movimiento',
            idIntegrante
        });
      }
      return { success: true };
    },

    update: async ({ request }) => {
      const data = await request.formData();
      const idEquipo = data.get('id_equipo');
      const idIntegrante = data.get('id_integrante');
      const movimientos = JSON.parse(data.get('movimientos'));
      const apodo = data.get('apodo');
      console.log("nuevo", idEquipo, idIntegrante, movimientos, apodo)
      const url = new URL(`http://localhost:8000/equipos/${idEquipo}/integrantes/${idIntegrante}/`);
      const response = await fetch(url, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
              apodo: apodo,
              movimientos: movimientos
          })
      });

      if (!response.ok) {
        const body = await response.json();
        return fail(response.status, {
            errorApodo: body.detail || 'No se pudo actualizar el integrante',
            idIntegrante
        });
      }

      return { success: true };
    },
    edit_team: async ({ request, params, fetch }) => {
            const data = await request.formData();
            const nombre = data.get('nombre');
            const id_generacion = data.get('id_generacion');
            const id = params.id;

            const response = await fetch(`http://localhost:8000/equipos/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    nombre,
                    id_generacion: Number(id_generacion)
                })
            });

            if (!response.ok) {
                const body = await response.json();
                return {
                    error: true,
                    editTeamError: body.detail || 'No se pudo actualizar el equipo',
                    status: response.status
                };
            }
            return { success: true, editTeamSuccess: true };
        },

    add_member: async ({ request, params, fetch }) => {
        const data = await request.formData();
        const id_pokemon = data.get('id_pokemon');
        const apodo = data.get('apodo');
        const id = params.id;

        const response = await fetch(`http://localhost:8000/equipos/${id}/integrantes/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                id_pokemon: Number(id_pokemon),
                apodo
            })
        });

        if (!response.ok) {
            const body = await response.json();
            return {
                error: true,
                addMemberError: body.detail || 'No se pudo agregar el integrante',
                status: response.status
            };
        }
        return { success: true, addMemberSuccess: true };
    },
    delete: async ({ request }) => {
      const data = await request.formData();
      const idEquipo = data.get('id_equipo');
      const idIntegrante = data.get('id_integrante');
      let url = new URL(`http://localhost:8000/equipos/${idEquipo}/integrantes/${idIntegrante}/`);
      const response = await fetch(url, {
          method: 'DELETE'
      });
      if (!response.ok) {
          error(response.status, `No se pudo eliminar el integrante`);
      }
    },
}