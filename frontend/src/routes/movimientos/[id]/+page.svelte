<script>
    import "$lib/table-style.css";
    import "$lib/header-style.css";
    import "$lib/pokemon.css"
    import { toTitleCase } from "$lib/functions.js";
    import Typeahead from "$lib/components/typeahead.svelte";

    let { data } = $props();
    let mov = data

    let idMovimiento = $state(0);
    let nombreMovimiento = "";
    function handleSelect(event) {
        idMovimiento = event.detail.result.id;
        nombreMovimiento = event.detail.result.nombre;
    }
</script>

{#if data.id !== 0}
    <h1 class="title">Información del Movimiento</h1>
{:else}
    <h1 class="title">Buscar Movimiento</h1>
{/if}

<div class="main-content">
    {#if data.id !== 0}
        <section class="info-section">
            <h2>Datos del Movimiento</h2>
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Nombre</th>
                            <th>Generacion</th>
                            <th>Tipo</th>
                            <th>Categoría</th>
                            <th>Potencia</th>
                            <th>Precisión</th>
                            <th>Puntos de Poder</th>
                            <th>Efecto</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{mov.nombre}</td>
                            <td>{mov.generaciones.nombre}</td>
                            <td>{mov.tipos.nombre}</td>
                            <td>{mov.categoria}</td>
                            <td>{mov.potencia}</td>
                            <td>{mov.precision}</td>
                            <td>{mov.puntos_de_poder}</td>
                            <td>{mov.efecto}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </section>

        <section class="pokemons-section">
            {#if mov.pokemon_por_nivel?.length}
                <div class="learn-section">
                    <h2>Aprenden por Nivel</h2>
                    <div class="pokemon-grid">
                        {#each mov.pokemon_por_nivel as poke}
                            <a class="poke-card" href={`/pokemon/${poke.id}`}>
                                <img src={poke.imagen} alt={poke.nombre} />
                                <span>{toTitleCase(poke.nombre)}</span>
                            </a>
                        {/each}
                    </div>
                </div>
            {/if}

            {#if mov.pokemon_por_maquina?.length}
                <div class="learn-section">
                    <h2>Aprenden por Máquina</h2>
                    <div class="pokemon-grid">
                        {#each mov.pokemon_por_maquina as poke}
                            <a class="poke-card" href={`/pokemon/${poke.id}`}>
                                <img src={poke.imagen} alt={poke.nombre} />
                                <span>{toTitleCase(poke.nombre)}</span>
                            </a>
                        {/each}
                    </div>
                </div>
            {/if}

            {#if mov.pokemon_por_huevo?.length}
                <div class="learn-section">
                    <h2>Aprenden por Huevo</h2>
                    <div class="pokemon-grid">
                        {#each mov.pokemon_por_huevo as poke}
                            <a class="poke-card" href={`/pokemon/${poke.id}`}>
                                <img src={poke.imagen} alt={poke.nombre} />
                                <span>{toTitleCase(poke.nombre)}</span>
                            </a>
                        {/each}
                    </div>
                </div>
            {/if}
        </section>
    {/if}
    

    <section class="search-section search_fields">
        {#if data.id !== 0}
            <h3>Buscar Movimiento</h3>
        {/if}
        <form class="search_form" method="GET" action={`/movimientos/${idMovimiento}`} data-sveltekit-reload>
            <Typeahead
                endpoint="http://localhost:8000/movimientos/"
                placeholder="Ingresar Movimiento"
                on:select={handleSelect}
            />
            <button type="submit" class="search_button" id="search_but" disabled={!idMovimiento}>Buscar</button>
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

    .pokemons-section {
        background: #f5f7fa;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.04);
        padding: 2rem;
        display: flex;
        flex-direction: column;
        gap: 2rem;
    }
    .pokemons-section h2 {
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
        .info-section, .pokemons-section, .search-section {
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