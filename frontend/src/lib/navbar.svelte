<nav class="navbar-main">
    <div class="navbar-wrapper">
        <button
            class="navbar-back"
            on:click={() => history.back()}
            aria-label="Volver a la página anterior"
        >
            <img
                class="navbar-logo"
                src="/POKEBALL.png"
                alt="Logo de la Pokedex"
                width="24"
                height="24"
            />
            <span>Volver</span>
        </button>
        <ul class="navbar-list" data-sveltekit-reload>
            <li class="navbar-item">
                <a href="/" class="navbar-link">Inicio</a>
            </li>
            <li class="navbar-item dropdown">
                <a href="/pokemon" class="navbar-link" aria-haspopup="true" aria-expanded="false">Pokemon</a>
            </li>
            <li class="navbar-item dropdown">
                <a href="/movimientos" class="navbar-link" aria-haspopup="true" aria-expanded="false">Movimientos</a>
                <ul class="dropdown-menu">
                    <li><a href="/movimientos" class="dropdown-link">Ver</a></li>
                    <li><a href="/movimientos/0" class="dropdown-link">Buscar</a></li>
                </ul>
            </li>
            <li class="navbar-item dropdown">
                <a href="/equipos" class="navbar-link" aria-haspopup="true" aria-expanded="false">Equipos</a>
            </li>
            <li class="navbar-item dropdown">
                <div class="navbar-link" aria-haspopup="true" aria-expanded="false">Extra</div>
                <ul class="dropdown-menu">
                    <li><a href="/generaciones" class="dropdown-link">Generaciones</a></li>
                    <li><a href="/tipos" class="dropdown-link">Tipos</a></li>
                    <li><a href="/random" class="dropdown-link">???</a></li>
                </ul>
            </li>
        </ul>
    </div>
</nav>

<style>
    :global(html) {
        scroll-padding-top: 3rem;
    }
    .navbar-main {
        background: linear-gradient(90deg, #232526 0%, #414345 100%);
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        padding: 0.5rem 0;
        position: sticky;
        z-index: 1001;
        top: 0;
        z-index: 1000;
    }

    .navbar-wrapper {
        margin: 0 auto;
        display: flex;
        align-items: center;
        flex-direction: row;
        position: relative;
        padding: 0 2rem;
    }

    .navbar-back {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        background: transparent;
        border: none;
        color: #fff;
        font-size: 1.1rem;
        font-family: "Flexo-Medium", arial, sans-serif;
        font-weight: bold;
        cursor: pointer;
        transition: color 0.2s;
        padding: 0.4em 0.8em;
        border-radius: 6px;
    }
    .navbar-back:hover {
        background: rgba(255,255,255,0.08);
        color: #ffcb05;
    }

    .navbar-logo {
        display: block;
    }

    .navbar-list {
        display: flex;
        align-items: center;
        gap: 1rem;
        list-style: none;
        margin: 0 auto;
        padding: 0;
    }

    .navbar-item {
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .navbar-link {
        color: #fff;
        font-weight: 600;
        text-decoration: none;
        font-size: 1.05rem;
        padding: 0.7em 1.2em;
        border-radius: 5px;
        transition: background 0.2s, color 0.2s;
        display: inline-block;
        cursor: pointer;
    }
    .navbar-link:hover,
    .navbar-link:focus {
        background: #ffcb05;
        color: #232526;
    }

    .dropdown-menu {
        display: flex;
        flex-direction: column;
        position: absolute;
        top: 100%;
        left: 50%;
        width: fit-content;
        width: 100%;
        min-width: 160px;
        background: #232526;
        border-radius: 8px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.15);
        opacity: 0;
        pointer-events: none;
        transition: opacity 0.2s, transform 0.2s ease;
        padding: 0.5em 0;
        gap: 1rem;
    }

    .dropdown:hover .dropdown-menu,
    .dropdown:focus-within .dropdown-menu {
        opacity: 1;
        pointer-events: auto;
        transform: translateX(-50%);
    }
    .dropdown-menu li {
        list-style: none;
    }
    .dropdown-link {
        color: #fff;
        text-decoration: none;
        padding: 0.5em;
        font-size: 1rem;
        border-radius: 4px;
        transition: background 0.18s, color 0.18s;
        white-space: nowrap;
        text-align: center;
        margin: 1px 0;
        width: 100%;
        display: block;
        box-sizing: border-box;
    }
    .dropdown-link:hover,
    .dropdown-link:focus {
        background: #ffcb05;
        color: #232526;
    }

    @media (max-width: 900px) {
        .navbar-wrapper {
            flex-direction: column;
            align-items: stretch;
            padding: 0 1rem;
        }
        .navbar-list {
            gap: 1rem;
            justify-content: flex-start;
        }
    }

    @media (max-width: 600px) {
        .navbar-list {
            flex-direction: column;
            gap: 0.5rem;
        }
        .navbar-main {
            padding: 0.2rem 0;
        }
    }
</style>