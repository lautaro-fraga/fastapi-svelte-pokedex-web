<script>
    import "$lib/header-style.css";
    import "$lib/table-style.css";
    import "$lib/pokemon.css";
    import { toTitleCase } from "$lib/functions";
    import NotFound from "$lib/components/not-found.svelte";

    export let data;
    const { pokemon, errorType } = data;
</script>

{#if pokemon.length === 0}
    <NotFound message="Pokemon not found" />
{:else if errorType === 422}
    <NotFound message="Invalid ID syntax" />
{:else}
<div class="page-layout">
    <nav class="pokemon-sidebar">
        <ul>
            <li><a href="#stats">Base Stats</a></li>
            <li><a href="#evolutions">Evolutions</a></li>
            <li><a href="#level_moves">Level-up Moves</a></li>
            <li><a href="#egg_moves">Egg Moves</a></li>
            <li><a href="#machine_moves">Machine Moves</a></li>
        </ul>
    </nav>
    <div class="pokemon-detail-container">
        <div class="main-info">
            <h1>{toTitleCase(pokemon.name)}</h1>
            <img
                class="pokemon-img-large"
                src={pokemon.image}
                alt={pokemon.name}
            />
            <div class="desc-block">
                <div class="pokemon-meta">
                    <div><strong>#</strong>{pokemon.id}</div>
                    <div><strong>Height:</strong> {pokemon.height} m</div>
                    <div><strong>Weight:</strong> {pokemon.weight} kg</div>
                </div>
                <div class="type-block">
                    <strong>Types:</strong>
                    {#each pokemon.types as typeItem}
                        <span
                            class="pill background-color-{typeItem.name.toLowerCase()}"
                            >{typeItem.name}</span
                        >
                    {/each}
                </div>
                <div class="gen-block">
                    <strong>Generations:</strong>
                    {#if pokemon.generations.length === 0}
                        <span>-</span>
                    {:else}
                        {#each pokemon.generations as gen}
                            <span
                                style="color: black;"
                                class="pill background-color-gen{gen.id}"
                                >{gen.name}</span
                            >
                        {/each}
                    {/if}
                </div>
                <div class="abilities-block">
                    <strong>Abilities:</strong>
                    {#each pokemon.abilities as ability}
                        <span class="pill background-color-ability">
                            {toTitleCase(ability.name)}
                        </span>
                    {/each}
                </div>
            </div>
        </div>
        <div id="stats" class="stats-block">
            <h3>Base Stats</h3>
            <div class="stats-bars">
                {#each Object.entries(pokemon.stats) as [stat, value]}
                    <div class="stat-row">
                        <span class="stat-label">{stat.replaceAll("_", " ")}</span>
                        <div class="stat-bar-background">
                            <div
                                class="stat-bar"
                                style="width: {value / 150 * 100}%"
                            ></div>
                        </div>
                        <span class="stat-value">{value}</span>
                    </div>
                {/each}
            </div>
        </div>

        <div id="evolutions" class="evolutions-block">
            <h3>Evolutions</h3>
            <div class="evolutions-list">
                {#if pokemon.evolutions.length === 0}
                    <p>No evolutions.</p>
                {:else}
                    {#each pokemon.evolutions as evo}
                        <div class="evo-item">
                            <a href={`/pokemon/${evo.id}`} data-sveltekit-reload>
                                <img src={evo.image} alt={evo.name} />
                            </a>
                            <div>{toTitleCase(evo.name)}</div>
                        </div>
                    {/each}
                {/if}
            </div>
        </div>
        <div class="evolutions-block">
            <h3>Pre-evolutions</h3>
            <div class="evolutions-list">
                {#if pokemon.pre_evolutions.length === 0}
                    <p>No pre-evolutions.</p>
                {:else}
                    {#each pokemon.pre_evolutions as evo}
                        <div class="evo-item">
                            <a href={`/pokemon/${evo.id}`} data-sveltekit-reload>
                                <img src={evo.image} alt={evo.name} />
                            </a>
                            <div>{toTitleCase(evo.name)}</div>
                        </div>
                    {/each}
                {/if}
            </div>
        </div>
        <div id="level_moves" class="move-index-block">
            <h3>Move Categories</h3>
            <span class="category-pill physical">
                <span class="category-icon" title="Physical">⚔️</span>
                Physical
            </span>
            <span class="category-pill special">
                <span class="category-icon" title="Special">🌀</span>
                Special
            </span>
            <span class="category-pill status">
                <span class="category-icon" title="Status">✨</span>
                Status
            </span>
        </div>
        <div class="moves-block">
            <h3>Level-up Moves</h3>
            {#if pokemon.level_moves.length === 0}
                <p>Does not learn moves by level-up.</p>
            {:else}
                <table>
                    <colgroup>
                        <col style="width: 40%">
                        <col style="width: 25%">
                        <col style="width: 20%">
                        <col style="width: 15%">
                    </colgroup>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Generation</th>
                            <th>Type</th>
                            <th>Category</th>
                        </tr>
                    </thead>
                    <tbody>
                        {#each pokemon.level_moves as move}
                            <tr>
                                <td>
                                    <a href={`/moves/${move.id}`} data-sveltekit-reload>
                                        {move.name}
                                    </a>
                                </td>
                                <td>{move.generation.name}</td>
                                <td>
                                    <span class="category-pill background-color-{move.type.name.toLowerCase()}">
                                        {move.type.name}
                                    </span>
                                </td>
                                <td class="category-icon">
                                    {#if move.category.toLowerCase() === 'físico'}
                                        <span title="Physical">⚔️</span>
                                    {:else if move.category.toLowerCase() === 'especial'}
                                        <span title="Special">🌀</span>
                                    {:else if move.category.toLowerCase() === 'estado'}
                                        <span title="Status">✨</span>
                                    {/if}
                                </td>
                            </tr>
                        {/each}
                    </tbody>
                </table>
            {/if}
        </div>
        <div id="egg_moves" class="moves-block">
            <h3>Egg Moves</h3>
            {#if pokemon.egg_moves.length === 0}
                <p>Does not learn moves by breeding.</p>
            {:else}
                <table>
                    <colgroup>
                        <col style="width: 40%">
                        <col style="width: 25%">
                        <col style="width: 20%">
                        <col style="width: 15%">
                    </colgroup>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Generation</th>
                            <th>Type</th>
                            <th>Category</th>
                        </tr>
                    </thead>
                    <tbody>
                        {#each pokemon.egg_moves as move}
                            <tr>
                                <td>
                                    <a href={`/moves/${move.id}`} data-sveltekit-reload>
                                        {move.name}
                                    </a>
                                </td>
                                <td>{move.generation.name}</td>
                                <td>
                                    <span class="category-pill background-color-{move.type.name.toLowerCase()}">
                                        {move.type.name}
                                    </span>
                                </td>
                                <td class="category-icon">
                                    {#if move.category.toLowerCase() === 'físico'}
                                        <span title="Physical">⚔️</span>
                                    {:else if move.category.toLowerCase() === 'especial'}
                                        <span title="Special">🌀</span>
                                    {:else if move.category.toLowerCase() === 'estado'}
                                        <span title="Status">✨</span>
                                    {/if}
                                </td>
                            </tr>
                        {/each}
                    </tbody>
                </table>
            {/if}
        </div>
        <div id="machine_moves" class="moves-block">
            <h3>Machine Moves</h3>
            {#if pokemon.machine_moves.length === 0}
                <p>Does not learn moves by machine.</p>
            {:else}
                <table>
                    <colgroup>
                        <col style="width: 40%">
                        <col style="width: 25%">
                        <col style="width: 20%">
                        <col style="width: 15%">
                    </colgroup>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Generation</th>
                            <th>Type</th>
                            <th>Category</th>
                        </tr>
                    </thead>
                    <tbody>
                        {#each pokemon.machine_moves as move}
                            <tr>
                                <td>
                                    <a href={`/moves/${move.id}`} data-sveltekit-reload>
                                        {move.name}
                                    </a>
                                </td>
                                <td>{move.generation.name}</td>
                                <td>
                                    <span class="category-pill background-color-{move.type.name.toLowerCase()}">
                                        {move.type.name}
                                    </span>
                                </td>
                                <td class="category-icon">
                                    {#if move.category.toLowerCase() === 'físico'}
                                        <span title="Physical">⚔️</span>
                                    {:else if move.category.toLowerCase() === 'especial'}
                                        <span title="Special">🌀</span>
                                    {:else if move.category.toLowerCase() === 'estado'}
                                        <span title="Status">✨</span>
                                    {/if}
                                </td>
                            </tr>
                        {/each}
                    </tbody>
                </table>
            {/if}
        </div>
    </div>
</div>
{/if}
<style>
.page-layout {
    display: flex;
    min-height: 100vh;
}
.pokemon-sidebar {
    position: sticky;
    top: 30%;
    align-self: flex-start;
    min-width: 180px;
    max-width: 220px;
    background: #f8f8fc;
    border: 1px solid #000000;
    padding: 1rem;
    display: flex;
    height: fit-content;
    font-size: 1rem;
}
.pokemon-sidebar ul {
    display: flex;
    flex-direction: column;
    height: 100%;
    list-style: disc inside;
    list-style-type: decimal;
    margin: 0;
    padding: 0.2rem;
    gap: 1.2rem;
}

.pokemon-sidebar a {
    text-decoration: none;
    color: #333;
    font-weight: 600;
    border-radius: 6px;
    padding: 0.4em 0.4em;
    transition: background 0.15s, color 0.15s;
    line-height: 25px;
}
.pokemon-sidebar a:hover, .pokemon-sidebar a:focus {
    background: #6890f0;
    color: #fff;
}

.pokemon-detail-container {
    display: flex;
    flex-direction: column;
    gap: 2rem;
    width: 100%;
    height: 100%;
    max-width: 1200px;
    margin: 2rem auto;
    background: #f8f8fc;
    border-radius: 18px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.08);
    padding: 2rem;
}

.main-info {
    display: flex;
    gap: 2rem;
    align-items: flex-start;
}

.pokemon-img-large {
    width: 180px;
    height: 180px;
    object-fit: contain;
    background: #fff;
    border-radius: 50%;
    border: 2px solid #e0e0e0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
}

.desc-block {
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

.pokemon-meta {
    display: flex;
    gap: 1.5rem;
    font-size: 1.1rem;
}

.type-block, .gen-block, .abilities-block {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
}

.pill {
    display: inline-block;
    padding: 0.3em 0.9em;
    border-radius: 999px;
    font-size: 0.95em;
    margin-right: 0.3em;
    margin-bottom: 0.2em;
    color: #222;
    font-weight: 500;
}

.background-color-ability {
    background: #ffe082;
    color: #333;
}

.stats-block {
    background: #fff;
    border-radius: 12px;
    padding: 1.2rem;
    box-shadow: 0 1px 6px rgba(0,0,0,0.04);
}

.stats-bars {
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
}

.stat-row {
    display: flex;
    align-items: center;
    gap: 0rem;
}

.stat-label {
    width: 20%;
    max-width: 200px;
    margin-right: 5%;
    font-weight: 500;
    text-transform: capitalize;
}

.stat-bar-background {
    flex: 1;
    height: 1.1rem;
    width: 100%;
    background: #e0e0e0;
    border-radius: 7px;
    overflow: hidden;
    margin-right: 0.5rem;
}

.stat-bar {
    height: 100%;
    background: linear-gradient(90deg, #4fc3f7 0%, #1976d2 100%);
    border-radius: 7px;
    transition: width 0.4s;
}

.stat-value {
    width: 32px;
    text-align: right;
    font-weight: 600;
}

.evolutions-block {
    background: #fff;
    border-radius: 12px;
    padding: 1.2rem;
    box-shadow: 0 1px 6px rgba(0,0,0,0.04);
}

.evolutions-list {
    display: flex;
    gap: 2rem;
    flex-wrap: wrap;
    margin-top: 1rem;
}

.evo-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.4rem;
    min-width: 100px;
}
.evo-item img:hover {
    transform: scale(1.1);
    box-shadow: 0 4px 16px rgba(0,0,0,0.12);
}

.evo-item img {
    min-width: 110px;
    object-fit: contain;
    background: #f5f5f5;
    border-radius: 50%;
    border: 1px solid #e0e0e0;
    margin-bottom: 0.4rem;
}

.move-index-block {
    width: 100%;
    background: #fff;
    display: flex;
    flex-direction: column;
    gap: 1rem;
    padding: 2rem 0;
    align-items: center;
    justify-content: center;
}
.move-index-block .category-pill {
    width: 40%;
    line-height: 2.25rem;
    font-size: 1rem;
}
.move-index-block .category-icon {
    font-size: 2.5rem;
    text-align: center;
    vertical-align: middle;
}

.physical {
    background: #f08030;
}
.special {
    background: #6890f0;
}
.status {
    background: #a8a878;
    color: #222;
}
.moves-block {
    background: #fff;
    border-radius: 12px;
    padding: 1.2rem;
    box-shadow: 0 1px 6px rgba(0,0,0,0.04);
    margin-top: 0.25rem;
}

.moves-block table {
    width: 100%;
    font-size: 1.1rem;
}

.moves-block tr {
    text-align: center;
}
.moves-block th, .moves-block td {
    border: 1px solid #e0e0e0;
    padding: 0.5rem;
}

.moves-block th {
    background: #f8f8fc;
}

.moves-block a {
    text-decoration: none;
    font-weight: bold;
    color: #0000EE;
}

.moves-block .category-pill {
    width: 60%;
}
.category-pill:hover {
    transform: scale(1.07);
    box-shadow: 0 4px 16px rgba(0,0,0,0.12);
}
.category-icon {
    font-size: 1.5em;
    text-align: center;
    vertical-align: middle;
}

@media (max-width: 2400px) {
    .pokemon-detail-container {
        padding: 1rem;
    }
    .main-info {
        flex-direction: column;
        align-items: center;
    }
}
</style>
