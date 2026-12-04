<script>
    import { goto } from '$app/navigation';
    import { page } from '$app/stores';

    let { currentPage = 0, pageSize = 20, hasMore = true } = $props();

    function goToPage(newPage) {
        const url = new URL($page.url);
        url.searchParams.set('page', newPage.toString());
        goto(url.toString());
    }

    function nextPage() {
        goToPage(currentPage + 1);
    }

    function prevPage() {
        goToPage(currentPage - 1);
    }

    // function firstPage() {
    //     goToPage(0)
    // }

    // function lastPage() {
    //     goToPage()
    // }
</script>

<div class="pagination">
    {#if currentPage > 0}
        <!-- <button onclick={firstPage} class="pagination-btn">
            Primera
        </button> -->
        <button onclick={prevPage} class="pagination-btn">
            {currentPage}
        </button>
    {/if}
    
    <span class="page-info">
        {currentPage + 1}
    </span>
    
    {#if hasMore}
        <button onclick={nextPage} class="pagination-btn">
            {currentPage + 2}
        </button>
        <!-- <button onclick={lastPage} class="pagination-btn">
            Última
        </button> -->
    {/if}
</div>

<style>
    .pagination {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin: 1rem 0;
        justify-content: center;
    }

    .pagination-btn {
        padding: 0.5rem 1rem;
        border: 1px solid #ccc;
        background: white;
        cursor: pointer;
        border-radius: 4px;
        transition: background-color 0.2s;
    }

    .pagination-btn:hover {
        background-color: #f5f5f5;
    }

    .pagination-btn:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }

    .page-info {
        font-weight: 500;
        padding: 0 0.5rem;
    }
</style>
