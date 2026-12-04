<div class="no-results-container">
    <p class="no-results">{message || "NO se encontraron resultados"}.</p>
    <img src="https://www.pinclipart.com/picdir/big/33-334904_pokemon-clip-art-pikachu-laying-down-png-download.png" alt="No results">
</div>

<script>
    export let message = "";
</script>

<style>
.no-results-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    width: 100%;
}

.no-results-container img {
    width: 20%;
    height: 20%;
    margin-bottom: 1em;
}

.no-results {
    text-align: center;
    margin-top: 2em;
    font-size: 150%;
    color: #888;
}
</style>