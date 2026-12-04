<script>
    import Typeahead from "$lib/components/typeahead.svelte";
    import "$lib/header-style.css";
    import "$lib/table-style.css";
    import { page } from '$app/stores';
    const MAX_INTEGRANTES = 6;
    let { data } = $props();
    const form = $derived(() => $page.form);
    // https://stackoverflow.com/questions/76037679/what-are-the-differences-between-throw-error-and-return-fail-in-sveltekit
    // https://svelte.dev/docs/kit/form-actions
    /** @type {{ apodo: string; pokemon: number; pokemonValido?: boolean }[]} */
    let integrantes = [];
    let equipo = $state({
        nombre: "",
        gen: 1,
        integrantes: integrantes,
    });
    function agregarIntegrante() {
        if (equipo.integrantes.length < MAX_INTEGRANTES) {
            equipo.integrantes.push({ apodo: "", pokemon: 0 });
            equipo.integrantes = [...equipo.integrantes]; // ensure reactivity
        }
    }
    function quitarIntegrante(index) {
        equipo.integrantes.splice(index, 1);
    }
    let ShopPopupError = $state(false);
    let popupMsg = $state("");
    let errorHandled = false;
    
    function IsValidSubmit(event) {
        const allValid = equipo.integrantes.every((i) => i.pokemonValido);
        const TeamValid =
            String(equipo.nombre).trim().length > 0 &&
            !data.equipos.some((e) => e.nombre === equipo.nombre) &&
            equipo.gen >= 1 &&
            equipo.gen <= 8;
        if (!TeamValid) {
            popupMsg = "El nombre del equipo ya fue utilizado.";
            ShopPopupError = true;
            event.preventDefault();
            return;
        }
        if (equipo.integrantes.length === 0) {
            return;
        }
        if (!allValid) {
            popupMsg =
                "Por favor, selecciona un Pokémon válido para cada integrante.";
            ShopPopupError = true;
            event.preventDefault();
        }
        console.log(ShopPopupError)
    }
    $effect(() => {
        if (form()?.error && !errorHandled) {
            popupMsg = form()?.detail
            ShopPopupError = true;
            errorHandled = true;
        }
    });
</script>

<h1 class="title">Equipos</h1>

<table>
    <thead>
        <tr>
            <th>Nombre</th>
        </tr>
    </thead>
    <tbody>
        {#each data.equipos as equipo}
            <tr>
                <td><a href="/equipos/{equipo.id}"> {equipo.nombre} </a></td>
                <td>
                    <form method="POST" action="?/delete">
                        <input type="hidden" name="id" value={equipo.id} />
                        <button class="button-submit" type="submit">Eliminar</button>
                    </form>
                </td>
            </tr>
        {/each}
    </tbody>
</table>

<h2>Nuevo Equipo</h2>
{#if ShopPopupError}
    <div class="popup">
        {popupMsg}
        <div style="display:flex; justify-content: center;">
            <button onclick={() => { ShopPopupError = false; errorHandled = false }}>Cerrar</button>
        </div>
    </div>
{/if}
<form
    id="equipo_form"
    onsubmit={IsValidSubmit}
    class="equipo-form"
    method="POST"
    action="?/create"
>
    <label>
        Nombre:
        <input class="inputs" type="text" name="nombre" autocomplete="off" bind:value={equipo.nombre} required/>
    </label>

    <label>
        Generación:
        <input
            name="id_generacion"
            class="inputs"
            type="number"
            min=1
            max=8
            bind:value={equipo.gen}
        />
    </label>
    <div>
        <input
            type="hidden"
            name="integrantes"
            value={JSON.stringify(equipo.integrantes)}
        />
        <h3 class="section-title">Integrantes:</h3>
        {#each equipo.integrantes as integrante, index}
            <fieldset>
                <legend>Integrante {index + 1}</legend>
                <Typeahead
                    endpoint={`http://localhost:8000/pokemon`}
                    placeholder="Elegir pokemon..."
                    required
                    on:select={(event) => {
                        equipo.integrantes[index].pokemon =
                            event.detail.result.id;
                        equipo.integrantes[index].pokemonValido = true;
                        equipo.integrantes = [...equipo.integrantes];
                    }}
                    on:input={() => {
                        equipo.integrantes[index].pokemonValido = false;
                        equipo.integrantes = [...equipo.integrantes];
                    }}
                />
                <div>
                    <label for="integrante-apodo-{index}">Apodo:</label>
                    <input
                        id="integrante-apodo-{index}"
                        class="input"
                        type="text"
                        bind:value={equipo.integrantes[index].apodo}
                        required
                    />
                </div>
                <button class="button-normal" type="button" onclick={() => quitarIntegrante(index)}>
                    Quitar Integrante
                </button>
            </fieldset>
        {/each}
    </div>
    {#if equipo.integrantes.length < MAX_INTEGRANTES}
        <button class="button-normal" type="button" onclick={agregarIntegrante}>
            Agregar Integrante
        </button>
    {/if}

    <button class="button-submit" type="submit">Confirmar</button>
</form>

<style>
    :global(body) {
        background: #d6d6d6;
    }
    form {
        max-width: 500px;
        margin: auto;
    }
    fieldset {
        border: 1px solid #ccc;
        padding: 1em;
        margin-bottom: 1em;
    }
    button {
        margin-top: 1em;
        width: 100px;
    }
    .equipo-form {
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .popup {
        position: absolute;
        display: flex;
        flex-direction: column;
        top: 30%;
        left: 50%;
        transform: scale(0.95) translate(-50%, -50%);
        background: #fffbe6;
        border: 1px solid #f0ad4e;
        padding: 1.5em 2em;
        border-radius: 8px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.18);
        z-index: 1000;
        color: #333;
        font-size: 1.25rem;
    }
    .popup button {
        margin-top: 1rem;
        margin-bottom: 0;
        background: rgb(134, 69, 97);
    }

    table {
        margin: 0 auto 2rem auto;
        border-collapse: separate;
        border-spacing: 0;
        background: #fff;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.07);
        overflow: hidden;
        min-width: 350px;
    }

    th, td {
        padding: 0.9em 1.2em;
        text-align: left;
    }

    th {
        background: #e9ecef;
        color: #22223b;
        font-size: 1.1rem;
        font-weight: 600;
    }

    td {
        border-bottom: 1px solid #e9ecef;
    }

    tr:last-child td {
        border-bottom: none;
    }

    a {
        color: #5f6fff;
        text-decoration: none;
        font-weight: 500;
        transition: color 0.2s;
    }
    a:hover {
        color: #22223b;
        text-decoration: underline;
    }

    button {
        background: #5f6fff;
        color: #fff;
        border: none;
        border-radius: 7px;
        padding: 0.5em 1.1em;
        font-size: 1rem;
        font-weight: 500;
        cursor: pointer;
        transition: background 0.2s, box-shadow 0.2s;
        box-shadow: 0 1px 4px rgba(95,111,255,0.08);
        margin: 0.2em 0;
    }
    button:hover {
        background: #22223b;
    }

    h2 {
        text-align: center;
        margin-top: 2.5rem;
        color: #22223b;
        font-size: 2rem;
        letter-spacing: 0.5px;
    }

    .equipo-form {
        background: #fff;
        max-width: 400px;
        margin: 1.5rem auto 0 auto;
        padding: 2rem 2.5rem 1.5rem 2.5rem;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.07);
        display: flex;
        flex-direction: column;
        gap: 1.1rem;
    }

    .equipo-form label {
        display: flex;
        flex-direction: column;
        font-weight: 500;
        color: #22223b;
        margin-bottom: 0.5rem;
        font-size: 1.05rem;
    }

    .equipo-form .inputs {
        margin-top: 0.3rem;
        padding: 0.5em 0.8em;
        border: 1px solid #bfc0c0;
        border-radius: 6px;
        font-size: 1rem;
        background: #f6f8fa;
        transition: border 0.2s;
    }
    .equipo-form .inputs:focus {
        border: 1.5px solid #5f6fff;
        outline: none;
    }

    .equipo-form .section-title {
        margin: 1.2rem 0 0.5rem 0;
        color: #5f6fff;
        font-size: 1.15rem;
        font-weight: 600;
    }

    .equipo-form fieldset {
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
        background: #f8fafc;
    }

    .equipo-form legend {
        font-size: 1.05rem;
        color: #22223b;
        font-weight: 600;
        padding: 0 0.5rem;
    }

    .equipo-form .button-normal {
        background: #e9ecef;
        color: #22223b;
        border: none;
        border-radius: 6px;
        padding: 0.4em 0.9em;
        font-size: 0.98rem;
        font-weight: 500;
        cursor: pointer;
        transition: background 0.2s;
    }
    .equipo-form .button-normal:hover {
        background: #ffb4a2;
        color: #fff;
    }

    .equipo-form .button-submit {
        width: fit-content;
        margin-top: 1.2rem;
        background: #5f6fff;
        color: #fff;
        font-weight: 600;
        border-radius: 7px;
        padding: 0.6em 1.3em;
        font-size: 1.08rem;
        box-shadow: 0 1px 4px rgba(95,111,255,0.08);
    }
    .equipo-form .button-submit:hover {
        background: #22223b;
    }

    @media (max-width: 600px) {
        .equipo-form {
            padding: 1.2rem 0.7rem;
        }
        table {
            min-width: 95vw;
        }
    }
</style>
