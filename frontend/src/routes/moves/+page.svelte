<script>
    import "$lib/table-style.css";
    import "$lib/header-style.css";
    import Pagination from "$lib/components/pagination.svelte";

    export let data;
</script>

<h1 class="title">Moves</h1>
<Pagination
    currentPage={data.currentPage}
    pageSize={data.pageSize}
    hasMore={data.hasMore}
/>
<table style="width: 40%;">
    <thead>
        <tr>
            <th>Name</th>
            <th>Generation</th>
            <th>Type</th>
        </tr>
    </thead>
    <tbody>
        {#each data.moves as move}
            <tr>
                <td><a href="/moves/{move.id}">{move.name}</a></td>
                <td>
                    <span class="category-pill background-color-gen{move.generation.id}" style="width: 8rem;">
                        {move.generation.name}
                    </span>
                </td>
                <td>
                    <span class="category-pill background-color-{move.type.name.toLowerCase()}">
                        {move.type.name}
                    </span>
                </td>
            </tr>
        {/each}
    </tbody>
</table>

<style>
    :global(body) {
        background-color: #f0f0f0;
    }

    a {
        text-decoration: none;
        font-weight: bold;
        color: #2769be;
    }

    table {
        background-color: white;
    }

    th, td {
        width: 140px;
    }
</style>
