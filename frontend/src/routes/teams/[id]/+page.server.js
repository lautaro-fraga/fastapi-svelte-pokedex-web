import { error, fail } from "@sveltejs/kit";
import { API_BASE_URL } from "$lib/api.js";

async function getErrorMessage(response, fallback) {
    const body = await response.json().catch(() => null);
    const detail = body?.detail;

    if (Array.isArray(detail)) {
        const messages = detail
            .map((item) =>
                item?.type === "string_too_short" &&
                item?.loc?.[item.loc.length - 1] === "name"
                    ? "Team name cannot be empty"
                    : item?.msg
            )
            .filter((message) => typeof message === "string" && message.length > 0);
        return messages.join("; ") || fallback;
    }

    return typeof detail === "string" && detail.length > 0 ? detail : fallback;
}

export async function load({ params, fetch }) {
    const id = params.id;

    const response = await fetch(`${API_BASE_URL}/teams/${id}`);
    if (!response.ok) {
        error(response.status, "Team not found");
    }

    const team = await response.json();

    return { team };
}

export const actions = {
    add_move: async ({ request }) => {
        const data = await request.formData();
        const teamId = data.get("team_id");
        const memberId = data.get("member_id");
        const moveId = data.get("move_id");
        if (!moveId) {
            return fail(400, {
                moveError: "Please select a move before confirming.",
                memberId,
            });
        }
        const url = new URL(
            `${API_BASE_URL}/teams/${teamId}/members/${memberId}/moves`
        );
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                move_id: Number(moveId),
            }),
        });

        if (!response.ok) {
            return fail(response.status, {
                moveError: await getErrorMessage(response, "Could not add move"),
                memberId,
            });
        }
        return { success: true };
    },

    update: async ({ request }) => {
        const data = await request.formData();
        const teamId = data.get("team_id");
        const memberId = data.get("member_id");
        const moves = JSON.parse(data.get("moves"));
        const nickname = data.get("nickname");
        const url = new URL(`${API_BASE_URL}/teams/${teamId}/members/${memberId}/`);
        const response = await fetch(url, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                nickname,
                moves,
            }),
        });

        if (!response.ok) {
            return fail(response.status, {
                nicknameError: await getErrorMessage(response, "Could not update member"),
                memberId,
            });
        }

        return { success: true };
    },

    edit_team: async ({ request, params, fetch }) => {
        const data = await request.formData();
        const name = data.get("name");
        const generationId = data.get("generation_id");
        const id = params.id;

        const response = await fetch(`${API_BASE_URL}/teams/${id}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                name,
                generation_id: Number(generationId),
            }),
        });

        if (!response.ok) {
            return fail(response.status, {
                error: true,
                editTeamError: await getErrorMessage(response, "Could not update team"),
                status: response.status,
            });
        }
        return { success: true, editTeamSuccess: true };
    },

    add_member: async ({ request, params, fetch }) => {
        const data = await request.formData();
        const pokemonId = data.get("pokemon_id");
        const nickname = data.get("nickname");
        const id = params.id;

        const response = await fetch(`${API_BASE_URL}/teams/${id}/members/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                pokemon_id: Number(pokemonId),
                nickname,
            }),
        });

        if (!response.ok) {
            return fail(response.status, {
                error: true,
                addMemberError: await getErrorMessage(response, "Could not add member"),
                status: response.status,
            });
        }
        return { success: true, addMemberSuccess: true };
    },

    delete: async ({ request }) => {
        const data = await request.formData();
        const teamId = data.get("team_id");
        const memberId = data.get("member_id");
        const url = new URL(`${API_BASE_URL}/teams/${teamId}/members/${memberId}/`);
        const response = await fetch(url, {
            method: "DELETE",
        });
        if (!response.ok) {
            error(response.status, "Could not delete member");
        }
    },
};
