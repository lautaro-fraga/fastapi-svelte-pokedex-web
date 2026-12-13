<script>
    import Pagination from "$lib/components/pagination.svelte";
    import Typeahead from "$lib/components/typeahead.svelte";
    import NotFound from "$lib/components/not-found.svelte";
    import { API_BASE_URL } from "$lib/api.js";
    import { toTitleCase } from "$lib/functions.js";
    import "$lib/header-style.css";
    import "$lib/table-style.css";
    import "$lib/pokemon.css";

    const { data } = $props();
    let partialName = $state("");
</script>

<div class="header-container">
    <h1 class="title">Pokemon</h1>
</div>

<Pagination
    currentPage={data.currentPage}
    pageSize={data.pageSize}
    hasMore={data.hasMore}
/>

<form method="get" class="search_form">
    <div class="search_fields">
        <input type="hidden" name="partial_name" value={partialName} />
        <Typeahead
            endpoint={`${API_BASE_URL}/pokemon`}
            placeholder="Search by name..."
            required={false}
            stylec=""
            styleinput=""
            on:select={(event) => {
                partialName = event.detail.result.name;
            }}
            on:input={(event) => {
                partialName = event.detail.value;
            }}
        />
        <select name="type_id">
            <option value="">All types</option>
            <option value="1">Normal</option>
            <option value="2">Fighting</option>
            <option value="3">Flying</option>
            <option value="4">Poison</option>
            <option value="5">Ground</option>
            <option value="6">Rock</option>
            <option value="7">Bug</option>
            <option value="8">Ghost</option>
            <option value="9">Steel</option>
            <option value="10">Fire</option>
            <option value="11">Water</option>
            <option value="12">Grass</option>
            <option value="13">Electric</option>
            <option value="14">Psychic</option>
            <option value="15">Ice</option>
            <option value="16">Dragon</option>
            <option value="17">Dark</option>
            <option value="18">Fairy</option>
        </select>
    </div>
    <div class="submit_search">
        <input type="hidden" name="page" value={0} />
        <button class="search_button" type="submit">Search</button>
    </div>
</form>

{#if data.searchError}
    <NotFound message={data.searchError} />
{:else if data.pokemon.length === 0}
    <NotFound message="No Pokemon found" />
{:else}
    <ul class="pokemon-list">
        {#each data.pokemon as pok}
            <li>
                <a href={`/pokemon/${pok.id}`}>
                    <img src={pok.image} alt={pok.name} />
                </a>
                <div class="pokemon-info">
                    <p class="pokemon-id">
                        #{pok.id}
                    </p>
                    <h4 class="NAME">{toTitleCase(pok.name)}</h4>
                    <div class="abilities">
                        {#each pok.types as typeItem}
                            <span
                                class="pill background-color-{typeItem.name.toLowerCase()}"
                            >
                                {typeItem.name}
                            </span>
                        {/each}
                    </div>
                </div>
            </li>
        {/each}
    </ul>
{/if}
