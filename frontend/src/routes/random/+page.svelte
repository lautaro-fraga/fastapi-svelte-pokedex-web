<script>
    import "$lib/header-style.css"
    import "$lib/pokeball.css"

    function irAPokemonRandom() {
        const primerRango = Math.random() < 0.9;
        let id;
        if (primerRango) {
            id = Math.floor(Math.random() * 898) + 1;
        } else {
            id = Math.floor(Math.random() * 194) + 10000;
        }
        window.location.href = `/pokemon/${id}`;
    }
</script>

<h1>Who's That Pokémon?</h1>

<div class="body">
    <button class="pokeball" type="button" on:click={irAPokemonRandom} title="???" aria-label="Ir a Pokemon">
        <div class="brillo"></div>
    </button>
</div>

<style>
    :global(body) {
        background-color: rgb(105, 110, 110);
        background-image: url(/whos_that_pokemon.jpg);
        background-size: 90%;
        background-position: center;
        background-repeat: no-repeat;
        margin: 0;
    }

    .body {
        justify-content: flex-start;
        padding-left: 400px;
    }

    h1 {
        color: rgb(240, 240, 0);
        font-weight: bolder;
        text-shadow: -1px 0 blue, 0 1px blue, 1px 0 blue, 0 -1px blue;
        font-size: 40px;
        justify-content: left;
        padding-left: 300px;
        margin-bottom: 10px;
    }
</style>