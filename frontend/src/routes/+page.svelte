<script>
	import { onMount } from 'svelte';

	onMount(() => {
		// Redirect to games page
		window.location.href = '/games';
	});
</script>

<svelte:head>
	<title>Podcast Picks Automation</title>
</svelte:head>

<style>
	:global(body) {
		font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
		margin: 0;
		padding: 0;
		background: #1a1a1a;
		color: #fff;
		display: flex;
		align-items: center;
		justify-content: center;
		height: 100vh;
	}

	.container {
		text-align: center;
	}

	h1 {
		color: #ffd700;
		font-size: 48px;
		margin-bottom: 20px;
	}

	p {
		color: #999;
		font-size: 18px;
	}
</style>

<div class="container">
	<h1>🎙️ Podcast Picks</h1>
	<p>Redirigiendo...</p>
</div>
