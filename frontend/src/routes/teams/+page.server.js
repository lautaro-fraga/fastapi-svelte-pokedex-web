import { error, fail } from "@sveltejs/kit";
import { API_BASE_URL } from "$lib/api.js";

export async function load() {
    const url = new URL(`${API_BASE_URL}/teams/`);
    const response = await fetch(url);
    if (!response.ok) {
        error(response.status, `Response status: ${response.status}`);
    }

    const teams = await response.json();

    return {
        teams,
    };
}

export const actions = {
    create: async ({ request }) => {
        const data = await request.formData();

        const name = data.get("name");
        const generation_id = Number(data.get("generation_id"));
        const members = JSON.parse(data.get("members") || "[]");

        const payload = { name, generation_id };

        const url = new URL(`${API_BASE_URL}/teams/`);
        const response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        if (!response.ok) {
            const body = await response.json().catch(() => ({}));
            return fail(response.status, {
                success: false,
                error: true,
                detail: body.detail ?? "Could not create team",
            });
        }
        const responseBody = await response.json();
        const teamId = responseBody.id;

        for (const member of members) {
            const nickname = member.nickname;
            const pokemonId =
                typeof member.pokemon === "object" ? member.pokemon.id : member.pokemon;

            const memberResponse = await fetch(
                `${API_BASE_URL}/teams/${teamId}/members/`,
                {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ nickname, pokemon_id: Number(pokemonId) }),
                }
            );
            if (!memberResponse.ok) {
                const body = await memberResponse.json().catch(() => ({}));
                await fetch(`${API_BASE_URL}/teams/${teamId}`, { method: "DELETE" });
                return fail(memberResponse.status, {
                    success: false,
                    error: true,
                    detail: body.detail ?? "Could not add member",
                });
            }
        }
        return { success: true, error: false, detail: "" };
    },

    delete: async ({ request }) => {
        const data = await request.formData();
        const id = data.get("id");

        const url = new URL(`${API_BASE_URL}/teams/${id}`);
        const response = await fetch(url, {
            method: "DELETE",
        });

        if (!response.ok) {
            error(response.status, "Could not delete team");
        }
    },
};
