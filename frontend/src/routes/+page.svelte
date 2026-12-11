<script>
    import "$lib/header-style.css";
    import "$lib/pokeball.css"

    function goToRandomPokemon() {
        const usePrimaryRange = Math.random() < 0.9;
        let id;
        if (usePrimaryRange) {
            id = Math.floor(Math.random() * 898) + 1;
        } else {
            id = Math.floor(Math.random() * 194) + 10000;
        }
        window.location.href = `/pokemon/${id}`;
    }
</script>

<div class="container">
    <h1 class="title">Welcome to Elite Four's Introdex</h1>
    <p>
        Visit
        <a href="https://github.com/intro-tb022/tp2-parte-3-elite-four/">
            <strong>Our GitHub Repository</strong>
        </a> to read the documentation and code
    </p>

    <button class="pokeball-home" type="button" on:click={goToRandomPokemon} title="Random Pokemon" aria-label="Go to random Pokemon">
        <img
            src="/POKEBALL.png"
            alt="Pokeball IMG"
            style="display: block; margin: 0 auto; width: 80%; max-width: 600px;"
        />
    </button>
</div>


<style>
    :global(body) {
        background: linear-gradient(to bottom, #ffffff 0%, #b4b4b4 100%) !important;
    }
    .container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        margin-top: 1%;
    }
    .title {
        text-align: center;
        color: #333;
        font-size: 2.5em;
        margin-top: 20px;
        text-decoration: underline;
        text-shadow: 1px 2px 3px rgba(0, 0, 0, 0.586);
        font-size: 2.5em;
    }

    p {
        text-align: center;
        font-size: 1.2em;
        color: #555;
    }

    a {
        color: #007bff;
        text-decoration: none;
    }

    a:hover {
        text-decoration: underline;
    }
</style>
