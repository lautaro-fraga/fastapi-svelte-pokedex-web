<script>
    import NavBar from "$lib/components/navbar.svelte"
</script>

<div class="app">
    <NavBar/>

    <main>
        <slot/>
    </main>
</div>
