<script>
    export let data;
    export let form;
    const { team } = data;
    import { API_BASE_URL } from "$lib/api.js";
    import { toTitleCase } from "$lib/functions.js";
    import "$lib/header-style.css";
    import "$lib/table-style.css";
    import "$lib/pokemon.css";
    import Typeahead from "$lib/components/typeahead.svelte";

    let moveToAdd = 0;
    let addMemberPokemonId = "";
</script>

<div class="team-container">
    <div class="team-header">
        <h1 class="title">{team.name}</h1>
        <div class="generation">{team.generation.name}</div>
    </div>

    <div class="members-list">
        {#each team.members as member, index}
            <div class="member-card">
                <div class="id-container"><span>#{member.id}</span></div>
                <img
                    class="pokemon-img"
                    src={member.pokemon.image}
                    alt={member.pokemon.name}
                />
                <div class="pokemon-name">{toTitleCase(member.pokemon.name)}</div>
                <div class="nickname">Nickname: <b>{member.nickname}</b></div>
                <form class="search_fields" method="POST" action="?/update">
                    <input type="hidden" name="team_id" value={team.id} />
                    <input type="hidden" name="member_id" value={member.id} />
                    <input
                        type="hidden"
                        name="moves"
                        value={JSON.stringify(member.moves.map((m) => m.id))}
                    />
                    <input type="text" name="nickname" required />
                    <button class="button-normal" type="submit">Change nickname</button>
                    {#if form?.nicknameError && form?.memberId == member.id}
                        <div class="form-error">{form.nicknameError}</div>
                    {/if}
                </form>
                <br />
                <div class="types">
                    {#each member.pokemon.types as typeItem}
                        <span class="type-pill background-color-{typeItem.name.toLowerCase()}"
                            >{typeItem.name}</span
                        >
                    {/each}
                </div>
                <table class="stats-table">
                    <tbody>
                        <tr>
                            <th>HP</th>
                            <td>{member.pokemon.stats.hp}</td>
                            <th>Speed</th>
                            <td>{member.pokemon.stats.speed}</td>
                        </tr>
                        <tr>
                            <th>Attack</th>
                            <td>{member.pokemon.stats.attack}</td>
                            <th>Defense</th>
                            <td>{member.pokemon.stats.defense}</td>
                        </tr>
                        <tr>
                            <th>Sp. Atk</th>
                            <td>{member.pokemon.stats.special_attack}</td>
                            <th>Sp. Def</th>
                            <td>{member.pokemon.stats.special_defense}</td>
                        </tr>
                    </tbody>
                </table>
                <div class="moves-list">
                    {#if member.moves.length > 0}
                        <div class="moves-list-title">Moves:</div>
                        {#each member.moves as move}
                            <div class="move-item">
                                <a href="../moves/{move.id}">
                                    <span class="move-badge">{move.name}</span>
                                </a>
                                <form method="POST" action="?/update">
                                    <input type="hidden" name="team_id" value={team.id} />
                                    <input type="hidden" name="member_id" value={member.id} />
                                    <input type="hidden" name="nickname" value={member.nickname} />
                                    <input
                                        type="hidden"
                                        name="moves"
                                        value={JSON.stringify(
                                            member.moves
                                                .filter((i) => i.id !== move.id)
                                                .map((m) => m.id)
                                        )}
                                    />
                                    <button class="button-normal" type="submit">X</button>
                                </form>
                            </div>
                        {/each}
                    {/if}
                    {#if form?.nicknameError && form?.memberId == member.id}
                        <div class="form-error">{form.nicknameError}</div>
                    {/if}
                </div>
                <div class="container_addmove">
                    <form class="search_form" method="POST" action="?/add_move">
                        <input type="hidden" name="team_id" value={team.id} />
                        <input type="hidden" name="member_id" value={member.id} />
                        <input type="hidden" name="move_id" value={moveToAdd} />
                        <Typeahead
                            endpoint={`${API_BASE_URL}/moves`}
                            placeholder="Add move"
                            on:select={async (event) => {
                                const selectedMove = event.detail.result;
                                moveToAdd = selectedMove.id;
                                team.members = [...team.members];
                            }}
                            on:input={() => {
                                team.members[index].validMove = false;
                                team.members[index].moveError = "";
                                team.members = [...team.members];
                            }}
                        />
                        <button class="button-normal" style="margin-top: 0.5rem;" type="submit"
                            >Confirm</button
                        >
                        <br />
                        {#if form?.moveError && form?.memberId == member.id}
                            <div>{form.moveError}</div>
                        {/if}
                    </form>
                </div>

                <form method="POST" action="?/delete">
                    <input type="hidden" name="team_id" value={team.id} />
                    <input type="hidden" name="member_id" value={member.id} />
                    <button class="button-normal" type="submit">Delete</button>
                </form>
            </div>
        {/each}
    </div>
</div>

<section class="team-edit-section">
    <h2>Edit Team</h2>
    <form class="team-edit-form" method="POST" action="?/edit_team">
        <div class="form-row">
            <label for="team_name">Team name:</label>
            <input type="text" id="team_name" name="name" value={team.name} required />
        </div>
        <div class="form-row">
            <label for="team_generation">Generation:</label>
            <select id="team_generation" name="generation_id" required>
                {#each Array(8) as _, i}
                    <option value={i + 1} selected={team.generation.id === i + 1}>
                        {i + 1}
                    </option>
                {/each}
            </select>
        </div>
        <button class="button-normal" type="submit">Save Changes</button>
        {#if form?.editTeamError}
            <div class="form-error">{form.editTeamError}</div>
        {/if}
        {#if form?.editTeamSuccess}
            <div class="form-success">Team updated successfully!</div>
        {/if}
    </form>

    <h2 style="margin-top:2rem;">Add Member</h2>
    <form class="add-member-form" method="POST" action="?/add_member">
        <div class="form-row">
            <label for="pokemon_member">Pokemon:</label>
            <Typeahead
                stylec="width: 100%;"
                styleinput="padding: 0.5rem 0 0.5rem 0; text-indent: 0.6rem"
                endpoint={`${API_BASE_URL}/pokemon`}
                placeholder="Search Pokemon"
                required
                on:select={(event) => (addMemberPokemonId = event.detail.result.id)}
            />
            <input type="hidden" name="pokemon_id" value={addMemberPokemonId} />
        </div>
        <div class="form-row">
            <label for="member_nickname">Nickname:</label>
            <input type="text" id="member_nickname" name="nickname" maxlength="20" required />
        </div>
        <button class="button-normal" type="submit">Add Member</button>
        {#if form?.addMemberError}
            <div class="form-error">{form.addMemberError}</div>
        {/if}
        {#if form?.addMemberSuccess}
            <div class="form-success">Member added successfully!</div>
        {/if}
    </form>
</section>

<style>
    .team-container {
        max-width: 1200px;
        margin: 2rem auto;
        padding: 2rem;
        background: #ababab;
        border-radius: 18px;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.08);
    }
    .team-header {
        text-align: center;
        margin-bottom: 2rem;
    }
    .team-header h1 {
        font-size: 2.5rem;
        margin: 0;
        color: #2d3748;
    }
    .team-header .generation {
        font-weight: 400;
        font-size: 1.2rem;
        text-shadow: 1px 2px 3px rgba(0, 0, 0, 0.586);
        color: #3f4c62;
        margin-top: 0.5rem;
    }
    .members-list {
        display: flex;
        flex-wrap: wrap;
        gap: 2rem;
        justify-content: center;
    }
    .member-card {
        background: #fff;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.07);
        padding: 1.5rem;
        width: 40%;
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    .id-container {
        width: 100%;
        text-align: left;
        font-weight: 600;
        margin: 0;
        padding: 0;
    }
    .pokemon-img {
        width: 120px;
        height: 120px;
        object-fit: contain;
        margin-bottom: 1rem;
        background: #f1f5f9;
        border-radius: 50%;
        border: 2px solid #e2e8f0;
    }
    .pokemon-name {
        font-size: 1.35rem;
        font-weight: bold;
        color: #2563eb;
        margin-bottom: 0.2rem;
    }
    .nickname {
        font-size: 1.15rem;
        color: #64748b;
        margin-bottom: 0.5rem;
    }
    .types {
        display: flex;
        gap: 0.5rem;
        margin-bottom: 0.7rem;
    }
    .type-pill {
        color: #374151;
        border-radius: 8px;
        padding: 0.2rem 0.7rem;
        font-size: 0.95rem;
        font-weight: 500;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
    }
    .stats-table {
        width: 100%;
        margin: 0.7rem 0;
        border-collapse: collapse;
        font-size: 0.98rem;
    }

    .stats-table th,
    .stats-table td {
        padding: 0.2rem 0.5rem;
        text-align: left;
    }

    .stats-table th {
        color: #64748b;
        font-weight: 500;
    }

    .stats-table td {
        color: #334155;
    }
    .moves-list {
        margin-top: 0.7rem;
        width: 100%;
    }
    .moves-list-title {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 0.2rem;
        font-weight: 550;
    }
    .move-badge {
        display: inline-block;
        background: #e0e7ff;
        color: #3730a3;
        border-radius: 7px;
        padding: 0.2rem 0.7rem;
        margin: 0.1rem 0.2rem 0.1rem 0;
        font-size: 1rem;
        cursor: pointer;
        text-decoration: none;
        transition:
            background 0.2s,
            color 0.2s,
            box-shadow 0.2s,
            transform 0.2s;
        box-shadow: 0 1px 4px rgba(55, 48, 163, 0.07);
    }

    .move-badge:hover,
    .move-badge:focus {
        background: #6366f1;
        color: #fff;
        box-shadow: 0 2px 8px rgba(99, 102, 241, 0.18);
        transform: scale(1.08);
        text-decoration: underline;
    }
    .button-normal {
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
    .button-normal:hover {
        background: #ffb4a2;
        color: #fff;
    }

    .search_fields input[type="text"] {
        width: 50%;
        line-height: 0.85rem;
        margin-right: 0.25rem;
    }

    .container_addmove {
        display: flex;
        flex-direction: column;
        margin: 0 auto;
        align-items: center;
        width: 100%;
    }

    .move-item {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 4px;
    }

    .team-edit-section {
        background: #f5f7fa;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
        padding: 2.5rem 1.5rem 2.5rem 1.5rem;
        margin-bottom: 2.5rem;
        max-width: 1200px;
        margin-left: auto;
        margin-right: auto;
        overflow: auto;
    }

    .team-edit-section h2 {
        font-size: 1.3rem;
        color: #2d2d2d;
        font-weight: 600;
        margin-bottom: 1.1rem;
    }
    .team-edit-form,
    .add-member-form {
        display: flex;
        flex-direction: column;
        gap: 1.2rem;
        margin-bottom: 1.5rem;
    }
    .form-row {
        display: flex;
        flex-direction: column;
        gap: 0.4rem;
    }
    .form-row label {
        font-size: 1rem;
        color: #374151;
        font-weight: 500;
    }
    .form-row input[type="text"],
    .form-row select {
        padding: 0.5rem 0.7rem;
        border-radius: 6px;
        border: 1px solid #cbd5e1;
        font-size: 1rem;
        background: #fff;
        color: #232526;
        width: 100%;
        box-sizing: border-box;
    }
    .form-error {
        color: #b91c1c;
        background: #fee2e2;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        margin-top: 0.5rem;
        font-size: 0.98rem;
    }
    .form-success {
        color: #166534;
        background: #bbf7d0;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        margin-top: 0.5rem;
        font-size: 0.98rem;
    }

    @media (max-width: 800px) {
        .members-list {
            flex-direction: column;
            align-items: center;
        }
        .member-card {
            width: 95%;
        }
    }
</style>
