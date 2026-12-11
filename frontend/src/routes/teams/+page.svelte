<script>
    import Typeahead from "$lib/components/typeahead.svelte";
    import { API_BASE_URL } from "$lib/api.js";
    import "$lib/header-style.css";
    import "$lib/table-style.css";
    import { page } from "$app/stores";

    const MAX_MEMBERS = 6;
    let { data } = $props();
    const form = $derived(() => $page.form);

    /** @type {{ nickname: string; pokemon: number; validPokemon?: boolean }[]} */
    let initialMembers = [];
    let team = $state({
        name: "",
        gen: 1,
        members: initialMembers,
    });

    function addMember() {
        if (team.members.length < MAX_MEMBERS) {
            team.members.push({ nickname: "", pokemon: 0 });
            team.members = [...team.members];
        }
    }

    function removeMember(index) {
        team.members.splice(index, 1);
    }

    let showPopupError = $state(false);
    let popupMsg = $state("");
    let errorHandled = false;

    function isValidSubmit(event) {
        const allValid = team.members.every((m) => m.validPokemon);
        const teamValid =
            String(team.name).trim().length > 0 &&
            !data.teams.some((t) => t.name === team.name) &&
            team.gen >= 1 &&
            team.gen <= 8;
        if (!teamValid) {
            popupMsg = "That team name is already in use.";
            showPopupError = true;
            event.preventDefault();
            return;
        }
        if (team.members.length === 0) {
            return;
        }
        if (!allValid) {
            popupMsg = "Please select a valid Pokemon for each member.";
            showPopupError = true;
            event.preventDefault();
        }
    }

    $effect(() => {
        if (form()?.error && !errorHandled) {
            popupMsg = form()?.detail;
            showPopupError = true;
            errorHandled = true;
        }
    });
</script>

<h1 class="title">Teams</h1>

<table>
    <thead>
        <tr>
            <th>Name</th>
        </tr>
    </thead>
    <tbody>
        {#each data.teams as item}
            <tr>
                <td><a href="/teams/{item.id}">{item.name}</a></td>
                <td>
                    <form method="POST" action="?/delete">
                        <input type="hidden" name="id" value={item.id} />
                        <button class="button-submit" type="submit">Delete</button>
                    </form>
                </td>
            </tr>
        {/each}
    </tbody>
</table>

<h2>New Team</h2>
{#if showPopupError}
    <div class="popup">
        {popupMsg}
        <div style="display:flex; justify-content: center;">
            <button onclick={() => { showPopupError = false; errorHandled = false; }}>Close</button>
        </div>
    </div>
{/if}
<form
    id="team_form"
    onsubmit={isValidSubmit}
    class="team-form"
    method="POST"
    action="?/create"
>
    <label>
        Name:
        <input class="inputs" type="text" name="name" autocomplete="off" bind:value={team.name} required />
    </label>

    <label>
        Generation:
        <input
            name="generation_id"
            class="inputs"
            type="number"
            min={1}
            max={8}
            bind:value={team.gen}
        />
    </label>
    <div>
        <input
            type="hidden"
            name="members"
            value={JSON.stringify(team.members)}
        />
        <h3 class="section-title">Members:</h3>
        {#each team.members as member, index}
            <fieldset>
                <legend>Member {index + 1}</legend>
                <Typeahead
                    endpoint={`${API_BASE_URL}/pokemon`}
                    placeholder="Choose Pokemon..."
                    required
                    on:select={(event) => {
                        team.members[index].pokemon = event.detail.result.id;
                        team.members[index].validPokemon = true;
                        team.members = [...team.members];
                    }}
                    on:input={() => {
                        team.members[index].validPokemon = false;
                        team.members = [...team.members];
                    }}
                />
                <div>
                    <label for="member-nickname-{index}">Nickname:</label>
                    <input
                        id="member-nickname-{index}"
                        class="input"
                        type="text"
                        bind:value={team.members[index].nickname}
                        required
                    />
                </div>
                <button class="button-normal" type="button" onclick={() => removeMember(index)}>
                    Remove Member
                </button>
            </fieldset>
        {/each}
    </div>
    {#if team.members.length < MAX_MEMBERS}
        <button class="button-normal" type="button" onclick={addMember}>
            Add Member
        </button>
    {/if}

    <button class="button-submit" type="submit">Confirm</button>
</form>

<style>
    :global(body) {
        background: #d6d6d6;
    }
    form {
        max-width: 500px;
        margin: auto;
    }
    fieldset {
        border: 1px solid #ccc;
        padding: 1em;
        margin-bottom: 1em;
    }
    button {
        margin-top: 1em;
        width: 100px;
    }
    .team-form {
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .popup {
        position: absolute;
        display: flex;
        flex-direction: column;
        top: 30%;
        left: 50%;
        transform: scale(0.95) translate(-50%, -50%);
        background: #fffbe6;
        border: 1px solid #f0ad4e;
        padding: 1.5em 2em;
        border-radius: 8px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.18);
        z-index: 1000;
        color: #333;
        font-size: 1.25rem;
    }
    .popup button {
        margin-top: 1rem;
        margin-bottom: 0;
        background: rgb(134, 69, 97);
    }

    table {
        margin: 0 auto 2rem auto;
        border-collapse: separate;
        border-spacing: 0;
        background: #fff;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.07);
        overflow: hidden;
        min-width: 350px;
    }

    th, td {
        padding: 0.9em 1.2em;
        text-align: left;
    }

    th {
        background: #e9ecef;
        color: #22223b;
        font-size: 1.1rem;
        font-weight: 600;
    }

    td {
        border-bottom: 1px solid #e9ecef;
    }

    tr:last-child td {
        border-bottom: none;
    }

    a {
        color: #5f6fff;
        text-decoration: none;
        font-weight: 500;
        transition: color 0.2s;
    }
    a:hover {
        color: #22223b;
        text-decoration: underline;
    }

    button {
        background: #5f6fff;
        color: #fff;
        border: none;
        border-radius: 7px;
        padding: 0.5em 1.1em;
        font-size: 1rem;
        font-weight: 500;
        cursor: pointer;
        transition: background 0.2s, box-shadow 0.2s;
        box-shadow: 0 1px 4px rgba(95,111,255,0.08);
        margin: 0.2em 0;
    }
    button:hover {
        background: #22223b;
    }

    h2 {
        text-align: center;
        margin-top: 2.5rem;
        color: #22223b;
        font-size: 2rem;
        letter-spacing: 0.5px;
    }

    .team-form {
        background: #fff;
        max-width: 400px;
        margin: 1.5rem auto 0 auto;
        padding: 2rem 2.5rem 1.5rem 2.5rem;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.07);
        display: flex;
        flex-direction: column;
        gap: 1.1rem;
    }

    .team-form label {
        display: flex;
        flex-direction: column;
        font-weight: 500;
        color: #22223b;
        margin-bottom: 0.5rem;
        font-size: 1.05rem;
    }

    .team-form .inputs {
        margin-top: 0.3rem;
        padding: 0.5em 0.8em;
        border: 1px solid #bfc0c0;
        border-radius: 6px;
        font-size: 1rem;
        background: #f6f8fa;
        transition: border 0.2s;
    }
    .team-form .inputs:focus {
        border: 1.5px solid #5f6fff;
        outline: none;
    }

    .team-form .section-title {
        margin: 1.2rem 0 0.5rem 0;
        color: #5f6fff;
        font-size: 1.15rem;
        font-weight: 600;
    }

    .team-form fieldset {
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
        background: #f8fafc;
    }

    .team-form legend {
        font-size: 1.05rem;
        color: #22223b;
        font-weight: 600;
        padding: 0 0.5rem;
    }

    .team-form .button-normal {
        background: #e9ecef;
        color: #22223b;
        border: none;
        border-radius: 6px;
        padding: 0.4em 0.9em;
        font-size: 0.98rem;
        font-weight: 500;
        cursor: pointer;
        transition: background 0.2s;
    }
    .team-form .button-normal:hover {
        background: #ffb4a2;
        color: #fff;
    }

    .team-form .button-submit {
        width: fit-content;
        margin-top: 1.2rem;
        background: #5f6fff;
        color: #fff;
        font-weight: 600;
        border-radius: 7px;
        padding: 0.6em 1.3em;
        font-size: 1.08rem;
        box-shadow: 0 1px 4px rgba(95,111,255,0.08);
    }
    .team-form .button-submit:hover {
        background: #22223b;
    }

    @media (max-width: 600px) {
        .team-form {
            padding: 1.2rem 0.7rem;
        }
        table {
            min-width: 95vw;
        }
    }
</style>
