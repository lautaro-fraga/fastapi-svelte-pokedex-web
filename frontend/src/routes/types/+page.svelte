<script>
    import "$lib/table-style.css";
    import "$lib/header-style.css";

    export let data;
</script>

<h1 class="title">Types</h1>
<table class="table">
    <thead>
        <tr>
            <th>Name</th>
            <th>Weaknesses</th>
        </tr>
    </thead>

    <tbody>
        {#each data.types as typeItem}
            <tr>
                <td>
                    <a class="type_link" href="/pokemon?partial_name=&type_id={typeItem.id}&page=0" data-sveltekit-reload>
                        <span class="category-pill background-color-{typeItem.name.toLowerCase()}" style="color: black">
                            {typeItem.name}
                        </span>
                    </a>
                </td>
                <td id="td_weakness">
                    {#each typeItem.weaknesses as weakness}
                        <a class="type_link" href="/pokemon?partial_name=&type_id={weakness.id}&page=0" data-sveltekit-reload>
                            <span class="category-pill background-color-{weakness.name.toLowerCase()}" style="color: black; margin-top: 0.2rem">
                                {weakness.name}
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
    .category-pill {
        transition: filter 0.2s, box-shadow 0.2s;
        font-size: 1rem;
        min-width: 6rem;
    }
    .type_link:hover .category-pill {
        filter: brightness(1.15);
        box-shadow: 0 2px 8px rgb(0, 0, 0);
        text-decoration: underline;
    }
    #td_weakness {
        display: flex;
        flex-direction: column;
    }
</style>
