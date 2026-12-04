<script>
    import "$lib/header-style.css";
    import "$lib/table-style.css"
    import "$lib/pokemon.css";
    import { toTitleCase } from "$lib/functions";
    import NotFound from "$lib/components/NotFound.svelte";
    export let data;
    const { pokemon, errorType } = data;
</script>


{#if pokemon.length === 0}
    <NotFound message="Pokémon no encontrado" />
{:else if errorType === 422}
    <NotFound message="INVALID ID SYNTAX"/>
{:else}
<div class="page-layout">
    <nav class="pokemon-sidebar">
        <ul>
            <li><a href="#stats">Puntos Base</a></li>
            <li><a href="#evoluciones">Evoluciones</a></li>
            <li><a href="#mov_level">Movimientos por nivel</a></li>
            <li><a href="#mov_egg">Movimientos por huevo</a></li>
            <li><a href="#mov_mach">Movimientos por máquina</a></li>
        </ul>
    </nav>
    <div class="pokemon-detail-container">
        <div class="main-info">
            <h1>{toTitleCase(pokemon.nombre)}</h1>
            <img
                class="pokemon-img-large"
                src={pokemon.imagen}
                alt={pokemon.nombre}
            />
            <div class="desc-block">
                <div class="pokemon-meta">
                    <div><strong>N.º</strong> {pokemon.id}</div>
                    <div><strong>Altura:</strong> {pokemon.altura} m</div>
                    <div><strong>Peso:</strong> {pokemon.peso} kg</div>
                </div>
                <div class="type-block">
                    <strong>Tipos:</strong>
                    {#each pokemon.tipos as tipo}
                        <span
                            class="pill background-color-{tipo.nombre.toLowerCase()}"
                            >{tipo.nombre}</span
                        >
                    {/each}
                </div>
                <div class="gen-block">
                    <strong>Generaciones:</strong>
                    {#if pokemon.generaciones.length === 0}
                        <span>-</span>
                    {:else}
                        {#each pokemon.generaciones as gen}
                            <span
                                style="color: black;"
                                class="pill background-color-gen{gen.id}"
                                >{gen.nombre}</span
                            >
                        {/each}
                    {/if}
                </div>
                <div class="abilities-block">
                    <strong>Habilidades:</strong>
                    {#each pokemon.habilidades as habilidad}
                        <span class="pill background-color-ability">
                            {toTitleCase(habilidad.nombre)}
                        </span>
                    {/each}
                </div>
            </div>
        </div>
        <div id=stats class="stats-block">
            <h3>Puntos de base</h3>
            <div class="stats-bars">
                {#each Object.entries(pokemon.estadisticas) as [stat, value]}
                    <div class="stat-row">
                        <span class="stat-label">{stat}</span>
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

        <div id=evoluciones class="evolutions-block">
            <h3>Evoluciones</h3>
            <div class="evolutions-list">
                {#if pokemon.evoluciones.length === 0}
                    <p>No tiene evoluciones.</p>
                {:else}
                    {#each pokemon.evoluciones as evo}
                        <div class="evo-item">
                            <a href={`/pokemon/${evo.id}`} data-sveltekit-reload>
                                <img src={evo.imagen} alt={evo.nombre} />
                            </a>
                            <div>{toTitleCase(evo.nombre)}</div>
                        </div>
                    {/each}
                {/if}
            </div>
        </div>
        <div class="evolutions-block">
            <h3>Involuciones</h3>
            <div class="evolutions-list">
                {#if pokemon.involuciones.length === 0}
                    <p>No tiene involuciones.</p>
                {:else}
                    {#each pokemon.involuciones as evo}
                        <div class="evo-item">
                            <a href={`/pokemon/${evo.id}`} data-sveltekit-reload>
                                <img src={evo.imagen} alt={evo.nombre} />
                            </a>
                            <div>{toTitleCase(evo.nombre)}</div>
                        </div>
                    {/each}
                {/if}
            </div>
        </div>
        <div id=mov_level class="mov-index-block">
            <h3>Categorías para movimientos</h3>
            <span class="categoria-pill fisico">
                <span class="categoria-icon" title="Fisico">⚔️</span>
                Fisico
            </span>
            <span class="categoria-pill especial">
                <span class="categoria-icon" title="Especial">🌀</span>
                Especial
            </span>
            <span class="categoria-pill estado">
                <span class="categoria-icon" title="Estado">✨</span>
                Estado
            </span>
        </div>
        <div class="movements-block">
            <h3>Movimientos por Nivel</h3>
            {#if pokemon.movimientos_nivel.length === 0}
                <p>No aprende movimientos por nivel.</p>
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
                            <th>Nombre</th>
                            <th>Generación</th>
                            <th>Tipo</th>
                            <th>Categoría</th>
                        </tr>
                    </thead>
                    <tbody>
                        {#each pokemon.movimientos_nivel as mov}
                            <tr>
                                <td>
                                    <a href={`/movimientos/${mov.id}`} data-sveltekit-reload>
                                        {mov.nombre}
                                    </a>
                                </td>
                                <td>{mov.generaciones.nombre}</td>
                                <td>
                                    <span class="categoria-pill background-color-{mov.tipos.nombre.toLowerCase()}">
                                        {mov.tipos.nombre}
                                    </span>
                                </td>
                                <td class="categoria-icon"> 
                                    {#if mov.categoria.toLowerCase() === 'físico'}
                                        <span title="Físico">⚔️</span>
                                    {:else if mov.categoria.toLowerCase() === 'especial'}
                                        <span title="Especial">🌀</span>
                                    {:else if mov.categoria.toLowerCase() === 'estado'}
                                        <span title="Estado">✨</span>
                                    {/if}
                                </td>
                            </tr>
                        {/each}
                    </tbody>
                </table>
            {/if}
        </div>
        <div id=mov_egg class="movements-block">
            <h3>Movimientos por Huevo</h3>
            {#if pokemon.movimientos_huevo.length === 0}
                <p>No aprende movimientos por huevo.</p>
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
                            <th>Nombre</th>
                            <th>Generación</th>
                            <th>Tipo</th>
                            <th>Categoría</th>
                        </tr>
                    </thead>
                    <tbody>
                        {#each pokemon.movimientos_huevo as mov}
                            <tr>
                                <td>
                                    <a href={`/movimientos/${mov.id}`} data-sveltekit-reload>
                                        {mov.nombre}
                                    </a>
                                </td>
                                <td>{mov.generaciones.nombre}</td>
                                <td>
                                    <span class="categoria-pill background-color-{mov.tipos.nombre.toLowerCase()}">
                                        {mov.tipos.nombre}
                                    </span>
                                </td>
                                <td class="categoria-icon"> 
                                    {#if mov.categoria.toLowerCase() === 'físico'}
                                        <span title="Físico">⚔️</span>
                                    {:else if mov.categoria.toLowerCase() === 'especial'}
                                        <span title="Especial">🌀</span>
                                    {:else if mov.categoria.toLowerCase() === 'estado'}
                                        <span title="Estado">✨</span>
                                    {/if}
                                </td>
                            </tr>
                        {/each}
                    </tbody>
                </table>
            {/if}
        </div>
        <div id=mov_mach class="movements-block">
            <h3>Movimientos por Máquina</h3>
            {#if pokemon.movimientos_maquina.length === 0}
                <p>No aprende movimientos por máquina.</p>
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
                            <th>Nombre</th>
                            <th>Generación</th>
                            <th>Tipo</th>
                            <th>Categoría</th>
                        </tr>
                    </thead>
                    <tbody>
                        {#each pokemon.movimientos_maquina as mov}
                            <tr>
                                <td>
                                    <a href={`/movimientos/${mov.id}`} data-sveltekit-reload>
                                        {mov.nombre}
                                    </a>
                                </td>
                                <td>{mov.generaciones.nombre}</td>
                                <td>
                                    <span class="categoria-pill background-color-{mov.tipos.nombre.toLowerCase()}">
                                        {mov.tipos.nombre}
                                    </span>
                                </td>
                                <td class="categoria-icon"> 
                                    {#if mov.categoria.toLowerCase() === 'físico'}
                                        <span title="Físico">⚔️</span>
                                    {:else if mov.categoria.toLowerCase() === 'especial'}
                                        <span title="Especial">🌀</span>
                                    {:else if mov.categoria.toLowerCase() === 'estado'}
                                        <span title="Estado">✨</span>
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

.type-block, .gen-block .abilities-block {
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

/* Stats block */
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

/* Evolutions block */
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
.evo-item img:hover{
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

.mov-index-block {
    width: 100%;
    background: #fff;
    display: flex;
    flex-direction: column;
    gap: 1rem;
    padding: 2rem 0;
    align-items: center;
    justify-content: center;
}
.mov-index-block .categoria-pill {
    width: 40%;
    line-height: 2.25rem;
    font-size: 1rem;
}
.mov-index-block .categoria-icon {
    font-size: 2.5rem;
    text-align: center;
    vertical-align: middle;
}

.fisico {
  background: #f08030;
}
.especial {
  background: #6890f0;
}
.estado {
  background: #a8a878;
  color: #222;
}
.movements-block {
    background: #fff;
    border-radius: 12px;
    padding: 1.2rem;
    box-shadow: 0 1px 6px rgba(0,0,0,0.04);
    margin-top: 0.25rem;
}

.movements-block table {
    width: 100%;
    font-size: 1.1rem;
}

.movements-block tr {
    text-align: center;
}
.movements-block th, .movements-block td {
    border: 1px solid #e0e0e0;
    padding: 0.5rem;
}

.movements-block th {
    background: #f8f8fc;
}

.movements-block a {
    text-decoration: none;
    font-weight: bold;
    color: #0000EE;
}

.movements-block .categoria-pill {
    width: 60%;
}
.categoria-pill:hover {
  transform: scale(1.07);
  box-shadow: 0 4px 16px rgba(0,0,0,0.12);
}
.categoria-icon {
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