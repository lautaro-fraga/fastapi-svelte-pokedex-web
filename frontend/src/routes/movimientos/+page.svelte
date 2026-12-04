<script>
    import "$lib/table-style.css";
    import "$lib/header-style.css"
    import Pagination from '$lib/components/pagination.svelte';
    export let data;
</script>

<h1 class="title">Movimientos</h1>
<Pagination 
    currentPage={data.currentPage}
    pageSize={data.pageSize}
    hasMore={data.hasMore}
/>
<table style="width: 40%;">
    <thead>
        <tr>
            <th>Nombre</th>
            <th>Generación</th>
            <th>Tipo</th>
        </tr>
    </thead>
    <tbody>
        {#each data.movimientos as mov}
            <tr>
                <td><a href="/movimientos/{mov.id}">{mov.nombre}</a></td>
                <td>
                    <span class="categoria-pill background-color-gen{mov.generaciones.id}" style="width: 8rem;">
                        {mov.generaciones.nombre}
                    </span>
                </td>
                <td>
                    <span class="categoria-pill background-color-{mov.tipos.nombre.toLowerCase()}">
                        {mov.tipos.nombre}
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