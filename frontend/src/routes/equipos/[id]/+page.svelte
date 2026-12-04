<script>
    export let data;
    export let form;
    const { equipo } = data;
    import { toTitleCase } from "$lib/functions.js"
    import "$lib/header-style.css"
    import "$lib/table-style.css";
    import "$lib/pokemon.css"
    import Typeahead from "$lib/components/typeahead.svelte";
    import { tick } from 'svelte';
    const MAX_MOVIMIENTOS = 4;
    const CANT_INTEGRANTES = equipo.integrantes.length;
    let movimientoAgregar = 0;
    let addMemberPokemonId = "";
</script>

<div class="team-container">
    <div class="team-header">
        <h1 class="title">{equipo.nombre}</h1>
        <div class="generation">{equipo.generacion.nombre}</div>
    </div>

    <div class="integrantes-list">
        {#each equipo.integrantes as integrante, index}
            <div class="integrante-card">
                <div class="id-container"><span>N.° {integrante.id}</span></div>
                <img
                    class="pokemon-img"
                    src={integrante.pokemon.imagen}
                    alt={integrante.pokemon.nombre}
                />
                <div class="pokemon-name">{toTitleCase(integrante.pokemon.nombre)}</div>
                <div class="apodo">Apodo: <b>{integrante.apodo}</b></div>
                <form class="search_fields" method="POST" action="?/update">
                        <input type="hidden" name="id_equipo" value={equipo.id} />
                        <input type="hidden" name="id_integrante" value={integrante.id}/>
                        <input type="hidden" name="movimientos" value={JSON.stringify(integrante.movimientos.map(mov => mov.id))}/>
                        <input type="text" name="apodo" required>
                        <button class="button-normal" type="submit">Cambiar apodo</button>
                        {#if form?.errorApodo && form?.idIntegrante == integrante.id}
                            <div>No se pudo cambiar el apodo</div>
                        {/if}
                </form>
                <br>
                <div class="types">
                    {#each integrante.pokemon.tipos as tipo}
                        <span class="type-pill background-color-{tipo.nombre.toLowerCase()}">{tipo.nombre}</span>
                    {/each}
                </div>
                <table class="stats-table">
                    <tbody>
                        <tr>
                            <th>HP</th>
                            <td>{integrante.pokemon.estadisticas.HP}</td>
                            <th>Velocidad</th>
                            <td>{integrante.pokemon.estadisticas.velocidad}</td>
                        </tr>
                        <tr>
                            <th>Ataque</th>
                            <td>{integrante.pokemon.estadisticas.ataque}</td>
                            <th>Defensa</th>
                            <td>{integrante.pokemon.estadisticas.defensa}</td>
                        </tr>
                        <tr>
                            <th>Ataque Esp.</th>
                            <td
                                >{integrante.pokemon.estadisticas
                                    .ataque_especial}</td
                            >
                            <th>Defensa Esp.</th>
                            <td
                                >{integrante.pokemon.estadisticas
                                    .defensa_especial}</td
                            >
                        </tr>
                    </tbody>
                </table>
                <div class="moves-list">
                    {#if integrante.movimientos.length > 0}
                        <div class="moves-list-title">Movimientos:</div>
                        {#each integrante.movimientos as mov}
                            <div class="move-item">
                                <a href="../movimientos/{mov.id}">
                                    <span class="move-badge">{mov.nombre}</span>
                                </a>
                                <form method="POST" action="?/update">
                                    <input type="hidden" name="id_equipo" value={equipo.id}>
                                    <input type="hidden" name="id_integrante" value={integrante.id}>
                                    <input type="hidden" name="apodo" value={integrante.apodo}>
                                    <input type="hidden" name="movimientos" value={JSON.stringify(integrante.movimientos.filter(i => i.id !== mov.id).map(mov => mov.id))}>
                                    <button class="button-normal" type="submit">X</button>
                                </form>
                            </div>
                        {/each}         
                    {/if}
                </div>
                <div class="container_addmov">
                    <form class="search_form" method="POST" action="?/add_mov"> 
                        <input type="hidden" name="id_equipo" value={equipo.id}>
                        <input type="hidden" name="id_integrante" value={integrante.id}>
                        <input type="hidden" name="movimiento" value={movimientoAgregar}>
                        <Typeahead
                            endpoint="http://localhost:8000/movimientos"
                            placeholder="Agregar movimiento"
                            on:select={async (event) => {
                                const nuevoMovimiento = event.detail.result;
                                movimientoAgregar = nuevoMovimiento.id;
                                equipo.integrantes = [...equipo.integrantes];
                            }}
                            on:input={() => {
                                equipo.integrantes[index].movimientoValido = false;
                                equipo.integrantes[index].errorMovimiento = "";
                                equipo.integrantes = [...equipo.integrantes];
                            }}
                        />
                        <button class="button-normal" style="margin-top: 0.5rem;" type="submit">Confirmar</button>
                        <br>
                        {#if form?.errorMovimiento && form?.idIntegrante == integrante.id}
                            <div>{form.errorMovimiento}</div>
                        {/if}
                    </form>
                </div>
                
                <form method="POST" action="?/delete">
                    <input type="hidden" name="id_equipo" value={equipo.id} />
                    <input type="hidden" name="id_integrante" value={integrante.id} />
                    <button class="button-normal" type="submit">Eliminar</button>
                </form>
            </div>
        {/each}
    </div>
</div>

<section class="team-edit-section">
    <h2>Editar Equipo</h2>
    <form class="team-edit-form" method="POST" action="?/edit_team">
        <div class="form-row">
            <label for="nombre_equipo">Nombre del equipo:</label>
            <input type="text" id="nombre_equipo" name="nombre" value={equipo.nombre} required>
        </div>
        <div class="form-row">
            <label for="generacion_equipo">Generación:</label>
            <select id="generacion_equipo" name="id_generacion" required>
                {#each Array(8) as _, i}
                    <option value={i + 1} selected={equipo.generacion.id === i + 1}>
                        {i + 1}
                    </option>
                {/each}
            </select>
        </div>
        <button class="button-normal" type="submit">Guardar Cambios</button>
        {#if form?.editTeamError}
            <div class="form-error">{form.editTeamError}</div>
        {/if}
        {#if form?.editTeamSuccess}
            <div class="form-success">¡Equipo actualizado correctamente!</div>
        {/if}
    </form>

    <h2 style="margin-top:2rem;">Agregar Integrante</h2>
    <form class="add-member-form" method="POST" action="?/add_member">
        <div class="form-row">
            <label for="pokemon_member">Pokémon:</label>
            <Typeahead
                stylec="width: 100%;"
                styleinput="padding: 0.5rem 0 0.5rem 0; text-indent: 0.6rem"
                endpoint="http://localhost:8000/pokemon"
                placeholder="Buscar Pokémon"
                required
                on:select={event => addMemberPokemonId = event.detail.result.id}
            />
            <input type="hidden" name="id_pokemon" value={addMemberPokemonId}>
        </div>
        <div class="form-row">
            <label for="apodo_member">Apodo:</label>
            <input type="text" id="apodo_member" name="apodo" maxlength="20" required>
        </div>
        <button class="button-normal" type="submit">Agregar Integrante</button>
        {#if form?.addMemberError}
            <div class="form-error">{form.addMemberError}</div>
        {/if}
        {#if form?.addMemberSuccess}
            <div class="form-success">¡Integrante agregado correctamente!</div>
        {/if}
    </form>
</section>

<style>
    .team-container {
        max-width: 1200px;
        margin: 2rem auto;
        padding: 2rem;
        background: #ababab;
        border-radius: 18px;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.08);
    }
    .team-header {
        text-align: center;
        margin-bottom: 2rem;
    }
    .team-header h1 {
        font-size: 2.5rem;
        margin: 0;
        color: #2d3748;
    }
    .team-header .generation {
        font-weight: 400;
        font-size: 1.2rem;
        text-shadow: 1px 2px 3px rgba(0, 0, 0, 0.586);
        color: #3f4c62;
        margin-top: 0.5rem;
    }
    .integrantes-list {
        display: flex;
        flex-wrap: wrap;
        gap: 2rem;
        justify-content: center;
    }
    .integrante-card {
        background: #fff;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.07);
        padding: 1.5rem;
        width: 40%;
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    .id-container {
        width: 100%;
        text-align: left;
        font-weight: 600;
        margin: 0;
        padding: 0;
    }
    .pokemon-img {
        
        width: 120px;
        height: 120px;
        object-fit: contain;
        margin-bottom: 1rem;
        background: #f1f5f9;
        border-radius: 50%;
        border: 2px solid #e2e8f0;
    }
    .pokemon-name {
        font-size: 1.35rem;
        font-weight: bold;
        color: #2563eb;
        margin-bottom: 0.2rem;
    }
    .apodo {
        font-size: 1.15rem;
        color: #64748b;
        margin-bottom: 0.5rem;
    }
    .types {
        display: flex;
        gap: 0.5rem;
        margin-bottom: 0.7rem;
    }
    .type-pill {
        color: #374151;
        border-radius: 8px;
        padding: 0.2rem 0.7rem;
        font-size: 0.95rem;
        font-weight: 500;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
    }
    .stats-table {
        width: 100%;
        margin: 0.7rem 0;
        border-collapse: collapse;
        font-size: 0.98rem;
    }

    .stats-table th,
    .stats-table td {
        padding: 0.2rem 0.5rem;
        text-align: left;
    }

    .stats-table th {
        color: #64748b;
        font-weight: 500;
    }

    .stats-table td {
        color: #334155;
    }
    .moves-list {
        margin-top: 0.7rem;
        width: 100%;
    }
    .moves-list-title {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 0.2rem;
        font-weight: 550;
    }
    .move-badge {
        display: inline-block;
        background: #e0e7ff;
        color: #3730a3;
        border-radius: 7px;
        padding: 0.2rem 0.7rem;
        margin: 0.1rem 0.2rem 0.1rem 0;
        font-size: 1rem;
        cursor: pointer;
        text-decoration: none;
        transition: 
            background 0.2s,
            color 0.2s,
            box-shadow 0.2s,
            transform 0.2s;
        box-shadow: 0 1px 4px rgba(55,48,163,0.07);
    }

    .move-badge:hover,
    .move-badge:focus {
        background: #6366f1;
        color: #fff;
        box-shadow: 0 2px 8px rgba(99,102,241,0.18);
        transform: scale(1.08);
        text-decoration: underline;
    }
    .button-normal {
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
    .button-normal:hover {
        background: #ffb4a2;
        color: #fff;
    }

    .search_fields input[type="text"]{
        width: 50%;
        line-height: 0.85rem;
        margin-right: 0.25rem;
    }

    .container_addmov {
        display: flex;
        flex-direction: column;
        margin: 0 auto;
        align-items: center;
        width: 100%;
    }
    
    .move-item {
        display: flex;
        align-items: center;
        gap: 8px; /* Espacio entre el nombre y el botón */
        margin-bottom: 4px; /* Opcional, para separación entre movimientos */
    }

    .team-edit-section {
        background: #f5f7fa;
        border-radius: 14px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        padding: 2.5rem 1.5rem 2.5rem 1.5rem;
        margin-bottom: 2.5rem;
        max-width: 1200px;
        margin-left: auto;
        margin-right: auto;
        overflow: auto;
    }

    .team-edit-section h2 {
        font-size: 1.3rem;
        color: #2d2d2d;
        font-weight: 600;
        margin-bottom: 1.1rem;
    }
    .team-edit-form, .add-member-form {
        display: flex;
        flex-direction: column;
        gap: 1.2rem;
        margin-bottom: 1.5rem;
    }
    .form-row {
        display: flex;
        flex-direction: column;
        gap: 0.4rem;
    }
    .form-row label {
        font-size: 1rem;
        color: #374151;
        font-weight: 500;
    }
    .form-row input[type="text"], .form-row select {
        padding: 0.5rem 0.7rem;
        border-radius: 6px;
        border: 1px solid #cbd5e1;
        font-size: 1rem;
        background: #fff;
        color: #232526;
        width: 100%;
        box-sizing: border-box;
    }
    .form-error {
        color: #b91c1c;
        background: #fee2e2;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        margin-top: 0.5rem;
        font-size: 0.98rem;
    }
    .form-success {
        color: #166534;
        background: #bbf7d0;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        margin-top: 0.5rem;
        font-size: 0.98rem;
    }

    @media (max-width: 800px) {
        .integrantes-list {
            flex-direction: column;
            align-items: center;
        }
        .integrante-card {
            width: 95%;
        }
    }
</style>
