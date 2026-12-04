<script>
    import "$lib/table-style.css"
    import "$lib/header-style.css"
    
    export let data;
</script>

<h1 class="title">Generaciones</h1>
<table>
    <thead>
        <tr>
            <th>ID</th>
            <th>Nombre</th>
        </tr>
    </thead>

    <tbody>
        {#each data.generaciones as gen}
            <tr>
                <td>
                    {gen.id}
                </td>
                <td>
                   <span class="categoria-pill background-color-gen{gen.id}" style="color: black; min-width:6rem;">
                    {gen.nombre}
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

    table {
        background-color: white;
    }

    th, td {
        width: 140px;
    }
</style>
