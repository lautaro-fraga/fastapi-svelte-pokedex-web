<script>
    import "$lib/table-style.css";
    import "$lib/header-style.css"
    
    export let data;
</script>
<h1 class="title">Tipos</h1>
<table class="table">
    <thead>
        <tr>
            <th>Nombre</th>
            <th>Debilidades</th>
        </tr>
    </thead>

    <tbody>
        {#each data.tipos as tipo}
            <tr>
                <td>
                    <a class="type_link" href="/pokemon?nombre_parcial=&tipo={tipo.id}&page=0" data-sveltekit-reload>
                        <span class="categoria-pill background-color-{tipo.nombre.toLowerCase()}" style="color: black">
                            {tipo.nombre}
                        </span>
                    </a>
                </td>
                <td id="td_weakness">
                    {#each tipo.debilidades as debilidad}
                        <a class="type_link" href="/pokemon?nombre_parcial=&tipo={debilidad.id}&page=0" data-sveltekit-reload>
                            <span class="categoria-pill background-color-{debilidad.nombre.toLowerCase()}" style="color: black; margin-top: 0.2rem">
                                {debilidad.nombre}
                            </span>
                        </a>
                    {/each}
                </td>
            </tr>
        {/each}
    </tbody>
</table>

<style>
    table {
        font-size: 1.25rem;
    }
    .categoria-pill {
        transition: filter 0.2s, box-shadow 0.2s;
        font-size: 1rem;
        min-width: 6rem fit-content;
    }
    .type_link:hover .categoria-pill
        {
        filter: brightness(1.15);
        box-shadow: 0 2px 8px rgb(0, 0, 0);
        text-decoration: underline;
        }
    #td_weakness {
        display: flex;
        flex-direction: column;
    }
    
</style>
