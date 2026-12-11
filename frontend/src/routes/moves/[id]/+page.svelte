<script>
    import "$lib/table-style.css";
    import "$lib/header-style.css";
    import "$lib/pokemon.css";
    import { API_BASE_URL } from "$lib/api.js";
    import { toTitleCase } from "$lib/functions.js";
    import Typeahead from "$lib/components/typeahead.svelte";

    let { data } = $props();
    let move = data;

    let selectedMoveId = $state(0);
    function handleSelect(event) {
        selectedMoveId = event.detail.result.id;
    }
</script>

{#if data.id !== 0}
    <h1 class="title">Move Details</h1>
{:else}
    <h1 class="title">Search Move</h1>
{/if}

<div class="main-content">
    {#if data.id !== 0}
        <section class="info-section">
            <h2>Move Information</h2>
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Generation</th>
                            <th>Type</th>
                            <th>Category</th>
                            <th>Power</th>
                            <th>Accuracy</th>
                            <th>PP</th>
                            <th>Effect</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{move.name}</td>
                            <td>{move.generation.name}</td>
                            <td>{move.type.name}</td>
                            <td>{move.category}</td>
                            <td>{move.power}</td>
                            <td>{move.accuracy}</td>
                            <td>{move.power_points}</td>
                            <td>{move.effect}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </section>

        <section class="pokemon-section">
            {#if move.level_pokemon?.length}
                <div class="learn-section">
                    <h2>Learned by Level-up</h2>
                    <div class="pokemon-grid">
                        {#each move.level_pokemon as poke}
                            <a class="poke-card" href={`/pokemon/${poke.id}`}>
                                <img src={poke.image} alt={poke.name} />
                                <span>{toTitleCase(poke.name)}</span>
                            </a>
                        {/each}
                    </div>
                </div>
            {/if}

            {#if move.machine_pokemon?.length}
                <div class="learn-section">
                    <h2>Learned by Machine</h2>
                    <div class="pokemon-grid">
                        {#each move.machine_pokemon as poke}
                            <a class="poke-card" href={`/pokemon/${poke.id}`}>
                                <img src={poke.image} alt={poke.name} />
                                <span>{toTitleCase(poke.name)}</span>
                            </a>
                        {/each}
                    </div>
                </div>
            {/if}

            {#if move.egg_pokemon?.length}
                <div class="learn-section">
                    <h2>Learned by Breeding</h2>
                    <div class="pokemon-grid">
                        {#each move.egg_pokemon as poke}
                            <a class="poke-card" href={`/pokemon/${poke.id}`}>
                                <img src={poke.image} alt={poke.name} />
                                <span>{toTitleCase(poke.name)}</span>
                            </a>
                        {/each}
                    </div>
                </div>
            {/if}
        </section>
    {/if}

    <section class="search-section search_fields">
        {#if data.id !== 0}
            <h3>Search Move</h3>
        {/if}
        <form class="search_form" method="GET" action={`/moves/${selectedMoveId}`} data-sveltekit-reload>
            <Typeahead
                endpoint={`${API_BASE_URL}/moves`}
                placeholder="Enter move name..."
                on:select={handleSelect}
            />
            <button type="submit" class="search_button" id="search_but" disabled={!selectedMoveId}>Search</button>
        </form>
    </section>
</div>

<style>
    :global(body) {
        background: #d6d6d6;
    }
    :global(thead) {
        background-color: #5f6fff96;
        color: #000000;
    }
    .main-content {
        width: 100%;
        max-width: 1100px;
        margin: 0 auto;
        display: flex;
        flex-direction: column;
        gap: 2.5rem;
        align-items: stretch;
    }

    .info-section {
        background: #f5f7fa;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        padding: 2rem 1.5rem 1.5rem 1.5rem;
        margin-bottom: 1.25rem;
    }

    .pokemon-section {
        background: #f5f7fa;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.04);
        padding: 2rem;
        display: flex;
        flex-direction: column;
        gap: 2rem;
    }
    .pokemon-section h2 {
        text-decoration: underline;
    }

    .learn-section {
        margin-top: 0.5rem;
    }

    .learn-section h2 {
        margin-bottom: 0.7rem;
        font-size: 1.2rem;
        color: #2d2d2d;
        font-weight: 600;
    }

    .pokemon-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 1.2rem;
        margin-bottom: 1.5rem;
    }

    .poke-card {
        display: flex;
        flex-direction: column;
        align-items: center;
        text-decoration: none;
        background: #5f6fff2e;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
        padding: 0.7rem 1.1rem;
        transition: transform 0.15s, box-shadow 0.15s;
        color: #232526;
        min-width: 110px;
        width: 120px;
        max-width: 130px;
    }

    .poke-card:hover {
        transform: translateY(-4px) scale(1.04);
        box-shadow: 0 6px 16px rgba(0,0,0,0.13);
        background: #e9f1fb;
    }

    .poke-card img {
        width: 100%;
        height: 100%;
        object-fit: contain;
        margin-bottom: 0.5rem;
        background: #fff;
        border-radius: 50%;
        border: 1px solid #c5c5c5;
    }

    .poke-card span {
        font-size: 1rem;
        font-weight: 500;
        text-align: center;
        margin-top: 0.2rem;
    }

    .search-section {
        background: #f5f7fa;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        padding: 1.5rem;
        margin-top: 2rem;
        margin-bottom: 2rem;
        display: flex;
        flex-direction: column;
    }

    @media (max-width: 700px) {
        .main-content {
            padding: 0 0.5rem;
        }
        .info-section, .pokemon-section, .search-section {
            padding: 1rem 0.5rem;
        }
    }

    h1 {
        margin-top: 50px;
    }

    h3 {
        justify-content: left;
        margin: 10px 0px;
    }

    table {
        margin-top: 50px;
    }

    th, td {
        width: auto;
    }

    form {
        display: flex;
        flex-direction: row;
    }

    #search_but {
        margin-left: 1.5rem;
        margin-top: 0%;
        padding: 0.5rem;
    }
</style>
