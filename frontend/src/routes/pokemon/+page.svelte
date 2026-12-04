<script>
    import Pagination from "$lib/components/pagination.svelte";
    import Typeahead from "$lib/components/typeahead.svelte";
    import "$lib/header-style.css";
    import "$lib/table-style.css";
    import "$lib/pokemon.css";
    import NotFound from "$lib/components/NotFound.svelte";
    import { toTitleCase } from "$lib/functions.js";
    const { data } = $props();
    let nombre_parcial = $state("");
</script>

<div class="header-container">
    <h1 class="title">Pokemons</h1>
</div>

<Pagination
    currentPage={data.currentPage}
    pageSize={data.pageSize}
    hasMore={data.hasMore}
/>

<form method="get" class="search_form">
    <div class="search_fields">
        <input type="hidden" name="nombre_parcial" value={nombre_parcial} />
        <Typeahead
            endpoint={`http://localhost:8000/pokemon`}
            placeholder="Buscar por nombre..."
            required={false}
            stylec=""
            styleinput=""
            on:select={(event) => {
                nombre_parcial = event.detail.result.nombre
            }}
            on:input={(event) => {
                nombre_parcial = event.detail.value;
            }}
        />
        <select name="tipo">
            <option value="">Todos los tipos</option>
            <option value="1">Normal</option>
            <option value="2">Lucha</option>
            <option value="3">Volador</option>
            <option value="4">Veneno</option>
            <option value="5">Tierra</option>
            <option value="6">Roca</option>
            <option value="7">Bicho</option>
            <option value="8">Fantasma</option>
            <option value="9">Acero</option>
            <option value="10">Fuego</option>
            <option value="11">Agua</option>
            <option value="12">Planta</option>
            <option value="13">Eléctrico</option>
            <option value="14">Psíquico</option>
            <option value="15">Hielo</option>
            <option value="16">Dragón</option>
            <option value="17">Siniestro</option>
            <option value="18">Hada</option>
        </select>
    </div>
    <div class="submit_search">
        <input type="hidden" name="page" value=0/>
        <button class="search_button" type="submit">Buscar</button>
    </div>
</form>

{#if data.pokemons.length === 0}
    <NotFound message="No se encontraron pokemons"/>
{:else}
    <ul class="pokemon-list">
    {#each data.pokemons as pok}
        <li>
            <a href={`/pokemon/${pok.id}`}>
                <img src={pok.imagen} alt={pok.nombre} />
            </a>
            <div class="pokemon-info">
                <p class="pokemon-id">
                    N.º {pok.id}
                </p>
                <h4 class="NAME">{toTitleCase(pok.nombre)}</h4>
                <div class="abilities">
                    {#each pok.tipos as tipo}
                        <span
                            class="pill background-color-{tipo.nombre.toLowerCase()}"
                        >
                            {tipo.nombre}
                        </span>
                    {/each}
                </div>
            </div>
        </li>
    {/each}
</ul>
{/if}